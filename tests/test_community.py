"""Unit tests for chuangsai-community."""
import json
import sys
import tempfile
import unittest
from pathlib import Path

from pptx import Presentation

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import competition_rules  # noqa: E402
import make_deck  # noqa: E402
import plan_deck  # noqa: E402


class TestCommunityEdition(unittest.TestCase):
    def test_competition_routing(self):
        self.assertTrue(competition_rules.is_datiao("大挑"))
        self.assertTrue(competition_rules.is_datiao("挑战杯全国大学生课外学术科技作品竞赛"))
        self.assertFalse(competition_rules.is_datiao("小挑"))
        self.assertFalse(competition_rules.is_datiao("国创"))
        self.assertFalse(competition_rules.is_datiao("发明杯"))

        self.assertEqual(
            competition_rules.technical_sections("大挑"),
            ["改善点一", "技术支持一", "改善点二", "技术支持二", "改善点三", "技术支持三"],
        )
        self.assertEqual(
            competition_rules.technical_sections("国创"),
            ["核心技术一", "核心技术二", "核心技术三"],
        )

    def test_plan_deck_counts(self):
        p_big = plan_deck.build_plan("测试项目", "一句话简介", competition="大挑")
        self.assertEqual(len(p_big["slides"]), 23)
        self.assertEqual(
            competition_rules.section_errors("大挑", [s["section"] for s in p_big["slides"]], full=True),
            [],
        )

        p_std = plan_deck.build_plan("测试项目", "一句话简介", competition="国创")
        self.assertEqual(len(p_std["slides"]), 20)
        self.assertEqual(
            competition_rules.section_errors("国创", [s["section"] for s in p_std["slides"]], full=True),
            [],
        )

    def test_section_mismatch_blocked(self):
        errs = competition_rules.section_errors("国创", ["改善点一", "技术支持一"], full=False)
        self.assertTrue(len(errs) == 2)

    def test_sample_plan_builds_valid_pptx(self):
        sample_json = ROOT / "examples" / "sample_plan.json"
        with tempfile.TemporaryDirectory() as tmp:
            out_pptx = Path(tmp) / "sample.pptx"
            make_deck.build(sample_json, out_pptx)
            self.assertTrue(out_pptx.is_file())
            prs = Presentation(str(out_pptx))
            self.assertEqual(len(prs.slides), 4)
            # Ensure all visible text runs are >= 15pt
            for slide in prs.slides:
                for sh in slide.shapes:
                    if sh.has_text_frame:
                        for para in sh.text_frame.paragraphs:
                            for run in para.runs:
                                if run.font.size is not None:
                                    self.assertGreaterEqual(run.font.size.pt, 15.0)

    def test_placeholder_rejected(self):
        bad_plan = {
            "project": {"name": "测试", "brief": "简介", "competition": "国创", "scope": "extract"},
            "slides": [
                {
                    "page": 1,
                    "page_type": "cover",
                    "section": "项目封面",
                    "action_title": "请替换为真实标题",
                }
            ],
        }
        with tempfile.TemporaryDirectory() as tmp:
            plan_path = Path(tmp) / "bad.json"
            plan_path.write_text(json.dumps(bad_plan, ensure_ascii=False), encoding="utf-8")
            with self.assertRaises(ValueError):
                make_deck.build(plan_path, Path(tmp) / "out.pptx")


if __name__ == "__main__":
    unittest.main()
