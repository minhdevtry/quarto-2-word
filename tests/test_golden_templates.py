import json
import os
import shutil
import subprocess
import tempfile
import unittest
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
TOOLS_DIR = REPO_ROOT / "tools"
REGISTRY_PATH = REPO_ROOT / "goldens" / "registry.md"
Q2W_BIN = TOOLS_DIR / "q2w.py"
PYTHON_BIN = TOOLS_DIR / ".venv" / "bin" / "python3"
if not PYTHON_BIN.exists():
    import sys
    PYTHON_BIN = Path(sys.executable)

w_namespace = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"


class TestGoldenTemplates(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.mkdtemp(prefix="test_goldens_")

    def tearDown(self):
        shutil.rmtree(self.temp_dir, ignore_errors=True)

    def run_q2w(self, *args):
        cmd = [str(PYTHON_BIN), str(Q2W_BIN)] + list(args)
        return subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            cwd=str(REPO_ROOT),
        )

    def _extract_document_xml(self, docx_path: Path) -> ET.Element:
        with zipfile.ZipFile(docx_path, "r") as z:
            xml_bytes = z.read("word/document.xml")
            return ET.fromstring(xml_bytes)

    def test_registry_contains_both_new_goldens(self):
        """Verify goldens/registry.md contains administrative-vn-nd30 and lesson-plan-5512."""
        self.assertTrue(REGISTRY_PATH.exists(), f"Registry file not found at {REGISTRY_PATH}")
        content = REGISTRY_PATH.read_text(encoding="utf-8")

        # Check table entries
        self.assertIn("administrative-vn-nd30", content)
        self.assertIn("lesson-plan-5512", content)

        # Check section details
        self.assertTrue(
            "Mẫu Vàng: `administrative-vn-nd30`" in content or "Mẫu Vàng: administrative-vn-nd30" in content
        )
        self.assertTrue(
            "Mẫu Vàng: `lesson-plan-5512`" in content or "Mẫu Vàng: lesson-plan-5512" in content
        )

    def test_q2w_list_goldens_includes_new_templates(self):
        """Verify q2w list-goldens lists both new golden templates in text and json."""
        res_txt = self.run_q2w("list-goldens")
        self.assertEqual(res_txt.returncode, 0)
        self.assertIn("administrative-vn-nd30", res_txt.stdout)
        self.assertIn("lesson-plan-5512", res_txt.stdout)

        res_json = self.run_q2w("list-goldens", "--json")
        self.assertEqual(res_json.returncode, 0)
        data = json.loads(res_json.stdout)
        gids = [item.get("id") for item in data] if isinstance(data, list) else list(data.keys())
        self.assertIn("administrative-vn-nd30", gids)
        self.assertIn("lesson-plan-5512", gids)

    def test_administrative_golden_files_exist(self):
        """Verify all files exist in goldens/administrative-vn-nd30/."""
        admin_dir = REPO_ROOT / "goldens" / "administrative-vn-nd30"
        self.assertTrue(admin_dir.is_dir(), f"{admin_dir} directory is missing")

        qmd_files = list(admin_dir.glob("*.qmd"))
        self.assertTrue(len(qmd_files) >= 1, "Missing .qmd file in administrative-vn-nd30")
        self.assertTrue((admin_dir / "template.docx").exists(), "Missing template.docx in administrative-vn-nd30")
        self.assertTrue((admin_dir / "polish_admin_docx.py").exists(), "Missing polish_admin_docx.py in administrative-vn-nd30")
        self.assertTrue((admin_dir / "README.md").exists(), "Missing README.md in administrative-vn-nd30")

    def test_lesson_plan_golden_files_exist(self):
        """Verify all files exist in goldens/lesson-plan-5512/."""
        lesson_dir = REPO_ROOT / "goldens" / "lesson-plan-5512"
        self.assertTrue(lesson_dir.is_dir(), f"{lesson_dir} directory is missing")

        qmd_files = list(lesson_dir.glob("*.qmd"))
        self.assertTrue(len(qmd_files) >= 1, "Missing .qmd file in lesson-plan-5512")
        self.assertTrue((lesson_dir / "template.docx").exists(), "Missing template.docx in lesson-plan-5512")
        self.assertTrue((lesson_dir / "polish_lesson_docx.py").exists(), "Missing polish_lesson_docx.py in lesson-plan-5512")
        self.assertTrue((lesson_dir / "README.md").exists(), "Missing README.md in lesson-plan-5512")

    def test_init_and_build_administrative_golden(self):
        """Verify q2w init and build for administrative-vn-nd30."""
        target = Path(self.temp_dir) / "test_admin_doc"
        doc_title = "KẾ HOẠCH TỔ CHỨC HỘI NGHỊ KHOA HỌC NĂM 2026"
        res_init = self.run_q2w("init", "administrative-vn-nd30", str(target), doc_title)
        self.assertEqual(res_init.returncode, 0, f"Init failed: {res_init.stderr}")

        self.assertTrue((target / "template.docx").exists())
        self.assertTrue((target / "polish_admin_docx.py").exists())
        self.assertTrue((target / "README.md").exists())

        qmd_files = list(target.glob("*.qmd"))
        self.assertTrue(len(qmd_files) >= 1)
        qmd_file = qmd_files[0]

        # Build
        res_build = self.run_q2w("build", str(qmd_file))
        self.assertEqual(res_build.returncode, 0, f"Build failed: {res_build.stderr}\n{res_build.stdout}")

        docx_file = target / f"{qmd_file.stem}.docx"
        self.assertTrue(docx_file.exists())
        self.assertGreater(docx_file.stat().st_size, 2000)

        # Inspect OpenXML
        root = self._extract_document_xml(docx_file)
        # Check margins in sectPr (ND30: left margin >= 1700 dxa ~ 30mm)
        sectPr = root.find(f".//{{{w_namespace}}}sectPr")
        self.assertIsNotNone(sectPr)
        pgMar = sectPr.find(f"{{{w_namespace}}}pgMar")
        self.assertIsNotNone(pgMar)
        left_margin = int(pgMar.attrib.get(f"{{{w_namespace}}}left", "0"))
        self.assertGreaterEqual(left_margin, 1700, f"Left margin should be >= 1700 dxa for ND30, got {left_margin}")

        # Test LibreOffice headless conversion
        pdf_file = target / f"{qmd_file.stem}.pdf"
        cmd = ["libreoffice", "--headless", "--convert-to", "pdf", str(docx_file), "--outdir", str(target)]
        lo_res = subprocess.run(cmd, capture_output=True, text=True)
        self.assertEqual(lo_res.returncode, 0, f"LibreOffice conversion failed: {lo_res.stderr}")
        self.assertTrue(pdf_file.exists())

    def test_init_and_build_lesson_plan_golden(self):
        """Verify q2w init and build for lesson-plan-5512."""
        target = Path(self.temp_dir) / "test_lesson_doc"
        doc_title = "KẾ HOẠCH BÀI DẠY: BÀI 1 - TẬP HỢP CÁC SỐ HỮU TỈ"
        res_init = self.run_q2w("init", "lesson-plan-5512", str(target), doc_title)
        self.assertEqual(res_init.returncode, 0, f"Init failed: {res_init.stderr}")

        self.assertTrue((target / "template.docx").exists())
        self.assertTrue((target / "polish_lesson_docx.py").exists())
        self.assertTrue((target / "README.md").exists())

        qmd_files = list(target.glob("*.qmd"))
        self.assertTrue(len(qmd_files) >= 1)
        qmd_file = qmd_files[0]

        # Build
        res_build = self.run_q2w("build", str(qmd_file))
        self.assertEqual(res_build.returncode, 0, f"Build failed: {res_build.stderr}\n{res_build.stdout}")

        docx_file = target / f"{qmd_file.stem}.docx"
        self.assertTrue(docx_file.exists())
        self.assertGreater(docx_file.stat().st_size, 2000)

        # Inspect OpenXML
        root = self._extract_document_xml(docx_file)
        # Check table properties: cantSplit and tblHeader
        tables = root.findall(f".//{{{w_namespace}}}tbl")
        self.assertTrue(len(tables) >= 1, "Must contain at least 1 table in lesson plan")

        has_cant_split = False
        has_tbl_header = False
        for tbl in tables:
            for tr in tbl.findall(f"{{{w_namespace}}}tr"):
                trPr = tr.find(f"{{{w_namespace}}}trPr")
                if trPr is not None:
                    if trPr.find(f"{{{w_namespace}}}cantSplit") is not None:
                        has_cant_split = True
                    if trPr.find(f"{{{w_namespace}}}tblHeader") is not None:
                        has_tbl_header = True

        self.assertTrue(has_cant_split, "Table rows should have w:cantSplit")
        self.assertTrue(has_tbl_header, "Table header rows should have w:tblHeader")

        # Test LibreOffice headless conversion
        pdf_file = target / f"{qmd_file.stem}.pdf"
        cmd = ["libreoffice", "--headless", "--convert-to", "pdf", str(docx_file), "--outdir", str(target)]
        lo_res = subprocess.run(cmd, capture_output=True, text=True)
        self.assertEqual(lo_res.returncode, 0, f"LibreOffice conversion failed: {lo_res.stderr}")
        self.assertTrue(pdf_file.exists())


if __name__ == "__main__":
    unittest.main()
