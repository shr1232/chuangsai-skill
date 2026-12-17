"""Generate a structured competition-aware pitch deck outline (plan.json)."""
import argparse
import json
from pathlib import Path

if __package__:
    from .competition_rules import is_datiao, technical_sections
else:
    from competition_rules import is_datiao, technical_sections

FRONT = [
    ("cover", "封面主图", "项目封面", "项目背景"),
    ("scenario", "政策与场景", "政策背景", "项目背景"),
    ("industry", "需求趋势", "行业背景", "项目背景"),
    ("pain", "痛点主次", "行业痛点", "项目背景"),
    ("overview", "概况总览", "项目概况", "项目背景"),
    ("roadmap", "迭代历程", "研发历程", "核心技术"),
]

BACK = [
    ("validation", "同条件测试", "产品验证", "成果验证"),
    ("results", "项目成果", "项目成果", "成果验证"),
    ("pilot", "应用验证", "应用验证", "成果验证"),
    ("benchmark", "竞品对比", "竞品分析", "商业应用"),
    ("supply_chain", "产业链协同", "上中下游", "商业应用"),
    ("business", "盈利路径", "商业模式", "商业应用"),
    ("finance", "收支与成本", "财务分析", "商业应用"),
    ("value", "社会价值", "社会价值", "社会价值"),
    ("team", "团队分工", "团队介绍", "未来展望"),
    ("milestone", "未来规划", "未来规划", "未来展望"),
    ("closing", "封底收束", "项目封底", "未来展望"),
]


def build_plan(
    name: str,
    brief: str,
    competition: str = "国创",
    pages: int | None = None,
    byline: str = "",
) -> dict:
    """Create a competition-routed slide outline ready to be filled and rendered."""
    datiao = is_datiao(competition)
    if pages is None:
        pages = 23 if datiao else 20
    if pages not in (18, 20, 22, 23):
        raise ValueError("仅支持 18、20、22、23 页全本规划")

    slides_def = list(FRONT)
    for label in technical_sections(competition):
        idx = "一二三".index(label[-1]) + 1
        support = label.startswith("技术支持")
        key = f"support_{idx}" if support else f"tech_{idx}"
        layout = "原理与验证依据" if support else "左痛点局限，右方案改动与改善效果"
        slides_def.append((key, layout, label, "核心技术"))
    slides_def.extend(BACK)

    merges = [
        ("scenario", "industry", "政策与行业背景"),
        ("pilot", "validation", "产品与应用验证"),
        ("finance", "business", "商业模式与财务"),
        ("value", "milestone", "社会价值与规划"),
        ("roadmap", "overview", "项目概况与历程"),
    ]
    for drop_key, target_key, combined_label in merges:
        if len(slides_def) <= pages:
            break
        slides_def = [
            (k, layout, combined_label if k == target_key else sec, nav)
            for k, layout, sec, nav in slides_def
            if k != drop_key
        ]

    extras = [
        ("marketing", "客户获取与转化", "营销策略", "商业应用"),
        ("unit_econ", "单位经济模型", "单件成本", "商业应用"),
        ("risk", "风险与应对", "风险控制", "未来展望"),
    ]
    for extra in extras:
        if len(slides_def) >= pages:
            break
        anchor = "milestone" if extra[0] == "risk" else "finance"
        pos = next((i for i, item in enumerate(slides_def) if item[0] == anchor), len(slides_def) - 1)
        slides_def.insert(pos, extra)

    slides = []
    for page_no, (page_type, layout, section, nav) in enumerate(slides_def, 1):
        if page_type == "cover":
            slides.append(
                {
                    "page": page_no,
                    "page_type": "cover",
                    "section": section,
                    "nav_group": nav,
                    "action_title": "请替换为一句 24 字以内的核心价值主张",
                    "steps": ["精准定位痛点", "原创核心方案", "真实数据验证"],
                    "speaker_note": "开场 20 秒点清项目解决谁的什么痛点。",
                }
            )
            continue

        note = f"页型：{layout}。"
        if page_type.startswith("tech_"):
            note = f"对应痛点{section[-1]}：说明旧方案局限、团队具体改动及可核实效果。"
            if not datiao:
                note += "非大挑赛制在同页写清核心原理与依据，不拆技术支持页。"
        elif page_type.startswith("support_"):
            note = f"大挑技术支持{section[-1]}：展开结构/工艺/算法原理与实验依据。"

        slides.append(
            {
                "page": page_no,
                "page_type": page_type,
                "layout": layout,
                "section": section,
                "nav_group": nav,
                "action_title": f"{name}{section}的核心结论（请精炼至24字内）",
                "left_title": "现有方案局限",
                "problem": "请写明传统做法在真实场景下的具体短板",
                "impact": "写清由此带来的成本、效率或安全损失",
                "points": [
                    ["核心改动一", "写清具体结构、工艺或算法动作与量化参数"],
                    ["核心改动二", "写清相对常规方案的差异化机制与边界条件"],
                    ["验证与效果", "写清对比基线、样本条件与可核实的改善结果"],
                ],
                "basis": "依据：填写公开标准、文献基线或团队实测口径（严禁虚构）",
                "speaker_note": note,
            }
        )

    return {
        "project": {
            "name": name,
            "brief": brief,
            "competition": competition,
            "scope": "full",
            "theme": "jade",
            "byline": byline or f"{name}项目组 · 创新创业路演稿",
            "pages": len(slides),
        },
        "slides": slides,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate a competition-aware chuangsai outline JSON.")
    parser.add_argument("--name", required=True, help="Project name")
    parser.add_argument("--brief", required=True, help="One-sentence project brief")
    parser.add_argument("--competition", default="国创", help="Competition name (大挑 / 小挑 / 国创 / 发明杯 / 互联网+)")
    parser.add_argument("--pages", type=int, choices=(18, 20, 22, 23), help="Total slide count")
    parser.add_argument("--byline", default="", help="Footer byline on cover")
    parser.add_argument("--out", required=True, help="Output plan JSON path")
    args = parser.parse_args()

    plan = build_plan(args.name, args.brief, args.competition, args.pages, args.byline)
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(plan, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Wrote {len(plan['slides'])}-slide plan ({args.competition}) -> {out}")


if __name__ == "__main__":
    main()
