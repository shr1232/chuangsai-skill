"""Shared competition routing for the planner and editable PPTX builder."""
import re


def is_datiao(competition: str | None) -> bool:
    """Return True only when the target competition is explicitly Da-Tiao (大挑)."""
    name = re.sub(r'[\s“”「」【】"]+', '', competition or '').lower()
    return (
        name in {'大挑', '挑战杯大挑', '挑战杯（大挑）', '挑战杯(大挑)', 'datiao'}
        or '大学生课外学术科技作品竞赛' in name
        or bool(
            re.fullmatch(
                r'(?:\d{4}年?|第[一二三四五六七八九十0-9]+届)?大挑(?:[（(].+[)）]|国赛|省赛|校赛)?',
                name,
            )
        )
    )


def technical_sections(competition: str | None) -> list[str]:
    """Return ordered technical section names required by the competition."""
    stems = ('改善点', '技术支持') if is_datiao(competition) else ('核心技术',)
    return [stem + idx for idx in '一二三' for stem in stems]


def section_errors(competition: str | None, sections: list[str | None], full: bool = False) -> list[str]:
    """Validate technical section labels against the competition rules.

    When ``full=False`` (extract / sample decks), omitted technical slides are allowed,
    but any present technical slide must match the competition's allowed labels.
    """
    expected = technical_sections(competition)
    found: list[tuple[int, str]] = []
    for page_no, raw in enumerate(sections, 1):
        text = re.sub(r'\s+', '', raw or '')
        match = re.match(r'^(改善点|技术支持|验证命题|创新点|核心技术(?=[一二三四五六七八九十0-9]|$))', text)
        if not match:
            continue
        if text == '核心技术' and not full:
            continue
        found.append((page_no, text))

    actual = [label for _, label in found]
    if full and actual != expected:
        return [
            f"[Competition] 应依次为 {'、'.join(expected)}，实际为 {'、'.join(actual) or '未识别到技术栏目'}"
        ]
    return [
        f"[Competition] 第{page_no}页栏目「{label}」不符合当前赛制，应使用 {'、'.join(expected)}"
        for page_no, label in found
        if label not in expected
    ]
