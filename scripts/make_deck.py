"""Turn a reviewed competition plan JSON into editable, offline PowerPoint slides."""
import argparse
import json
import os
import re
from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE as S
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml.xmlchemy import OxmlElement
from pptx.util import Pt

if __package__:
    from .competition_rules import section_errors
else:
    from competition_rules import section_errors

THEMES = {
    "jade": ("0B3336", "12615C", "BBF3AB", "F5F5EB", "F6C573"),
}
FONT = os.getenv("CHUANGSAI_FONT", "Noto Sans SC")
rgb = RGBColor.from_string

PLACEHOLDER_PATTERN = re.compile(r"待按项目|待补|待查证|后续联网|未核实|请替换|请精炼|示例数据|仅供参考")


def box(slide, x, y, w, h, color, kind=S.RECTANGLE):
    obj = slide.shapes.add_shape(kind, *map(Pt, (x, y, w, h)))
    obj.fill.solid()
    obj.fill.fore_color.rgb = rgb(color)
    obj.line.fill.background()
    obj.shadow.inherit = False
    return obj


def label(slide, x, y, w, h, text, size, color, bold=False, center=False):
    if size < 15:
        raise ValueError(f"字号不得小于 15pt（当前 {size}pt）")
    obj = slide.shapes.add_textbox(*map(Pt, (x, y, w, h)))
    obj.name = str(text)[:48]
    tf = obj.text_frame
    tf.margin_left = tf.margin_top = tf.margin_right = tf.margin_bottom = 0
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    tf.word_wrap = True
    tf.auto_size = None
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER if center else PP_ALIGN.LEFT
    p.line_spacing = 1.12
    r = p.add_run()
    r.text = str(text)
    r.font.name = FONT
    r.font.size = Pt(size)
    r.font.bold = bold
    r.font.color.rgb = rgb(color)
    ea = OxmlElement("a:ea")
    ea.set("typeface", FONT)
    r._r.get_or_add_rPr().append(ea)
    return obj


def photo(slide, root: Path, rel_path: str, x: float, y: float, w: float, h: float):
    src = (root / rel_path).resolve()
    if not src.is_relative_to(root) or src.suffix.lower() not in (".jpg", ".png", ".jpeg"):
        raise ValueError("图片须位于 JSON 同级目录或其子目录内，且为 JPG/PNG 格式")
    if not src.is_file():
        raise FileNotFoundError(f"未找到图片文件：{src}")
    pic = slide.shapes.add_picture(str(src), Pt(x), Pt(y))
    width, height = pic.image.size
    scale = min(w / width, h / height)
    pic.width, pic.height = Pt(width * scale), Pt(height * scale)
    pic.left = Pt(x + (w - width * scale) / 2)
    pic.top = Pt(y + (h - height * scale) / 2)
    return pic


def render_cover_art_books(slide, theme):
    ink, teal, lime, paper, gold = theme
    box(slide, 532, 84, 345, 345, teal, S.OVAL)
    for x, y, w, color in [(550, 344, 306, lime), (588, 275, 296, gold), (546, 206, 300, paper)]:
        box(slide, x + 6, y + 6, w, 60, ink)
        box(slide, x, y, w, 60, color)
        box(slide, x + 27, y + 7, w - 24, 46, "FFFEF8")
        for k in range(3):
            box(slide, x + 42, y + 18 + 10 * k, w - 50, 1.7, "D4DACE")
        box(slide, x + 11, y + 9, 3, 42, teal)
    box(slide, 770, 219, 31, 65, teal, S.PENTAGON).rotation = 180
    box(slide, 720, 114, 114, 114, lime, S.OVAL)
    label(slide, 719, 117, 114, 99, "↗", 60, ink, True, True)
    for x, y in [(600, 143), (865, 210), (525, 316)]:
        box(slide, x, y, 24, 24, gold, S.STAR_4_POINT)


def render_cover(slide, project: dict, spec: dict, theme: tuple, root: Path):
    ink, teal, lime, paper, gold = theme
    label(slide, 40, 28, 800, 32, project.get("competition") or "创新创业项目路演", 16, lime, True)
    box(slide, 40, 80, 880, 1.5, teal)
    name = project["name"]
    title_size = max(36, min(68, 430 / max(len(name), 1)))
    label(slide, 40, 130, 456, 108, name, title_size, paper, True)
    label(slide, 42, 248, 446, 86, spec["action_title"], 26, lime, True)
    label(slide, 42, 348, 440, 74, project.get("brief", ""), 17, paper)

    if spec.get("image"):
        photo(slide, root, spec["image"], 510, 100, 410, 336)
    elif spec.get("art") == "books":
        render_cover_art_books(slide, theme)
    else:
        steps = spec.get("steps") or ["行业痛点", "核心方案", "应用验证"]
        palette_blocks = [teal, lime, gold]
        for i, word in enumerate(steps[:3]):
            bx = 526 + i * 20
            by = 122 + i * 98
            box(slide, bx, by, 342, 80, palette_blocks[i], S.SNIP_2_DIAG_RECTANGLE)
            label(slide, bx + 12, by + 2, 318, 76, word, 21, paper if i == 0 else ink, True, True)

    box(slide, 40, 460, 880, 1.2, teal)
    label(slide, 40, 474, 850, 38, project.get("byline", ""), 15, paper)


