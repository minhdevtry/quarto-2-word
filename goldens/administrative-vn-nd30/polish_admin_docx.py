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


def polish_administrative_xml(xml_content: Union[str, bytes, ET.Element]) -> bytes:
    """Polish document.xml according to Vietnamese Administrative Document Standard (Decree 30/2020/ND-CP)."""
    if isinstance(xml_content, ET.Element):
        root = xml_content
    elif isinstance(xml_content, str):
        root = ET.fromstring(xml_content)
    else:
        root = ET.fromstring(xml_content.decode("utf-8"))

    # 1. Standardize page margins for Decree 30 (Top: 20mm, Bottom: 20mm, Left: 30mm, Right: 15mm)
    # 20mm = 1134 dxa, 30mm = 1701 dxa, 15mm = 850 dxa
    for sectPr in root.iter(w_tag('sectPr')):
        openxml_core.set_section_margins(
            sectPr,
            top=1134,
            bottom=1134,
            left=1701,
            right=850,
            header=567,
            footer=567,
        )

    # 2. Process all tables in the document
    body = root.find(w_tag('body'))
    if body is not None:
        for elem in list(body):
            if elem.tag != w_tag('tbl'):
                continue

            tbl = elem
            full_text = "".join(tbl.itertext()).strip()

            # A. HEADER TABLE (Quốc hiệu, Tiêu ngữ, Cơ quan ban hành, Số ký hiệu)
            is_header_tbl = (
                "CỘNG HÒA XÃ HỘI CHỦ NGHĨA VIỆT NAM" in full_text
                or "Độc lập - Tự do - Hạnh phúc" in full_text
                or "Số:" in full_text
                or "Số :" in full_text
            )

            # B. FOOTER / SIGNATURE TABLE (Nơi nhận, Chức vụ, Chữ ký)
            is_signature_tbl = (
                "Nơi nhận:" in full_text
                or "Nơi nhận" in full_text
                or "THỦ TRƯỞNG" in full_text
                or "GIÁM ĐỐC" in full_text
                or "HIỆU TRƯỞNG" in full_text
                or "CHỦ TỊCH" in full_text
                or "Ký, ghi rõ họ tên" in full_text
                or "Ký và đóng dấu" in full_text
            )

            if is_header_tbl or is_signature_tbl:
                # Borderless administrative header/footer table
                openxml_core.clear_table_borders(tbl)
                openxml_core.set_table_width(tbl, width_dxa=9070, jc="center")
                openxml_core.set_column_widths(tbl, ['4200', '4870'])

                rows = tbl.findall(w_tag('tr'))
                for tr in rows:
                    openxml_core.set_row_cant_split(tr)
                    cells = tr.findall(w_tag('tc'))
                    for col_idx, tc in enumerate(cells):
                        tc_w = 4200 if col_idx == 0 else 4870
                        openxml_core.set_cell_width(tc, tc_w)
                        openxml_core.remove_cell_shading(tc)
                        openxml_core.set_cell_margins(tc, top=30, bottom=30, left=40, right=40)

                        for p in tc.findall(w_tag('p')):
                            openxml_core.remove_paragraph_indent(p)
                            p_text = "".join(p.itertext()).strip()

                            # Spacing & alignment
                            openxml_core.set_paragraph_spacing(p, before=20, after=20, line=240, line_rule="auto")

                            # Text specific styling
                            if "CỘNG HÒA XÃ HỘI CHỦ NGHĨA VIỆT NAM" in p_text:
                                openxml_core.set_paragraph_alignment(p, "center")
                                for r in p.findall(w_tag('r')):
                                    openxml_core.set_run_font_and_size(
                                        r, font_name="Times New Roman", sz=24, bold=True, color="000000"
                                    )
                            elif "Độc lập - Tự do - Hạnh phúc" in p_text:
                                openxml_core.set_paragraph_alignment(p, "center")
                                for r in p.findall(w_tag('r')):
                                    openxml_core.set_run_font_and_size(
                                        r, font_name="Times New Roman", sz=26, bold=True, color="000000"
                                    )
                            elif is_signature_tbl and col_idx == 1:
                                openxml_core.set_paragraph_alignment(p, "center")
                            elif is_header_tbl and col_idx == 0:
                                openxml_core.set_paragraph_alignment(p, "center")
                continue

            # C. REGULAR CONTENT / DATA TABLES
            openxml_core.set_table_width(tbl, width_dxa=9070, jc="center")
            openxml_core.set_table_margins(tbl, top=60, bottom=60, left=80, right=80)
            openxml_core.set_booktabs_borders(
                tbl, top_sz="12", bottom_sz="12", inside_h_sz="4", inside_h_color="CCCCCC"
            )

            is_first_row = True
            for tr in tbl.findall(w_tag('tr')):
                openxml_core.set_row_cant_split(tr)
                if is_first_row:
                    openxml_core.set_row_header(tr)

                for tc in tr.findall(w_tag('tc')):
                    if is_first_row:
                        openxml_core.set_cell_shading(tc, "F3F4F6")

                    for p in tc.findall(w_tag('p')):
                        openxml_core.remove_paragraph_indent(p)
                        openxml_core.set_paragraph_spacing(p, before=30, after=30, line=240, line_rule="auto")
                        for r in p.findall(w_tag('r')):
                            openxml_core.set_run_font_and_size(
                                r,
                                font_name="Times New Roman",
                                sz=22 if is_first_row else 22,
                                bold=True if is_first_row else None,
                            )
                is_first_row = False

    # 3. Polish paragraphs and headings
    for p in root.iter(w_tag('p')):
        p_text = "".join(p.itertext()).strip()

        # Check if inside table cell
        parent = p.find("..")  # In standard ElementTree parent is not directly accessible this way, but we check if styled
        # Apply standard line spacing (1.2 lines = 280 twips)
        openxml_core.set_paragraph_spacing(p, line=280, line_rule="auto")

        # Document Type & Subject Title (e.g. QUYẾT ĐỊNH, KẾ HOẠCH...)
        if p_text in [
            "QUYẾT ĐỊNH", "KẾ HOẠCH", "CÔNG VĂN", "TỜ TRÌNH", "THÔNG BÁO",
            "BÁO CÁO", "NGHỊ QUYẾT", "BIÊN BẢN", "CHỈ THỊ", "QUY CHẾ"
        ]:
            openxml_core.set_paragraph_alignment(p, "center")
            openxml_core.set_paragraph_spacing(p, before=140, after=40)
            openxml_core.remove_paragraph_indent(p)
            for r in p.findall(w_tag('r')):
                openxml_core.set_run_font_and_size(
                    r, font_name="Times New Roman", sz=28, bold=True, color="000000"
                )

        # Standard Times New Roman font for runs
        for r in p.findall(w_tag('r')):
            openxml_core.set_run_font_and_size(r, font_name="Times New Roman")

    return openxml_core.serialize_xml(root, "word/document.xml")


def polish_administrative_docx_file(docx_path: str):
    """Polish the administrative docx file in place using openxml_core.docx_context."""
    with openxml_core.docx_context(docx_path) as ctx:
        doc_xml_path = "word/document.xml"
        if ctx.exists(doc_xml_path):
            root = ctx.read_xml(doc_xml_path)
            new_xml = polish_administrative_xml(root)
            ctx.write_xml(doc_xml_path, new_xml)

    print(f"Polished {docx_path} to Decree 30/2020/ND-CP administrative standard!")


if __name__ == "__main__":
    target = sys.argv[1] if len(sys.argv) > 1 else "administrative.docx"
    polish_administrative_docx_file(target)
