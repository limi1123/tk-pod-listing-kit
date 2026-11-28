# 英文商品详情模板与生成方法

## 生成详情

1. 读取本款规格和商品图，准备 UTF-8 JSON。把印花介绍、搭配建议、穿着场合和送礼对象写成自然的美式英语。配色以本款商品图为准。
2. 按[主流程](../SKILL.md)选定规格。适用默认圆领规格时，填写 `"base": "crewneck"`，由脚本加载 [圆领卫衣规格](crewneck-spec.json)，并以本款 JSON 中覆盖的字段为准。其他坯衣或款型直接填写本款规格，缺失的必填规格核实后生成正式详情。
3. 执行 `python scripts/render_description.py --file <商品数据.json> --output <产品详情描述.txt>`。脚本直接读取下方模板，校验分码成分后保存 UTF-8 详情。目标文件已有不同内容时，先备份到同目录下的 `文案历史版本`。

4. 打开实际生成的 TXT，核对尺码范围、每组成分及其覆盖尺码、加绒范围、版型和洗护。正文与 `PRODUCT DETAILS` 的分码信息要一致。使用默认圆领规格时，核对尺码选择说明和测量误差也已写入。若本款必填规格待核实，交付说明写清缺项，草稿文件名加「待确认」。

## 商品数据

基础规格字段见 [圆领卫衣规格](crewneck-spec.json)。`style`、`fit`、`sizes`、`fabric_groups`、`construction`、`care` 为必填，可由确认适用的规格提供。

- `sizes` 逐项列出可售尺码。`fabric_groups` 按已确认的配比拆组，每组填实际 `sizes`、`composition` 和适用的 `fleece_interior`。已知百分比时按纤维逐项填写。每个尺码恰好对应一组成分，只有确认加绒的尺码组填 `"fleece_interior": true`。若同一尺码有不同配色或款型用料，按对应变体分别核对规格并生成适用详情。
- `size_guidance` 填本款尺码表的量法，按实际用 `chest width` 或 `chest circumference`。`measurement_tolerance` 填已知误差值，例如 `1–2 cm`。按款型填写 `sleeves` 和 `finish`。
- `intro` 和 `occasions` 为本款必填文案，`styling` 可补充搭配。有可确认的展示色时用 `colors` 数组逐项填写。默认有商品图；无图时填写 `"has_images": false`。
- `care` 保留本款的洗涤方式、温度上限和其它已确认洗护限制。正文和 `PRODUCT DETAILS` 共用同一组成分及尺码数据。

## 英文详情模板

```product-description
${intro}

${fabric_heading}
${fabric_summary}
${construction_and_styling}

${fit_heading}
${fit_and_sizing}

OCCASIONS AND GIFTING
${occasions}

PRODUCT DETAILS
${product_details}

CARE
${care_and_image_note}
```
