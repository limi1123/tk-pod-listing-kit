#!/usr/bin/env python3
"""Render and validate TikTok Shop product descriptions from SKU data."""

import argparse
from collections import Counter
from datetime import datetime
import json
from pathlib import Path
import re
import shutil
from string import Template
import sys
from tempfile import TemporaryDirectory


REFERENCES = Path(__file__).resolve().parent.parent / "references"
BASE_SPECS = {"crewneck": REFERENCES / "crewneck-spec.json"}
STANDARD_SIZES = ("XXS", "XS", "S", "M", "L", "XL", "2XL", "3XL", "4XL", "5XL", "6XL", "7XL", "8XL")


def read_json(path):
    data = json.loads(path.read_text(encoding="utf-8-sig"))
    if not isinstance(data, dict):
        raise ValueError(f"{path.name} must contain a JSON object.")
    return data


def get_text(data, key, default=None):
    value = data.get(key, default)
    if not isinstance(value, str) or (default is None and not value.strip()):
        raise ValueError(f"{key} must be a nonempty string.")
    return value.strip()


def get_labels(data, key):
    values = data.get(key)
    if not isinstance(values, list) or not values:
        raise ValueError(f"{key} must be a nonempty array.")
    if any(not isinstance(value, str) or not value.strip() for value in values):
        raise ValueError(f"{key} must contain nonempty strings.")
    labels = [value.strip() for value in values]
    if len({label.casefold() for label in labels}) != len(labels):
        raise ValueError(f"{key} has duplicate entries.")
    return labels


def size_label(sizes):
    if len(sizes) > 1 and sizes[0] in STANDARD_SIZES:
        start = STANDARD_SIZES.index(sizes[0])
        if tuple(sizes) == STANDARD_SIZES[start : start + len(sizes)]:
            return f"{sizes[0]}–{sizes[-1]}"
    return ", ".join(sizes)


def read_fabric_groups(data, sizes):
    groups = data.get("fabric_groups")
    if not isinstance(groups, list) or not groups:
        raise ValueError("fabric_groups must contain at least one size and composition group.")

    fabric_groups = []
    coverage = Counter()
    for group in groups:
        if not isinstance(group, dict):
            raise ValueError("Every fabric group must be a JSON object.")
        group_sizes = get_labels(group, "sizes")
        composition = get_text(group, "composition")
        fleece = group.get("fleece_interior", False)
        if not isinstance(fleece, bool):
            raise ValueError("fleece_interior must be true or false.")
        coverage.update(group_sizes)
        fabric_groups.append((group_sizes, composition, fleece))

    expected = set(sizes)
    missing = [size for size in sizes if size not in coverage]
    extra = [size for size in coverage if size not in expected]
    duplicates = [size for size, count in coverage.items() if count > 1]
    issues = [
        f"{label}: {', '.join(values)}"
        for label, values in (("missing", missing), ("unlisted", extra), ("overlapping", duplicates))
        if values
    ]
    if issues:
        raise ValueError(f"Fabric groups must cover each sellable size exactly once ({'; '.join(issues)}).")
    return fabric_groups


def render_description(data):
    sizes = get_labels(data, "sizes")
    groups = read_fabric_groups(data, sizes)
    fit = get_text(data, "fit")
    unisex = fit.casefold() == "unisex"
    sizes_text = size_label(sizes)

    fabric_summary = ["Fabric composition varies by size:" if len(groups) > 1 else "Fabric composition:"]
    product_details = [
        f"Style: {get_text(data, 'style')}",
        f"Fit: {fit}",
        f"Sizes: {sizes_text}",
    ]
    fleece_sizes = set()
    for group_sizes, composition, fleece in groups:
        label = size_label(group_sizes)
        fleece_note = ", with a fleece interior" if fleece else ""
        fabric_summary.append(f"{label}: {composition}{fleece_note}")
        product_details.append(f"Fabric, {label}: {composition}")
        if fleece:
            fleece_sizes.update(group_sizes)
    if fleece_sizes:
        shown_fleece_sizes = [size for size in sizes if size in fleece_sizes]
        label = " and ".join(shown_fleece_sizes) if len(shown_fleece_sizes) == 2 else size_label(shown_fleece_sizes)
        product_details.append(f"Fleece interior: {label}")

    for key, label in (("sleeves", "Sleeves"), ("finish", "Finish")):
        value = get_text(data, key, "")
        if value:
            product_details.append(f"{label}: {value}")
    if "colors" in data:
        product_details.append(f"Colors shown: {', '.join(get_labels(data, 'colors'))}")

    fit_and_sizing = [
        f"Available in unisex sizes {sizes_text}." if unisex else f"{fit} fit. Available in sizes {sizes_text}.",
        get_text(data, "size_guidance", ""),
    ]
    tolerance = get_text(data, "measurement_tolerance", "")
    if tolerance:
        fit_and_sizing.append(f"The supplier notes that flat measurements may vary by {tolerance}.")

    has_images = data.get("has_images", True)
    if not isinstance(has_images, bool):
        raise ValueError("has_images must be true or false.")
    care = get_text(data, "care")
    if has_images:
        care += "\nImages are for reference. Actual garment color may vary slightly."

    reference = (REFERENCES / "description-template.md").read_text(encoding="utf-8")
    block = re.search(r"^```product-description\n(.*?)\n```$", reference, re.MULTILINE | re.DOTALL)
    if not block:
        raise ValueError("The product-description template block is missing.")
    construction = [get_text(data, "construction"), get_text(data, "styling", "")]
    return Template(block.group(1)).substitute(
        intro=get_text(data, "intro"),
        fabric_heading=get_text(data, "fabric_heading", "FABRIC AND STYLE"),
        fabric_summary="\n".join(fabric_summary),
        construction_and_styling=" ".join(filter(None, construction)),
        fit_heading="UNISEX FIT" if unisex else "FIT AND SIZING",
        fit_and_sizing=" ".join(filter(None, fit_and_sizing)),
        occasions=get_text(data, "occasions"),
        product_details="\n".join(product_details),
        care_and_image_note=care,
    )


def write_description(path, description):
    content = description.encode("utf-8")
    if path.exists() and path.read_bytes() == content:
        return

    with TemporaryDirectory(dir=path.parent) as scratch:
        staged = Path(scratch) / path.name
        staged.write_bytes(content)
        if path.exists():
            stamp = datetime.now().strftime("%Y%m%d-%H%M%S-%f")
            history = path.parent / "文案历史版本" / stamp
            history.mkdir(parents=True)
            shutil.copy2(path, history / path.name)
        staged.replace(path)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--file", required=True, type=Path, help="UTF-8 JSON containing SKU data")
    parser.add_argument("--output", required=True, type=Path, help="Destination product description TXT")
    args = parser.parse_args()

    try:
        data = read_json(args.file)
        if "base" in data:
            base = get_text(data, "base")
            if base not in BASE_SPECS:
                raise ValueError(f"Unknown garment base: {base}")
            data = read_json(BASE_SPECS[base]) | data
        description = render_description(data)
        write_description(args.output, description)
    except (KeyError, ValueError, OSError) as exc:
        print(f"Description generation failed: {exc}", file=sys.stderr)
        return 2
    print(f"{len(description)} characters")
    return 0


if __name__ == "__main__":
    sys.exit(main())
