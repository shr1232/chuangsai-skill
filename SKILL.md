---
name: chuangsai
description: >-
  创新创业大赛路演 PPT 开源制作技能（普通版，MIT License）。支持大挑（23页配对目录）与小挑/国创/发明杯/互联网+（20页目录）
  自动赛制分流、结构化大纲规划与离线可编辑 PowerPoint (.pptx) 生成。适用于大学生双创比赛初稿、抽页样稿与可复现路演底板制作。
  Open-source community skill for student innovation & entrepreneurship pitch decks: competition-aware
  outline planning, editable offline PPTX generation (>=15pt typography, 24-char action titles, speaker notes),
  and reproducible sample workflows.
---

# Chuangsai Community（创赛普通版）

用于快速完成**赛制分流 → 大纲规划 → 离线可编辑 `.pptx` 生成**的开源双创路演 PPT 技能。

## 适用范围与边界

- **包含能力（MIT 开源）**：
  1. **赛制自动分流**：区分「大挑（改善点 + 技术支持 6 页配对）」与其他赛事（核心技术一/二/三），由 `scripts/competition_rules.py` 强制校验。
  2. **结构化大纲规划**：`scripts/plan_deck.py` 一键输出 18 / 20 / 22 / 23 页标准 JSON 大纲。
  3. **离线可编辑 PPTX 生成**：`scripts/make_deck.py` 生成 16:9 纯矢量可编辑 PowerPoint，内置 `≥ 15pt` 字号护栏、结论型标题 `≤ 24 字` 拦截、占位词拦截与演讲备注写入。
  4. **可复现样稿**：`examples/sample_plan.json` 开箱即跑，便于二次定制。
- **不包含能力**：红黄绿灯《证据台账》自动核查、原生 Excel 驱动可编辑图表、多套行业主题、评委高压 12 问答辩预案、递进动画与 1080p 批量视觉质检（如需完整参赛质检链路，可自行扩展或获取商用版）。

## 标准执行步骤

### 第一步：确认赛事与范围

1. 核对目标赛事：仅当用户明确为**大挑（挑战杯全国大学生课外学术科技作品竞赛）**时启用 23 页配对目录；小挑、国创、发明杯、互联网+及其他比赛统一使用三页核心技术（详见 `references/competition_routing.md`）。
2. 明确本次交付范围：全本（`scope: "full"`）还是抽页样稿（`scope: "extract"`）。只交付用户请求的页数，不擅自加页。

### 第二步：生成赛制大纲

```bash
python scripts/plan_deck.py \
  --name "项目名称" \
  --brief "一句话说明解决谁的什么问题" \
  --competition "国创" \
  --out out/plan.json
```

### 第三步：填写真实项目内容

按以下底线逐页完善 `plan.json`：

- **结论型标题（`action_title`）**：每页一句明确判断，不超过 24 字，禁止出现「待补」「待查证」「示例数据」「仅供参考」等占位词。
- **技术页辨识度**：每项技术写清旧方案局限、团队具体改动、关键参数与来源依据，不写空泛口号。
- **严禁虚构数据**：缺少实测时如实写清公开基线、设计目标或验证思路，并在 `basis` 栏写明口径。
- **配图路径**：如需展示实拍图或外部导出图表，将 JPG/PNG 放在 JSON 同级目录或子目录中，通过 `image` 字段引入。

### 第四步：生成可编辑 PPTX

```bash
python scripts/make_deck.py --plan out/plan.json --out out/deck.pptx
```

生成后用 PowerPoint 或 WPS 打开复核排版、换行与演讲备注；如需切换字体，可通过环境变量 `CHUANGSAI_FONT` 指定本机已安装的免费商用字体（见 `FONTS_NOTICE.md`）。
