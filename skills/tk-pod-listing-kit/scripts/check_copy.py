#!/usr/bin/env python3
"""Count complete TikTok listing strings, including spaces and punctuation."""

import argparse
import json
import sys
from pathlib import Path

LIMITS = {"title": 255, "search_keywords": 250}


def check_copy(payload):
    if not isinstance(payload, dict):
        raise ValueError("Input must be a JSON object.")
    results = {}
    for field, limit in LIMITS.items():
        if field not in payload:
            continue
        value = payload[field]
        if not isinstance(value, str) or not value.strip():
            raise ValueError(f"{field} must be a non-empty string.")
        count = len(value)
        results[field] = {
            "characters": count,
            "limit": limit,
            "remaining": limit - count,
            "valid_length": count <= limit,
        }
    if not results:
        raise ValueError("Provide title and/or search_keywords.")
    return {"valid_length": all(v["valid_length"] for v in results.values()), "fields": results}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--file", type=Path, help="UTF-8 JSON file; omit to read stdin.")
    args = parser.parse_args()
    try:
        raw = args.file.read_text(encoding="utf-8-sig") if args.file else sys.stdin.read()
        result = check_copy(json.loads(raw))
    except (ValueError, OSError) as exc:
        print(json.dumps({"error": str(exc)}, ensure_ascii=True), file=sys.stderr)
        return 2
    print(json.dumps(result, ensure_ascii=True, indent=2))
    return 0 if result["valid_length"] else 1


if __name__ == "__main__":
    sys.exit(main())
