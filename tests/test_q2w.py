import json
import os
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
Q2W_BIN = PROJECT_ROOT / "tools" / "q2w.py"
PYTHON_BIN = PROJECT_ROOT / "tools" / ".venv" / "bin" / "python3"
if not PYTHON_BIN.exists():
    import sys
    PYTHON_BIN = Path(sys.executable)


class TestQ2WCLI(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.mkdtemp(prefix="test_q2w_")

    def tearDown(self):
        shutil.rmtree(self.temp_dir, ignore_errors=True)

    def run_q2w(self, *args):
        cmd = [str(PYTHON_BIN), str(Q2W_BIN)] + list(args)
        return subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            cwd=str(PROJECT_ROOT)
        )

    def test_root_help(self):
        res = self.run_q2w("--help")
        self.assertEqual(res.returncode, 0)
        self.assertIn("init", res.stdout)
        self.assertIn("build", res.stdout)
        self.assertIn("diff", res.stdout)
        self.assertIn("list-goldens", res.stdout)

    def test_no_args_shows_help(self):
        res = self.run_q2w()
        self.assertEqual(res.returncode, 0)
        self.assertIn("usage: q2w", res.stdout)

    def test_subcommand_helps(self):
        for subcmd in ["init", "build", "diff", "list-goldens"]:
            res = self.run_q2w(subcmd, "--help")
            self.assertEqual(res.returncode, 0, f"Failed for subcmd: {subcmd}")
            self.assertIn(subcmd, res.stdout.lower() + res.stderr.lower())

    def test_list_goldens_text(self):
        res = self.run_q2w("list-goldens")
        self.assertEqual(res.returncode, 0)
        self.assertIn("homework-math7", res.stdout)
        self.assertIn("academic-report-vn", res.stdout)

    def test_list_goldens_json(self):
        res = self.run_q2w("list-goldens", "--json")
        self.assertEqual(res.returncode, 0)
        data = json.loads(res.stdout)
        self.assertIsInstance(data, (list, dict))
        if isinstance(data, list):
            ids = [item.get("id") for item in data]
        else:
            ids = list(data.keys())
        self.assertIn("homework-math7", ids)
        self.assertIn("academic-report-vn", ids)

    def test_init_invalid_golden(self):
        target = Path(self.temp_dir) / "invalid_doc"
        res = self.run_q2w("init", "non-existent-golden-id", str(target))
        self.assertNotEqual(res.returncode, 0)
        self.assertIn("homework-math7", res.stderr + res.stdout)

    def test_init_homework_golden(self):
        target = Path(self.temp_dir) / "my_homework"
        doc_title = "PHIẾU HỌC TẬP SỐ 99: HÌNH HỌC TRỰC QUAN"
        res = self.run_q2w("init", "homework-math7", str(target), doc_title)
        self.assertEqual(res.returncode, 0, f"Stderr: {res.stderr}")
        self.assertTrue(target.exists())
        self.assertTrue((target / "homework_template.docx").exists())
        self.assertTrue((target / "polish_homework_docx.py").exists())
        self.assertTrue((target / "media").is_dir())
        self.assertTrue((target / "media" / "image1.jpeg").exists())
        
        # Check qmd file exists
        qmd_files = list(target.glob("*.qmd"))
        self.assertTrue(len(qmd_files) >= 1)
        qmd_content = qmd_files[0].read_text(encoding="utf-8")
        self.assertIn(doc_title, qmd_content)
        self.assertIn("homework_template.docx", qmd_content)

        # Check README.md
        readme_file = target / "README.md"
        self.assertTrue(readme_file.exists())
        readme_content = readme_file.read_text(encoding="utf-8")
        self.assertIn("homework-math7", readme_content)

    def test_init_academic_golden(self):
        target = Path(self.temp_dir) / "my_academic_paper"
        doc_title = "NGHIÊN CỨU ỨNG DỤNG MÔ HÌNH HỌC MÁY TRONG DỰ ĐOÁN THỜI TIẾT"
        res = self.run_q2w("init", "academic-report-vn", str(target), doc_title)
        self.assertEqual(res.returncode, 0, f"Stderr: {res.stderr}")
        self.assertTrue(target.exists())
        self.assertTrue((target / "custom_vn_template.docx").exists())
        self.assertTrue((target / "polish_docx.py").exists())
        self.assertTrue((target / "references.bib").exists())

        # Check qmd file exists
        qmd_files = list(target.glob("*.qmd"))
        self.assertTrue(len(qmd_files) >= 1)
        qmd_content = qmd_files[0].read_text(encoding="utf-8")
        self.assertIn(doc_title, qmd_content)
        self.assertIn("custom_vn_template.docx", qmd_content)

    def test_init_administrative_golden(self):
        target = Path(self.temp_dir) / "my_administrative_doc"
        doc_title = "KẾ HOẠCH TRIỂN KHAI NGHỊ ĐỊNH 30/2020/NĐ-CP"
        res = self.run_q2w("init", "administrative-vn-nd30", str(target), doc_title)
        self.assertEqual(res.returncode, 0, f"Stderr: {res.stderr}")
        self.assertTrue(target.exists())
        self.assertTrue((target / "template.docx").exists())
        self.assertTrue((target / "polish_admin_docx.py").exists())
        self.assertTrue((target / "administrative.qmd").exists())

    def test_init_lesson_plan_golden(self):
        target = Path(self.temp_dir) / "my_lesson_plan"
        doc_title = "KẾ HOẠCH BÀI DẠY MÔN TOÁN LỚP 7"
        res = self.run_q2w("init", "lesson-plan-5512", str(target), doc_title)
        self.assertEqual(res.returncode, 0, f"Stderr: {res.stderr}")
        self.assertTrue(target.exists())
        self.assertTrue((target / "template.docx").exists())
        self.assertTrue((target / "polish_lesson_docx.py").exists())
        self.assertTrue((target / "lesson_plan.qmd").exists())

    def test_build_nonexistent_qmd(self):
        res = self.run_q2w("build", "/non/existent/path/file.qmd")
        self.assertNotEqual(res.returncode, 0)
        self.assertIn("không tồn tại", res.stderr.lower() + res.stdout.lower())

    def test_build_invalid_extension(self):
        dummy_file = Path(self.temp_dir) / "test.txt"
        dummy_file.write_text("hello", encoding="utf-8")
        res = self.run_q2w("build", str(dummy_file))
        self.assertNotEqual(res.returncode, 0)
        self.assertIn(".qmd", res.stderr.lower() + res.stdout.lower())

    def test_init_and_build_end_to_end(self):
        target = Path(self.temp_dir) / "e2e_doc"
        doc_title = "BÁO CÁO NGHIỆM THU CLI TP-5"
        init_res = self.run_q2w("init", "academic-report-vn", str(target), doc_title)
        self.assertEqual(init_res.returncode, 0)

        qmd_files = list(target.glob("*.qmd"))
        self.assertTrue(len(qmd_files) == 1)
        qmd_file = qmd_files[0]

        # Build using q2w
        build_res = self.run_q2w("build", str(qmd_file))
        self.assertEqual(build_res.returncode, 0, f"Build stderr: {build_res.stderr}\nstdout: {build_res.stdout}")
        
        docx_file = target / f"{qmd_file.stem}.docx"
        self.assertTrue(docx_file.exists())
        self.assertGreater(docx_file.stat().st_size, 1000)

    def test_build_no_polish(self):
        target = Path(self.temp_dir) / "no_polish_doc"
        init_res = self.run_q2w("init", "academic-report-vn", str(target), "Test No Polish")
        self.assertEqual(init_res.returncode, 0)

        qmd_file = target / "document.qmd"
        build_res = self.run_q2w("build", str(qmd_file), "--no-polish")
        self.assertEqual(build_res.returncode, 0)
        self.assertIn("Bỏ qua bước Polish", build_res.stdout)

    def test_diff_missing_file(self):
        res = self.run_q2w("diff", "/non/existent/a.qmd", "/non/existent/b.docx")
        self.assertNotEqual(res.returncode, 0)


if __name__ == "__main__":
    unittest.main()
