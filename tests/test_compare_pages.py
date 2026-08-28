import json
import os
import shutil
import tempfile
import unittest
from pathlib import Path
from PIL import Image

import sys
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))
import compare_pages


class TestComparePagesMode(unittest.TestCase):
    def setUp(self):
        self.test_dir = Path(tempfile.mkdtemp(prefix="test_compare_pages_"))
        self.template_dir = self.test_dir / "template"
        self.candidate_dir = self.test_dir / "candidate"
        self.out_dir = self.test_dir / "out"

        self.template_dir.mkdir()
        self.candidate_dir.mkdir()
        self.out_dir.mkdir()

    def tearDown(self):
        shutil.rmtree(self.test_dir, ignore_errors=True)

    def _create_test_image(self, path: Path, color=(255, 255, 255), size=(200, 200)):
        img = Image.new("RGB", size, color)
        img.save(path)

    def test_full_mode_with_extra_candidate_pages_fails(self):
        # 1 template page, 3 candidate pages
        self._create_test_image(self.template_dir / "page-001.png", color=(255, 255, 255))
        self._create_test_image(self.candidate_dir / "page-001.png", color=(255, 255, 255))
        self._create_test_image(self.candidate_dir / "page-002.png", color=(240, 240, 240))
        self._create_test_image(self.candidate_dir / "page-003.png", color=(230, 230, 230))

        cmd_args = [
            str(self.template_dir),
            str(self.candidate_dir),
            "--out", str(self.out_dir),
            "--mode", "full",
            "--threshold", "90.0"
        ]

        orig_argv = sys.argv
        try:
            sys.argv = ["compare_pages.py"] + cmd_args
            with self.assertRaises(SystemExit) as cm:
                compare_pages.main()
            self.assertEqual(cm.exception.code, 1)
        finally:
            sys.argv = orig_argv

        with open(self.out_dir / "report.json", "r", encoding="utf-8") as f:
            report_data = json.load(f)

        self.assertFalse(report_data["passed"])
        self.assertFalse(report_data["page_count_match"])
        self.assertLess(report_data["overall_score"], 40.0)

    def test_template_mode_with_extra_candidate_pages_passes(self):
        # 1 template page, 3 candidate pages
        self._create_test_image(self.template_dir / "page-001.png", color=(255, 255, 255))
        self._create_test_image(self.candidate_dir / "page-001.png", color=(255, 255, 255))
        self._create_test_image(self.candidate_dir / "page-002.png", color=(240, 240, 240))
        self._create_test_image(self.candidate_dir / "page-003.png", color=(230, 230, 230))

        cmd_args = [
            str(self.template_dir),
            str(self.candidate_dir),
            "--out", str(self.out_dir),
            "--mode", "template",
            "--threshold", "90.0"
        ]

        orig_argv = sys.argv
        try:
            sys.argv = ["compare_pages.py"] + cmd_args
            with self.assertRaises(SystemExit) as cm:
                compare_pages.main()
            self.assertEqual(cm.exception.code, 0)
        finally:
            sys.argv = orig_argv

        with open(self.out_dir / "report.json", "r", encoding="utf-8") as f:
            report_data = json.load(f)

        self.assertTrue(report_data["passed"])
        self.assertGreaterEqual(report_data["overall_score"], 90.0)
        self.assertEqual(report_data.get("mode"), "template")

        pages = report_data["pages"]
        self.assertEqual(len(pages), 3)
        self.assertEqual(pages[0]["page"], 1)
        self.assertEqual(pages[0]["status"], "PASS")
        self.assertEqual(pages[0]["score"], 100.0)

        for p in pages[1:]:
            self.assertIn(p["status"], ["INFO", "EXTRA_PAGE", "SKIPPED", "EXTRA_PAGE_INFO"])
            if p.get("score") is not None:
                self.assertNotEqual(p["score"], 0.0)

    def test_template_mode_with_missing_page_fails(self):
        # 2 template pages, but candidate only has 1 page
        self._create_test_image(self.template_dir / "page-001.png", color=(255, 255, 255))
        self._create_test_image(self.template_dir / "page-002.png", color=(255, 255, 255))
        self._create_test_image(self.candidate_dir / "page-001.png", color=(255, 255, 255))

        cmd_args = [
            str(self.template_dir),
            str(self.candidate_dir),
            "--out", str(self.out_dir),
            "--mode", "template",
            "--threshold", "90.0"
        ]

        orig_argv = sys.argv
        try:
            sys.argv = ["compare_pages.py"] + cmd_args
            with self.assertRaises(SystemExit) as cm:
                compare_pages.main()
            self.assertEqual(cm.exception.code, 1)
        finally:
            sys.argv = orig_argv

    def test_default_threshold_by_mode(self):
        # In template mode, default threshold should be 80.0
        self._create_test_image(self.template_dir / "page-001.png", color=(255, 255, 255))
        self._create_test_image(self.candidate_dir / "page-001.png", color=(255, 255, 255))

        cmd_args = [
            str(self.template_dir),
            str(self.candidate_dir),
            "--out", str(self.out_dir),
            "--mode", "template"
        ]

        orig_argv = sys.argv
        try:
            sys.argv = ["compare_pages.py"] + cmd_args
            with self.assertRaises(SystemExit) as cm:
                compare_pages.main()
            self.assertEqual(cm.exception.code, 0)
        finally:
            sys.argv = orig_argv

        with open(self.out_dir / "report.json", "r", encoding="utf-8") as f:
            report_data = json.load(f)

        self.assertEqual(report_data["threshold"], 80.0)
        self.assertTrue(report_data["passed"])

    def test_report_markdown_contains_mode_info(self):
        self._create_test_image(self.template_dir / "page-001.png", color=(255, 255, 255))
        self._create_test_image(self.candidate_dir / "page-001.png", color=(255, 255, 255))
        self._create_test_image(self.candidate_dir / "page-002.png", color=(250, 250, 250))

        cmd_args = [
            str(self.template_dir),
            str(self.candidate_dir),
            "--out", str(self.out_dir),
            "--mode", "template"
        ]

        orig_argv = sys.argv
        try:
            sys.argv = ["compare_pages.py"] + cmd_args
            with self.assertRaises(SystemExit) as cm:
                compare_pages.main()
            self.assertEqual(cm.exception.code, 0)
        finally:
            sys.argv = orig_argv

        with open(self.out_dir / "report.md", "r", encoding="utf-8") as f:
            md_content = f.read()

        self.assertIn("Chế độ so sánh", md_content)
        self.assertIn("template", md_content)
        self.assertIn("ℹ️ INFO", md_content)


if __name__ == "__main__":
    unittest.main()
