import os
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Optional, Union

# Add repo root and tools to sys.path
REPO_ROOT = Path(__file__).resolve().parent.parent.parent
TOOLS_DIR = REPO_ROOT / "tools"
for p in [str(REPO_ROOT), str(TOOLS_DIR)]:
    if p not in sys.path:
        sys.path.insert(0, p)

try:
    from tools import openxml_core
except ImportError:
    import openxml_core

w_tag = openxml_core.w_tag


def polish_lesson_xml(xml_content: Union[str, bytes, ET.Element]) -> bytes:
    """Polish document.xml for Lesson Plans conforming to Official Letter 5512/BGDDT."""
    if isinstance(xml_content, ET.Element):
        root = xml_content
    elif isinstance(xml_content, str):
        root = ET.fromstring(xml_content)
    else:
        root = ET.fromstring(xml_content.decode("utf-8"))

    # 1. Standardize page margins for Pedagogical Lesson Plan (Top: 20mm, Bottom: 20mm, Left: 25mm, Right: 20mm)
    # 20mm = 1134 dxa, 25mm = 1417 dxa
    for sectPr in root.iter(w_tag('sectPr')):
        openxml_core.set_section_margins(
            sectPr,
            top=1134,
            bottom=1134,
            left=1417,
            right=1134,
            header=567,
            footer=567,
        )

    # 2. Process all tables in the lesson plan
    body = root.find(w_tag('body'))
    if body is not None:
        for elem in list(body):
            if elem.tag != w_tag('tbl'):
                continue

            tbl = elem
            full_text = "".join(tbl.itertext()).strip()

            # Check if this is the school header meta table (Trường, Tổ, Giáo viên)
            is_meta_header = (
                "Trường:" in full_text
                or "Tổ chuyên môn:" in full_text
                or "Giáo viên:" in full_text
            ) and len(tbl.findall(w_tag('tr'))) <= 3

            if is_meta_header:
                openxml_core.clear_table_borders(tbl)
                openxml_core.set_table_width(tbl, width_dxa=9400, jc="center")
                openxml_core.set_column_widths(tbl, ['4700', '4700'])
                for tr in tbl.findall(w_tag('tr')):
                    openxml_core.set_row_cant_split(tr)
                    for tc in tr.findall(w_tag('tc')):
                        openxml_core.remove_cell_shading(tc)
                        openxml_core.set_cell_margins(tc, top=20, bottom=20, left=40, right=40)
                        for p in tc.findall(w_tag('p')):
                            openxml_core.remove_paragraph_indent(p)
                            openxml_core.set_paragraph_spacing(p, before=20, after=20, line=240, line_rule="auto")
                continue

            # Standard Pedagogical Activity / Data Tables (Multi-page tables)
            openxml_core.set_table_width(tbl, width_dxa=9400, jc="center")
            openxml_core.set_table_margins(tbl, top=80, bottom=80, left=100, right=100)

            # High-fidelity Pedagogical borders (Subtle blue / gray)
            border_color = "0D87D3"
            openxml_core.set_table_borders(
                tbl,
                top={'val': 'single', 'sz': '8', 'space': '0', 'color': border_color},
                bottom={'val': 'single', 'sz': '8', 'space': '0', 'color': border_color},
                left={'val': 'single', 'sz': '8', 'space': '0', 'color': border_color},
                right={'val': 'single', 'sz': '8', 'space': '0', 'color': border_color},
                insideH={'val': 'single', 'sz': '4', 'space': '0', 'color': 'D1D5DB'},
                insideV={'val': 'single', 'sz': '4', 'space': '0', 'color': 'D1D5DB'},
            )

            # Determine column counts for width distribution
            tblGrid = tbl.find(w_tag('tblGrid'))
            num_cols = len(tblGrid.findall(w_tag('gridCol'))) if tblGrid is not None else 2
            if num_cols == 2:
                col_widths = ['5000', '4400']  # 5000 dxa: Hoạt động GV-HS (bước 1-4), 4400 dxa: Sản phẩm cần đạt
            elif num_cols == 5:
                col_widths = ['1800', '1800', '2200', '2000', '1600']
            else:
                col_w = str(int(9400 / max(1, num_cols)))
                col_widths = [col_w] * num_cols

            openxml_core.set_column_widths(tbl, col_widths)

            rows = tbl.findall(w_tag('tr'))
            for row_idx, tr in enumerate(rows):
                is_first_row = (row_idx == 0)

                # Crucial for CV 5512: tblHeader repeats table headers across page splits
                if is_first_row:
                    openxml_core.set_row_header(tr, is_header=True)

                # cantSplit prevents table row from being awkwardly sliced mid-page
                openxml_core.set_row_cant_split(tr, cant_split=True)

                cells = tr.findall(w_tag('tc'))
                for c_idx, tc in enumerate(cells):
                    if c_idx < len(col_widths):
                        openxml_core.set_cell_width(tc, col_widths[c_idx])

                    if is_first_row:
                        openxml_core.set_cell_shading(tc, fill_hex="E0F2FE")  # Light blue header background
                    else:
                        openxml_core.remove_cell_shading(tc)

                    openxml_core.set_cell_margins(tc, top=60, bottom=60, left=80, right=80)

                    for p in tc.findall(w_tag('p')):
                        openxml_core.remove_paragraph_indent(p)
                        openxml_core.set_paragraph_spacing(p, before=30, after=30, line=260, line_rule="auto")
                        if is_first_row:
                            openxml_core.set_paragraph_alignment(p, "center")

                        for r in p.findall(w_tag('r')):
                            openxml_core.set_run_font_and_size(
                                r,
                                font_name="Times New Roman",
                                sz=22 if is_first_row else 22,
                                bold=True if is_first_row else None,
                                color="000000" if is_first_row else None,
                            )

    # 3. Polish Headings and Typography
    for p in root.iter(w_tag('p')):
        openxml_core.set_paragraph_spacing(p, line=260, line_rule="auto")
        p_text = "".join(p.itertext()).strip()

        # Main Roman Headings (I. MỤC TIÊU, II. THIẾT BỊ, III. TIẾN TRÌNH DẠY HỌC, IV. HỒ SƠ)
        is_main_heading = bool(re.match(r'^[IVXLCDM]+\.\s+[A-ZÀÁẢÃẠĂẮẰẲẴẶÂẤẦẨẪẬĐÈÉẺẼẸÊẾỀỂỄỆÌÍỈĨỊÒÓỎÕỌÔỐỒỔỖỘƠỚỜỞỠỢÙÚỦŨỤƯỨỪỬỮỰÝỶỸỴ\s]+', p_text))
        if is_main_heading:
            openxml_core.set_paragraph_spacing(p, before=140, after=50)
            for r in p.findall(w_tag('r')):
                openxml_core.set_run_font_and_size(
                    r, font_name="Times New Roman", sz=26, bold=True, color="0D87D3"
                )

        # Activity Title (Hoạt động 1: Mở đầu, Hoạt động 2: Hình thành kiến thức...)
        if p_text.startswith("Hoạt động ") or p_text.startswith("HOẠT ĐỘNG "):
            openxml_core.set_paragraph_spacing(p, before=100, after=40)
            for r in p.findall(w_tag('r')):
                openxml_core.set_run_font_and_size(
                    r, font_name="Times New Roman", sz=24, bold=True, color="0055A5"
                )

        # Step Title (Bước 1: Chuyển giao nhiệm vụ, Bước 2: Thực hiện nhiệm vụ...)
        if bool(re.match(r'^\*?\s*Bước\s+\d+:', p_text)):
            openxml_core.set_paragraph_spacing(p, before=50, after=20)
            for r in p.findall(w_tag('r')):
                openxml_core.set_run_font_and_size(
                    r, font_name="Times New Roman", sz=22, bold=True, color="B91C1C"
                )

        # Standard font
        for r in p.findall(w_tag('r')):
            openxml_core.set_run_font_and_size(r, font_name="Times New Roman")

    return openxml_core.serialize_xml(root, "word/document.xml")


def polish_lesson_docx_file(docx_path: str):
    """Polish the lesson plan docx file in place using openxml_core.docx_context."""
    with openxml_core.docx_context(docx_path) as ctx:
        doc_xml_path = "word/document.xml"
        if ctx.exists(doc_xml_path):
            root = ctx.read_xml(doc_xml_path)
            new_xml = polish_lesson_xml(root)
            ctx.write_xml(doc_xml_path, new_xml)

    print(f"Polished {docx_path} to Official Letter 5512/BGDDT lesson plan standard!")


if __name__ == "__main__":
    target = sys.argv[1] if len(sys.argv) > 1 else "lesson_plan.docx"
    polish_lesson_docx_file(target)
