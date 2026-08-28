import subprocess
import unittest
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
SCRIPT_PATH = PROJECT_ROOT / "tools" / "render_and_compare.sh"


class TestRenderAndCompareScript(unittest.TestCase):
    def test_help_contains_mode_option(self):
        result = subprocess.run(
            [str(SCRIPT_PATH), "--help"],
            capture_output=True,
            text=True
        )
        self.assertEqual(result.returncode, 0)
        self.assertIn("--mode", result.stdout)
        self.assertIn("template", result.stdout)
        self.assertIn("full", result.stdout)

    def test_help_contains_filter_options(self):
        result = subprocess.run(
            [str(SCRIPT_PATH), "--help"],
            capture_output=True,
            text=True
        )
        self.assertEqual(result.returncode, 0)
        self.assertIn("--filter", result.stdout)
        self.assertIn("--no-filter", result.stdout)

    def test_nonexistent_filter_rejected(self):
        result = subprocess.run(
            [str(SCRIPT_PATH), "dummy.qmd", "dummy.docx", "--filter", "/non/existent/filter.lua"],
            capture_output=True,
            text=True
        )
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("Lua filter không tồn tại", result.stderr)


    def test_invalid_mode_rejected(self):
        result = subprocess.run(
            [str(SCRIPT_PATH), "dummy.qmd", "dummy.docx", "--mode", "invalid_mode"],
            capture_output=True,
            text=True
        )
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("Chế độ so sánh không hợp lệ", result.stderr)


if __name__ == "__main__":
    unittest.main()
