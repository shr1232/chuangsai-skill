# 字体说明（Fonts Notice）

本开源仓库（普通版）**不打包任何闭源或再分发条款不明确的第三方字体文件**，以确保 MIT 开源合规。

## 默认字体

`scripts/make_deck.py` 默认使用开源无衬线字体 **`Noto Sans SC`**（SIL OFL 1.1），你可以通过环境变量 `CHUANGSAI_FONT` 自由切换为本机已安装的任意免费商用字体：

```bash
# Windows PowerShell 示例
$env:CHUANGSAI_FONT = "Source Han Sans SC"
python scripts/make_deck.py --plan examples/sample_plan.json --out out/demo.pptx
```

```bash
# macOS / Linux 示例
CHUANGSAI_FONT="Noto Sans CJK SC" python scripts/make_deck.py --plan examples/sample_plan.json --out out/demo.pptx
```

## 推荐免费商用字体（请自行前往官方渠道下载）

| 字体名称 | 适用位置 | 开源/授权协议 | 官方来源 |
| :--- | :--- | :--- | :--- |
| Noto Sans SC（思源黑体 Google 版） | 正文与通用标题 | SIL OFL 1.1 | Google Fonts |
| Source Han Sans SC（思源黑体） | 标题与学术正文 | SIL OFL 1.1 | Adobe / GitHub |
| Smiley Sans（得意黑） | 年轻化科技标题 | SIL OFL 1.1 | atelier-anchor / GitHub |
| Barlow Condensed | 英文与指标数字 | SIL OFL 1.1 | Google Fonts |

> 跨机答辩前，建议在 PowerPoint / WPS 中开启「将字体嵌入文件」或同时导出 PDF 备份。
