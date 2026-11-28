# TikTok Shop 美区 POD 上架素材套件

这是一个 Agent Skill。给它 SKU、对应的商品参考图和已确认的商品规格，它可以帮你准备美区上架用的英文标题、搜索词、英文详情和场景图。

## 安装

使用 Agent Skills CLI：

```bash
npx skills add limi1123/tk-pod-listing-kit --skill tk-pod-listing-kit
```

也可以在 GitHub 选择 **Code → Download ZIP**，解压后将 `skills/tk-pod-listing-kit/` 整个目录复制到你的 Agent 的技能目录。保留 `SKILL.md`、`references/` 和 `scripts/` 的相对位置。

## 使用

安装后，给 Agent 提供 SKU、真实商品图和本款规格，并说明需要哪些素材。例如：

> 使用 tk-pod-listing-kit 为 SKU ABC123 制作 TikTok Shop 美区上架素材。以我提供的卫衣图片和商品规格为准，生成英文标题、搜索词、详情和 3 张场景图。将结果保存到本项目的 output/ABC123/。

运行文案脚本需要 Python 3。生成场景图需要 Agent 能访问支持参考图的图像生成工具。请逐张核对成图的颜色、服装轮廓和印花文字。

圆领卫衣规格文件是该工作流的默认配置。使用自己的商品时，请提供实际成分、尺码和洗护说明。

## 许可证

[MIT](LICENSE)

