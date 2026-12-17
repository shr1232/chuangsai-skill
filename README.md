# Chuangsai Skill（创赛路演 PPT 开源普通版）

[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-blue.svg)](requirements.txt)
[![Agent Skill](https://img.shields.io/badge/Agent_Skill-Codex_%7C_Claude_Code_%7C_Antigravity-0B3336.svg)](SKILL.md)

面向大学生创新创业大赛（大挑 / 小挑 / 国创 / 互联网+ / 发明杯等）的 **开源 Agent Skill 与离线可编辑 PPTX 生成工具**。

把零散项目想法，按对应赛事评审目录快速变成结构规范、字号清晰（`≥ 15pt`）、结论前置、可直接用 PowerPoint / WPS 二次编辑的路演初稿。

> 如果这个项目帮你省下了改版式、对目录的时间，欢迎点一个 **Star** 支持后续更新！

---

## 实测成稿预览（纯代码离线生成，1080p 渲染）

| 封面页（非大挑 4 页示例） | 核心技术页（左痛点 + 右三要点 + 底部口径） |
| :---: | :---: |
| ![封面预览](docs/preview_cover.jpg) | ![核心技术页预览](docs/preview_body.jpg) |

<details>
<summary>点击查看完整 4 页示例总览图</summary>

![四页示例总览](docs/preview_sheet.jpg)

</details>

---

## 核心特性（普通版 · MIT 开源）

- **自动赛制目录分流（`scripts/competition_rules.py`）**：
  - 明确为 **大挑（挑战杯全国大学生课外学术科技作品竞赛）** 时，自动采用 **23 页配对目录**（`改善点一/二/三 + 技术支持一/二/三`）；
  - **小挑、国创、发明杯、互联网+及其他赛事** 统一采用 **20 页结构**（`核心技术一/二/三`），严防赛制栏目张冠李戴。
- **结构化大纲生成（`scripts/plan_deck.py`）**：支持 `18 / 20 / 22 / 23` 页全本与抽页样稿，自动生成带演讲备注的 `plan.json`。
- **离线可编辑 PPTX 生成（`scripts/make_deck.py`）**：
  - 100% 原创纯矢量排版，零闭源字体捆绑、零第三方版权底图；
  - 内置护栏：全场字号 `≥ 15pt`、每页结论型标题 `≤ 24 字`、自动拦截未替换占位词；
  - 生成后支持 PowerPoint / WPS 直接修改文字、替换图片和查看演讲备注。
- **开箱可复现样稿**：`examples/sample_plan.json` 与 `examples/sample_deck.pptx` 一条命令复现，附完整单元测试与 GitHub Actions CI。

---

## 普通版（开源）与商用版能力对照

| 能力模块 | 普通版（本仓库 · MIT 开源） | 商用版（Pro · 商业授权） |
| :--- | :---: | :---: |
| 大挑 vs 其他赛事自动目录分流 | ✅ | ✅ |
| 18 / 20 / 22 / 23 页大纲生成 | ✅ | ✅ |
| 离线可编辑 PPTX 生成（青玉主题） | ✅ | ✅ |
| 结论型标题与占位词基础拦截 | ✅ | ✅ |
| 可复现公开示例与单元测试 | ✅ | ✅ |
| 多套行业原创主题皮肤（深空鎏金 / 工业深蓝 / 浅墨学术等） | — | ✅ |
| 红黄绿灯《证据台账》与反跨主体冒认校验（`verify_claims.py`） | — | ✅ |
| 原生 Excel 工作簿生成与可编辑数据图表嵌入（`excel_charts.py`） | — | ✅ |
| 严格几何防重叠 / 字号 / 赛制全量质检（`lint_deck.py`） | — | ✅ |
| OOXML 递进路演动画注入（`add_flow_animations.py`） | — | ✅ |
| 1080p 批量渲染验收与拼图总览（`qa_render.py`） | — | ✅ |
| 6 轮结构化访谈与评委高压 12 问答辩预案手册 | — | ✅ |

> 商用版面向参赛团队、指导教师及工作室提供独立授权与持续更新，可通过本仓库 Issue 或作者主页联系获取。

---

## 3 分钟快速上手

### 1. 安装依赖

```bash
pip install -r requirements.txt
```

### 2. 直接复现示例样稿

```bash
python scripts/make_deck.py --plan examples/sample_plan.json --out out/sample.pptx
```

### 3. 为你的比赛生成新项目大纲并出稿

```bash
# 第一步：按赛事生成大纲（大挑自动 23 页，国创/小挑/发明杯自动 20 页）
python scripts/plan_deck.py \
  --name "我的项目名" \
  --brief "一句话说明解决谁的什么痛点" \
  --competition "国创" \
  --out out/plan.json

# 第二步：按真实项目内容填写 out/plan.json（替换默认提示词）
# 第三步：一键生成可编辑 PowerPoint
python scripts/make_deck.py --plan out/plan.json --out out/my_deck.pptx
```

### 4. 运行自动化测试

```bash
python -m unittest discover -s tests -v
```

---

## 作为 Agent Skill 安装

本仓库根目录自带标准 [`SKILL.md`](SKILL.md)，可直接安装到支持 Skill 规范的 AI 编程/办公助手中：

- **Codex / Claude Code / Antigravity**：将本仓库克隆或复制到对应工具的 `skills/chuangsai/` 目录，对话中提及「做大挑 PPT」「做国创路演 PPT」「用 chuangsai 生成大纲」即可自动按赛制执行。
- 字体切换方式见 [`FONTS_NOTICE.md`](FONTS_NOTICE.md)，默认使用 SIL OFL 开源字体 `Noto Sans SC`。

---

## 目录结构

```text
chuangsai-community/
├── SKILL.md                    # Agent Skill 主规范
├── README.md                   # 项目说明与快速上手
├── LICENSE                     # MIT 开源许可
├── FONTS_NOTICE.md             # 开源字体说明
├── CONTRIBUTING.md             # 贡献与合规指南
├── requirements.txt            # Python 依赖（仅 python-pptx）
├── scripts/
│   ├── competition_rules.py    # 大挑 vs 其他赛事分流与校验
│   ├── plan_deck.py            # 结构化大纲生成器
│   └── make_deck.py            # 离线可编辑 PPTX 引擎
├── references/
│   └── competition_routing.md  # 赛制目录速查表
├── examples/
│   ├── sample_plan.json        # 开源虚构示例大纲
│   └── sample_deck.pptx        # 实测生成的示例 PPTX
├── docs/                       # 1080p 真实渲染预览图
└── tests/
    └── test_community.py       # 单元测试套件
```

## 合规与免责声明

- 本仓库全部脚本、规范与示例均为原创内容，采用 **MIT License** 开源；
- 仓库内**不包含**任何真实参赛项目隐私材料、未获再分发授权的第三方字体或商业模板底图；
- 工具用于辅助结构化表达与排版提效，参赛团队须对全部数据、专利与商业声明的真实性负责。
