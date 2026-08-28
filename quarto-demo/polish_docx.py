import os
import sys
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Optional, Union

# Add repo root and tools to sys.path
REPO_ROOT = Path(__file__).resolve().parent.parent
TOOLS_DIR = REPO_ROOT / "tools"
for p in [str(REPO_ROOT), str(TOOLS_DIR)]:
    if p not in sys.path:
        sys.path.insert(0, p)

try:
    from tools import openxml_core
except ImportError:
    import openxml_core

w_tag = openxml_core.w_tag


def polish_document_xml(xml_content: Union[str, bytes, ET.Element]) -> bytes:
    """Polish document.xml elements (academic booktabs tables, typography)."""
    if isinstance(xml_content, ET.Element):
        root = xml_content
    elif isinstance(xml_content, str):
        root = ET.fromstring(xml_content)
    else:
        root = ET.fromstring(xml_content.decode("utf-8"))

    for tbl in root.iter(w_tag('tbl')):
        tblGrid = tbl.find(w_tag('tblGrid'))
        if tblGrid is None:
            continue
        cols = list(tblGrid.findall(w_tag('gridCol')))
        num_cols = len(cols)

        # Chỉ xử lý bảng dữ liệu (>= 2 cột)
        if num_cols < 2:
            continue

        # Căn giữa bảng và đặt độ rộng chuẩn A4: 9070 twips (16.0 cm)
        openxml_core.set_table_width(tbl, width_dxa=9070, jc="center")

        # Cell margins chuẩn: 40 twips left/right, 80 twips top/bottom
        openxml_core.set_table_margins(tbl, top=80, bottom=80, left=40, right=40)

        # Viền bảng chuẩn học thuật (Booktabs)
        openxml_core.set_booktabs_borders(tbl, top_sz="12", bottom_sz="12", inside_h_sz="4", inside_h_color="E5E7EB")

        # Phân bổ chiều rộng cột chuẩn xác
        if num_cols == 5:
            col_widths = ['3000', '1500', '1500', '1400', '1670']
        elif num_cols == 4:
            col_widths = ['2900', '2150', '1850', '2170']
        else:
            col_widths = [str(int(9070 / num_cols))] * num_cols

        openxml_core.set_column_widths(tbl, col_widths)

        # Định dạng từng hàng và ô
        is_first_row = True
        for tr in tbl.findall(w_tag('tr')):
            openxml_core.set_row_cant_split(tr)
            if is_first_row:
                openxml_core.set_row_header(tr)

            cells = tr.findall(w_tag('tc'))
            for col_idx, tc in enumerate(cells):
                openxml_core.set_cell_width(tc, col_widths[col_idx])

                if is_first_row:
                    openxml_core.set_cell_shading(tc, "F9FAFB")

                for p in tc.findall(w_tag('p')):
                    align = 'left' if (col_idx == 0 and not is_first_row) else 'center'
                    openxml_core.set_paragraph_alignment(p, align)
                    openxml_core.set_paragraph_spacing(p, before=40, after=40, line=240, line_rule="auto")
                    openxml_core.remove_paragraph_indent(p)

                    # Font chữ: Times New Roman, 10pt (20 half-pts)
                    for r in p.findall(w_tag('r')):
                        openxml_core.set_run_font_and_size(
                            r,
                            font_name="Times New Roman",
                            sz=20,
                            sz_cs=20,
                            color="000000",
                            bold=True if is_first_row else None,
                        )
            is_first_row = False

    return ET.tostring(root, encoding='utf-8', xml_declaration=True)


def polish_docx_file(docx_path: str):
    """Polish the docx file in place using openxml_core.docx_context."""
    with openxml_core.docx_context(docx_path) as ctx:
        doc_xml_path = "word/document.xml"
        if ctx.exists(doc_xml_path):
            root = ctx.read_xml(doc_xml_path)
            new_xml = polish_document_xml(root)
            ctx.write_xml(doc_xml_path, new_xml)

    print(f"Polished {docx_path} to publication quality!")


if __name__ == "__main__":
    target = sys.argv[1] if len(sys.argv) > 1 else "document.docx"
    polish_docx_file(target)
