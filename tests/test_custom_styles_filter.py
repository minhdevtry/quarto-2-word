import os
import shutil
import subprocess
import tempfile
import unittest
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
FILTER_PATH = REPO_ROOT / "tools" / "filters" / "custom_styles.lua"


class TestCustomStylesFilter(unittest.TestCase):
    def setUp(self):
        self.test_dir = tempfile.mkdtemp(prefix="test_lua_filter_")

    def tearDown(self):
        shutil.rmtree(self.test_dir, ignore_errors=True)

    def _run_pandoc_to_docx(self, md_content: str) -> str:
        """Helper to run pandoc with custom_styles.lua filter and output docx."""
        md_file = os.path.join(self.test_dir, "input.md")
        docx_file = os.path.join(self.test_dir, "output.docx")
        with open(md_file, "w", encoding="utf-8") as f:
            f.write(md_content)

        cmd = [
            "pandoc",
            md_file,
            "-o",
            docx_file,
            f"--lua-filter={FILTER_PATH}",
        ]
        result = subprocess.run(cmd, capture_output=True, text=True)
        self.assertEqual(
            result.returncode,
            0,
            f"Pandoc failed with stderr:\n{result.stderr}\nstdout:\n{result.stdout}",
        )
        self.assertTrue(os.path.exists(docx_file))
        return docx_file

    def _get_document_xml(self, docx_path: str) -> str:
        """Extract word/document.xml as string."""
        with zipfile.ZipFile(docx_path, "r") as z:
            return z.read("word/document.xml").decode("utf-8")

    def test_filter_file_exists(self):
        """Verify the filter file exists."""
        self.assertTrue(FILTER_PATH.exists(), f"Filter file does not exist at {FILTER_PATH}")

    def test_div_custom_styles(self):
        """Verify Div elements receive appropriate custom-style paragraph styles."""
        md = """
::: {.callout-note}
This is a callout note.
:::

::: {.box-theory}
This is a theory box.
:::

::: {.question-card}
Question 1: What is 2 + 2?
:::

::: {.callout-tip}
Tip for solving this problem.
:::

::: {.callout-warning}
Warning about common mistake.
:::

::: {.custom-style-ImportantSummary}
Summary text.
:::
"""
        docx = self._run_pandoc_to_docx(md)
        doc_xml = self._get_document_xml(docx)

        # Theory / Note boxes
        self.assertTrue(
            'w:val="TheoryBox"' in doc_xml or 'w:val="CalloutNote"' in doc_xml,
            "Expected TheoryBox or CalloutNote style in document.xml",
        )
        # Question card
        self.assertTrue(
            'w:val="QuestionCard"' in doc_xml or 'w:val="QuestionBox"' in doc_xml,
            "Expected QuestionCard style in document.xml",
        )
        # Tip box
        self.assertTrue(
            'w:val="TipBox"' in doc_xml or 'w:val="CalloutTip"' in doc_xml,
            "Expected TipBox or CalloutTip style in document.xml",
        )
        # Warning box
        self.assertTrue(
            'w:val="WarningBox"' in doc_xml or 'w:val="CalloutWarning"' in doc_xml,
            "Expected WarningBox or CalloutWarning style in document.xml",
        )
        # Custom class shortcut
        self.assertIn('w:val="ImportantSummary"', doc_xml)

    def test_span_custom_styles(self):
        """Verify Span elements with classes or inline styles receive character styles."""
        md = """
Paragraph with [Red colored text]{.red-text} and [Green text]{.green-text}.

Also [Blue text]{.blue-text} and [Marked text]{.highlight}.

Inline styled: [Explicit Red]{style="color: #FF0000; font-weight: bold;"}

And [Explicit Green]{style="color: #008000;"}.
"""
        docx = self._run_pandoc_to_docx(md)
        doc_xml = self._get_document_xml(docx)

        self.assertIn('w:val="RedText"', doc_xml)
        self.assertIn('w:val="GreenText"', doc_xml)
        self.assertIn('w:val="BlueText"', doc_xml)
        self.assertIn('w:val="Highlight"', doc_xml)

    def test_table_cantsplit_and_tblheader(self):
        """Verify Table rows get cantSplit and table headers get tblHeader."""
        md = """
| Header 1 | Header 2 |
|---|---|
| Row 1 Col 1 | Row 1 Col 2 |
| Row 2 Col 1 | Row 2 Col 2 |
: My Sample Table {.booktabs-table}
"""
        docx = self._run_pandoc_to_docx(md)
        doc_xml = self._get_document_xml(docx)

        # Must have cantSplit in trPr
        self.assertIn("w:cantSplit", doc_xml)
        # Must have tblHeader in header row trPr
        self.assertIn("w:tblHeader", doc_xml)

    def test_libreoffice_compatibility(self):
        """Verify the generated DOCX can be opened and converted by LibreOffice without error."""
        md = """
# Test Section

::: {.callout-note}
A note box.
:::

[Warning in red]{.red-text}

| Col A | Col B |
|---|---|
| 1 | 2 |
| 3 | 4 |
"""
        docx = self._run_pandoc_to_docx(md)
        pdf_out = os.path.join(self.test_dir, "output.pdf")

        cmd = [
            "libreoffice",
            "--headless",
            "--convert-to",
            "pdf",
            docx,
            "--outdir",
            self.test_dir,
        ]
        result = subprocess.run(cmd, capture_output=True, text=True)
        self.assertEqual(
            result.returncode,
            0,
            f"LibreOffice conversion failed: {result.stderr}",
        )
        self.assertTrue(os.path.exists(pdf_out))


if __name__ == "__main__":
    unittest.main()