def render_body(slide, project: dict, spec: dict, theme: tuple, root: Path, index: int):
    ink, teal, lime, paper, _gold = theme
    box(slide, 0, 0, 960, 56, ink)
    label(slide, 36, 0, 340, 54, project["name"], 18, paper, True)
    box(slide, 720, 0, 240, 56, lime)
    sec_lbl = label(slide, 724, 0, 232, 54, spec["section"], 18, ink, True, True)
    sec_lbl.name = f"P{index:02d}_sec_txt"

    label(slide, 36, 68, 888, 64, spec["action_title"], 28, ink, True)

    if spec.get("chart"):
        raise ValueError("普通版不支持直接内嵌图表，请先导出图片后用 image 字段引入，或使用商用版 Excel 原生图表模块。")
    elif spec.get("image"):
        photo(slide, root, spec["image"], 36, 148, 386, 308)
    else:
        box(slide, 36, 148, 356, 308, ink, S.SNIP_2_DIAG_RECTANGLE)
        label(slide, 60, 168, 308, 34, spec.get("left_title", "现有方案局限"), 17, lime, True)
        label(slide, 60, 212, 304, 108, spec.get("problem", ""), 23, paper, True)
        box(slide, 60, 334, 304, 1.2, teal)
        label(slide, 60, 348, 304, 88, spec.get("impact", ""), 16, paper)

    x_right = 448 if spec.get("image") else 418
    for i, (pt_title, pt_detail) in enumerate(spec["points"]):
        y_card = 148 + 106 * i
        fill = lime if i == 2 else "FFFFFF"
        box(slide, x_right, y_card, 924 - x_right, 96, fill, S.SNIP_2_DIAG_RECTANGLE)
        label(slide, x_right + 14, y_card + 12, 50, 72, f"0{i + 1}", 22, teal, True, True)
        label(slide, x_right + 74, y_card + 8, 836 - x_right, 32, pt_title, 18, ink, True)
        label(slide, x_right + 74, y_card + 42, 836 - x_right, 48, pt_detail, 15.5, ink)

    box(slide, 36, 480, 888, 1.2, teal)
    label(slide, 36, 486, 804, 40, spec["basis"], 15, teal)
    label(slide, 856, 486, 68, 40, str(spec.get("page", index)).zfill(2), 16, ink, True, True)


def build(plan_path: str | Path, out_path: str | Path, overwrite: bool = False) -> Path:
    plan_file = Path(plan_path).resolve()
    out = Path(out_path)
    data = json.loads(plan_file.read_text(encoding="utf-8-sig"))
    project = data.get("project", {})
    slides = data.get("slides", [])
    theme_name = project.get("theme", "jade")
    if theme_name not in THEMES:
        raise ValueError(f"普通版仅内置主题 {list(THEMES.keys())}，收到：{theme_name}")
    theme = THEMES[theme_name]

    if not slides or not project.get("name"):
        raise ValueError("缺少项目名称 (project.name) 或页面列表 (slides)")

    issues = section_errors(
        project.get("competition"),
        [s.get("section") for s in slides],
        full=(project.get("scope") == "full"),
    )
    if issues:
        raise ValueError(" / ".join(issues))

    if out.suffix.lower() != ".pptx":
        raise ValueError("输出路径必须以 .pptx 结尾")
    if out.exists() and not overwrite:
        raise ValueError(f"输出文件已存在：{out}（如需覆盖请传入 --overwrite）")

    prs = Presentation()
    prs.slide_width, prs.slide_height = Pt(960), Pt(540)
    prs.core_properties.author = "Chuangsai Community"
    prs.core_properties.title = project["name"]
    out.parent.mkdir(parents=True, exist_ok=True)

    for idx, spec in enumerate(slides, 1):
        title = str(spec.get("action_title", "")).strip()
        if not title or len(title) > 24 or PLACEHOLDER_PATTERN.search(title):
            raise ValueError(f"第{idx}页总结条须为 24 字以内的真实结论，不得包含占位词：{title}")

        slide = prs.slides.add_slide(prs.slide_layouts[6])
        first_idx = len(slide.shapes)
        is_cover = spec.get("page_type") == "cover"
        bg = slide.background.fill
        bg.solid()
        bg.fore_color.rgb = rgb(theme[0 if is_cover else 3])

        if is_cover:
            render_cover(slide, project, spec, theme, plan_file.parent)
        else:
            points = spec.get("points", [])
            basis = str(spec.get("basis", "")).strip()
            if len(points) != 3 or not basis:
                raise ValueError(f"第{idx}页必须提供 3 组要点 (points) 和底部依据 (basis)")
            if PLACEHOLDER_PATTERN.search(basis):
                raise ValueError(f"第{idx}页底部依据包含未替换的占位词：{basis}")
            render_body(slide, project, spec, theme, plan_file.parent, idx)

        slide.notes_slide.notes_text_frame.text = spec.get("speaker_note", "")
        for sh in list(slide.shapes)[first_idx:]:
            if sh.top >= Pt(145) and not is_cover:
                prefix = "step1_" if sh.left < Pt(410) else "step2_"
                sh.name = prefix + sh.name

    prs.save(out)
    print(f"OK: {out} ({len(slides)} slides)")
    return out


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--plan", required=True, help="Path to plan JSON")
    parser.add_argument("--out", required=True, help="Output .pptx path")
    parser.add_argument("--overwrite", action="store_true", help="Overwrite existing output file")
    args = parser.parse_args()
    build(args.plan, args.out, overwrite=args.overwrite)


if __name__ == "__main__":
    main()
