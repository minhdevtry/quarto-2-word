import os
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Optional, Union
from xml.sax.saxutils import escape as xml_escape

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
r_tag = openxml_core.r_tag


def build_pristine_header_xml():
    return '''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<w:hdr xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main" 
       xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships" 
       xmlns:wp="http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing" 
       xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" 
       xmlns:pic="http://schemas.openxmlformats.org/drawingml/2006/picture">
  <w:tbl>
    <w:tblPr>
      <w:tblStyle w:val="Table"/>
      <w:tblW w:w="9600" w:type="dxa"/>
      <w:jc w:val="center"/>
      <w:tblBorders>
        <w:top w:val="none"/>
        <w:left w:val="none"/>
        <w:bottom w:val="single" w:sz="6" w:space="0" w:color="0000CC"/>
        <w:right w:val="none"/>
        <w:insideH w:val="none"/>
        <w:insideV w:val="none"/>
      </w:tblBorders>
    </w:tblPr>
    <w:tblGrid>
      <w:gridCol w:w="6800"/>
      <w:gridCol w:w="2800"/>
    </w:tblGrid>
    <w:tr>
      <w:trPr>
        <w:cantSplit/>
      </w:trPr>
      <w:tc>
        <w:tcPr>
          <w:tcW w:w="6800" w:type="dxa"/>
          <w:vAlign w:val="center"/>
          <w:tcMar>
            <w:top w:w="0" w:type="dxa"/>
            <w:bottom w:w="40" w:type="dxa"/>
            <w:left w:w="0" w:type="dxa"/>
            <w:right w:w="0" w:type="dxa"/>
          </w:tcMar>
        </w:tcPr>
        <w:p>
          <w:pPr>
            <w:spacing w:before="0" w:after="0"/>
            <w:jc w:val="left"/>
          </w:pPr>
          <w:r>
            <w:drawing>
              <wp:inline distT="0" distB="0" distL="0" distR="0">
                <wp:extent cx="450000" cy="225000"/>
                <wp:docPr id="1" name="BookIcon"/>
                <wp:cNvGraphicFramePr><a:graphicFrameLocks noChangeAspect="1"/></wp:cNvGraphicFramePr>
                <a:graphic>
                  <a:graphicData uri="http://schemas.openxmlformats.org/drawingml/2006/picture">
                    <pic:pic>
                      <pic:nvPicPr>
                        <pic:cNvPr id="1" name="BookIcon"/>
                        <pic:cNvPicPr><a:picLocks noChangeAspect="1"/></pic:cNvPicPr>
                      </pic:nvPicPr>
                      <pic:blipFill>
                        <a:blip r:embed="rId1"/>
                        <a:stretch><a:fillRect/></a:stretch>
                      </pic:blipFill>
                      <pic:spPr>
                        <a:xfrm><a:off x="0" y="0"/><a:ext cx="450000" cy="225000"/></a:xfrm>
                        <a:prstGeom prst="rect"><a:avLst/></a:prstGeom>
                      </pic:spPr>
                    </pic:pic>
                  </a:graphicData>
                </a:graphic>
              </wp:inline>
            </w:drawing>
          </w:r>
          <w:r>
            <w:rPr>
              <w:rFonts w:ascii="Palatino Linotype" w:hAnsi="Palatino Linotype"/>
              <w:b/>
              <w:color w:val="0000CC"/>
              <w:sz w:val="21"/>
            </w:rPr>
            <w:t xml:space="preserve">  PHIẾU BÀI TẬP TOÁN 7 CÔ LINH ORI</w:t>
          </w:r>
        </w:p>
      </w:tc>
      <w:tc>
        <w:tcPr>
          <w:tcW w:w="2800" w:type="dxa"/>
          <w:vAlign w:val="center"/>
          <w:tcMar>
            <w:top w:w="0" w:type="dxa"/>
            <w:bottom w:w="40" w:type="dxa"/>
            <w:left w:w="0" w:type="dxa"/>
            <w:right w:w="0" w:type="dxa"/>
          </w:tcMar>
        </w:tcPr>
        <w:p>
          <w:pPr>
            <w:spacing w:before="0" w:after="0"/>
            <w:jc w:val="right"/>
          </w:pPr>
          <w:r>
            <w:rPr>
              <w:rFonts w:ascii="Palatino Linotype" w:hAnsi="Palatino Linotype"/>
              <w:b/>
              <w:color w:val="0000CC"/>
              <w:sz w:val="20"/>
            </w:rPr>
            <w:t xml:space="preserve">Trang </w:t>
          </w:r>
          <w:fldSimple w:instr="PAGE">
            <w:r>
              <w:rPr>
                <w:rFonts w:ascii="Palatino Linotype" w:hAnsi="Palatino Linotype"/>
                <w:b/>
                <w:color w:val="0000CC"/>
                <w:sz w:val="20"/>
              </w:rPr>
              <w:t>1</w:t>
            </w:r>
          </w:fldSimple>
          <w:r>
            <w:t xml:space="preserve"> </w:t>
          </w:r>
          <w:r>
            <w:drawing>
              <wp:inline distT="0" distB="0" distL="0" distR="0">
                <wp:extent cx="1000000" cy="200000"/>
                <wp:docPr id="2" name="RibbonIcon"/>
                <wp:cNvGraphicFramePr><a:graphicFrameLocks noChangeAspect="1"/></wp:cNvGraphicFramePr>
                <a:graphic>
                  <a:graphicData uri="http://schemas.openxmlformats.org/drawingml/2006/picture">
                    <pic:pic>
                      <pic:nvPicPr>
                        <pic:cNvPr id="2" name="RibbonIcon"/>
                        <pic:cNvPicPr><a:picLocks noChangeAspect="1"/></pic:cNvPicPr>
                      </pic:nvPicPr>
                      <pic:blipFill>
                        <a:blip r:embed="rId2"/>
                        <a:stretch><a:fillRect/></a:stretch>
                      </pic:blipFill>
                      <pic:spPr>
                        <a:xfrm><a:off x="0" y="0"/><a:ext cx="1000000" cy="200000"/></a:xfrm>
                        <a:prstGeom prst="rect"><a:avLst/></a:prstGeom>
                      </pic:spPr>
                    </pic:pic>
                  </a:graphicData>
                </a:graphic>
              </wp:inline>
            </w:drawing>
          </w:r>
        </w:p>
      </w:tc>
    </w:tr>
  </w:tbl>
</w:hdr>'''


def build_pristine_footer_xml(sheet_title="Toán 7 - Phiếu bài tập"):
    return f'''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<w:ftr xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main" 
       xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships" 
       xmlns:wp="http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing" 
       xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" 
       xmlns:pic="http://schemas.openxmlformats.org/drawingml/2006/picture">
  <w:tbl>
    <w:tblPr>
      <w:tblStyle w:val="Table"/>
      <w:tblW w:w="9600" w:type="dxa"/>
      <w:jc w:val="center"/>
      <w:tblBorders>
        <w:top w:val="single" w:sz="6" w:space="0" w:color="0000CC"/>
        <w:left w:val="none"/>
        <w:bottom w:val="none"/>
        <w:right w:val="none"/>
        <w:insideH w:val="none"/>
        <w:insideV w:val="none"/>
      </w:tblBorders>
    </w:tblPr>
    <w:tblGrid>
      <w:gridCol w:w="6000"/>
      <w:gridCol w:w="3600"/>
    </w:tblGrid>
    <w:tr>
      <w:trPr>
        <w:cantSplit/>
      </w:trPr>
      <w:tc>
        <w:tcPr>
          <w:tcW w:w="6000" w:type="dxa"/>
          <w:vAlign w:val="center"/>
          <w:tcMar>
            <w:top w:w="60" w:type="dxa"/>
            <w:bottom w:w="0" w:type="dxa"/>
            <w:left w:w="0" w:type="dxa"/>
            <w:right w:w="0" w:type="dxa"/>
          </w:tcMar>
        </w:tcPr>
        <w:p>
          <w:pPr>
            <w:spacing w:before="0" w:after="0"/>
            <w:jc w:val="left"/>
          </w:pPr>
          <w:r>
            <w:rPr>
              <w:rFonts w:ascii="Palatino Linotype" w:hAnsi="Palatino Linotype"/>
              <w:color w:val="666666"/>
              <w:sz w:val="18"/>
            </w:rPr>
            <w:t xml:space="preserve">{xml_escape(sheet_title)}</w:t>
          </w:r>
        </w:p>
      </w:tc>
      <w:tc>
        <w:tcPr>
          <w:tcW w:w="3600" w:type="dxa"/>
          <w:vAlign w:val="center"/>
          <w:tcMar>
            <w:top w:w="60" w:type="dxa"/>
            <w:bottom w:w="0" w:type="dxa"/>
            <w:left w:w="0" w:type="dxa"/>
            <w:right w:w="0" w:type="dxa"/>
          </w:tcMar>
        </w:tcPr>
        <w:p>
          <w:pPr>
            <w:spacing w:before="0" w:after="0"/>
            <w:jc w:val="right"/>
          </w:pPr>
          <w:r>
            <w:drawing>
              <wp:inline distT="0" distB="0" distL="0" distR="0">
                <wp:extent cx="1000000" cy="150000"/>
                <wp:docPr id="3" name="FooterPattern"/>
                <wp:cNvGraphicFramePr><a:graphicFrameLocks noChangeAspect="1"/></wp:cNvGraphicFramePr>
                <a:graphic>
                  <a:graphicData uri="http://schemas.openxmlformats.org/drawingml/2006/picture">
                    <pic:pic>
                      <pic:nvPicPr>
                        <pic:cNvPr id="3" name="FooterPattern"/>
                        <pic:cNvPicPr><a:picLocks noChangeAspect="1"/></pic:cNvPicPr>
                      </pic:nvPicPr>
                      <pic:blipFill>
                        <a:blip r:embed="rId1"/>
                        <a:stretch><a:fillRect/></a:stretch>
                      </pic:blipFill>
                      <pic:spPr>
                        <a:xfrm><a:off x="0" y="0"/><a:ext cx="1000000" cy="150000"/></a:xfrm>
                        <a:prstGeom prst="rect"><a:avLst/></a:prstGeom>
                      </pic:spPr>
                    </pic:pic>
                  </a:graphicData>
                </a:graphic>
              </wp:inline>
            </w:drawing>
          </w:r>
        </w:p>
      </w:tc>
    </w:tr>
  </w:tbl>
</w:ftr>'''


def make_answer_table_xml(answers):
    """Build a styled 10-column answer grid table."""
    tbl = ET.Element(w_tag('tbl'))
    openxml_core.set_table_width(tbl, width_dxa=9600, jc="center")
    openxml_core.set_table_borders(
        tbl,
        top={'val': 'single', 'sz': '8', 'space': '0', 'color': '0D87D3'},
        bottom={'val': 'single', 'sz': '8', 'space': '0', 'color': '0D87D3'},
        left={'val': 'single', 'sz': '8', 'space': '0', 'color': '0D87D3'},
        right={'val': 'single', 'sz': '8', 'space': '0', 'color': '0D87D3'},
        insideH={'val': 'single', 'sz': '8', 'space': '0', 'color': '0D87D3'},
        insideV={'val': 'single', 'sz': '8', 'space': '0', 'color': '0D87D3'},
    )

    num_cols = min(10, len(answers)) if len(answers) > 0 else 10
    col_w = int(9600 / num_cols)

    openxml_core.set_column_widths(tbl, [str(col_w)] * num_cols)

    # Split answers into chunks of num_cols
    chunks = [answers[i:i + num_cols] for i in range(0, len(answers), num_cols)]
    for chunk in chunks:
        # Row: Question Numbers
        tr0 = ET.SubElement(tbl, w_tag('tr'))
        openxml_core.set_row_cant_split(tr0)
        for q_num, _ in chunk:
            tc = ET.SubElement(tr0, w_tag('tc'))
            openxml_core.set_cell_width(tc, col_w)
            openxml_core.set_cell_shading(tc, fill_hex="0D87D3")
            openxml_core.set_cell_margins(tc, top=100, bottom=100, left=50, right=50)

            p = ET.SubElement(tc, w_tag('p'))
            openxml_core.set_paragraph_alignment(p, "center")
            openxml_core.set_paragraph_spacing(p, before=20, after=20)

            r = ET.SubElement(p, w_tag('r'))
            openxml_core.set_run_font_and_size(
                r, font_name="Palatino Linotype", sz=24, color="FFFFFF", bold=True
            )
            t = ET.SubElement(r, w_tag('t'))
            t.text = str(q_num)

        # Row: Key Answers
        tr1 = ET.SubElement(tbl, w_tag('tr'))
        openxml_core.set_row_cant_split(tr1)
        for _, ans_key in chunk:
            tc = ET.SubElement(tr1, w_tag('tc'))
            openxml_core.set_cell_width(tc, col_w)
            openxml_core.set_cell_shading(tc, fill_hex="E0F2FE")
            openxml_core.set_cell_margins(tc, top=100, bottom=100, left=50, right=50)

            p = ET.SubElement(tc, w_tag('p'))
            openxml_core.set_paragraph_alignment(p, "center")
            openxml_core.set_paragraph_spacing(p, before=20, after=20)

            r = ET.SubElement(p, w_tag('r'))
            openxml_core.set_run_font_and_size(
                r, font_name="Palatino Linotype", sz=24, color="0000CC", bold=True
            )
            t = ET.SubElement(r, w_tag('t'))
            t.text = str(ans_key)

    return tbl


def polish_homework_xml(
    xml_content: Union[str, bytes, ET.Element],
    header_rid: Optional[str] = None,
    footer_rid: Optional[str] = None,
) -> bytes:
    """Polish document.xml elements for pedagogical homework sheet."""
    if isinstance(xml_content, ET.Element):
        root = xml_content
    elif isinstance(xml_content, str):
        root = ET.fromstring(xml_content)
    else:
        root = ET.fromstring(xml_content.decode("utf-8"))

    # 1. Update sectPr to reference dynamic header_rid and footer_rid
    for sectPr in root.iter(w_tag('sectPr')):
        if header_rid or footer_rid:
            openxml_core.attach_header_footer_to_section(
                sectPr, header_rid=header_rid, footer_rid=footer_rid
            )
        openxml_core.set_section_margins(
            sectPr, top=1134, bottom=1134, left=1134, right=1134, header=403, footer=403
        )

    # 2. Polish all paragraphs (Apply clean line spacing & colors)
    for p in root.iter(w_tag('p')):
        openxml_core.set_paragraph_spacing(p, line=260, line_rule="auto")

        p_text = "".join(p.itertext()).strip()

        # Red section headings
        is_red_heading = bool(re.match(r'^(?:\d+\.\s+|[IVXLCDM]+\.\s+)', p_text)) or any(
            p_text.startswith(pref) for pref in [
                "I. Bài tập", "II. Bài tập", "III. Bài tập",
                "I. TRẮC NGHIỆM", "II. TỰ LUẬN", "III. BTVN",
                "I. Trắc nghiệm", "II. Tự luận", "III. Bài tập về nhà"
            ]
        )
        if is_red_heading:
            openxml_core.set_paragraph_spacing(p, before=120, after=50)
            for r in p.findall(w_tag('r')):
                openxml_core.set_run_font_and_size(r, color="FF0000", bold=True, sz=25)

        # Green subsections
        green_prefixes = ["* Phần cơ bản", "* Phần nâng cao"]
        if any(p_text.startswith(pref) for pref in green_prefixes):
            openxml_core.set_paragraph_spacing(p, before=80, after=40)
            for r in p.findall(w_tag('r')):
                openxml_core.set_run_font_and_size(r, color="008000", bold=True, sz=24)

    # 3. Identify all tables and format accordingly
    body = root.find(w_tag('body'))
    if body is not None:
        for elem in list(body):
            if elem.tag != w_tag('tbl'):
                continue

            tbl = elem
            full_text = "".join(tbl.itertext()).strip()

            openxml_core.set_table_width(tbl, width_dxa=9600, jc="center")

            # A. BẢNG ĐÁP ÁN TRẮC NGHIỆM
            is_ans_table = ("1" in full_text and any(k in full_text for k in ["A", "B", "C", "D"]) and not ("Câu " in full_text or "Bài " in full_text))
            if is_ans_table:
                keys = re.findall(r'[A-D]', full_text)
                if len(keys) >= 4:
                    ans_pairs = [(str(i+1), k) for i, k in enumerate(keys)]
                    new_table = make_answer_table_xml(ans_pairs)
                    for i, child in enumerate(list(body)):
                        if child is tbl:
                            body[i] = new_table
                            break
                    continue

            # B. KHUNG CÂU HỎI TRẮC NGHIỆM & TỰ LUẬN (Question Card Boxes)
            is_question_box = ("Câu " in full_text or "Bài " in full_text)
            if is_question_box:
                border_color = "0D87D3"
                header_bg = "0D87D3"
                header_text_color = "FFFF00"

                openxml_core.set_table_borders(
                    tbl,
                    top={'val': 'single', 'sz': '8', 'space': '0', 'color': border_color},
                    bottom={'val': 'single', 'sz': '8', 'space': '0', 'color': border_color},
                    left={'val': 'single', 'sz': '8', 'space': '0', 'color': border_color},
                    right={'val': 'single', 'sz': '8', 'space': '0', 'color': border_color},
                    insideH={'val': 'single', 'sz': '4', 'space': '0', 'color': border_color},
                    insideV={'val': 'single', 'sz': '4', 'space': '0', 'color': border_color},
                )

                rows = tbl.findall(w_tag('tr'))
                for row_idx, tr in enumerate(rows):
                    openxml_core.set_row_cant_split(tr)
                    is_header_row = (row_idx == 0)

                    for tc in tr.findall(w_tag('tc')):
                        openxml_core.set_cell_margins(tc, top=80, bottom=80, left=140, right=140)
                        openxml_core.set_cell_shading(tc, fill_hex=header_bg if is_header_row else 'FFFFFF')

                        if is_header_row:
                            for p in tc.findall(w_tag('p')):
                                all_pPr = p.findall(w_tag('pPr'))
                                if len(all_pPr) > 1:
                                    for extra in all_pPr[1:]:
                                        p.remove(extra)

                                to_remove = []
                                for r in p.findall(w_tag('r')):
                                    if r.find(f'.//{w_tag("drawing")}') is not None and r.find(w_tag('t')) is None:
                                        to_remove.append(r)
                                for r in to_remove:
                                    p.remove(r)

                                pPr = openxml_core.get_or_create_subelement(p, w_tag('pPr'), insert_at=0)
                                if pPr.find(w_tag('keepNext')) is None:
                                    ET.SubElement(pPr, w_tag('keepNext'))

                                openxml_core.set_paragraph_spacing(p, before=30, after=30)

                                for r in p.findall(w_tag('r')):
                                    openxml_core.set_run_font_and_size(
                                        r,
                                        font_name="Palatino Linotype",
                                        sz=25,
                                        color=header_text_color,
                                        bold=True,
                                    )
                        else:
                            for p in tc.findall(w_tag('p')):
                                all_pPr = p.findall(w_tag('pPr'))
                                if len(all_pPr) > 1:
                                    for extra in all_pPr[1:]:
                                        p.remove(extra)
                                openxml_core.remove_paragraph_indent(p)
                continue

            # C. KHUNG LÝ THUYẾT (Theory Cyan Boxes)
            rows = tbl.findall(w_tag('tr'))
            if len(rows) > 0:
                first_row_text = "".join(rows[0].itertext()).strip()
                if len(rows) > 1 and (first_row_text.lower() in ["note", "chú ý", "ghi nhớ", "lưu ý"] or "note" in first_row_text.lower()):
                    tbl.remove(rows[0])

                openxml_core.set_table_borders(
                    tbl,
                    top={'val': 'single', 'sz': '12', 'space': '0', 'color': '00B0F0'},
                    bottom={'val': 'single', 'sz': '12', 'space': '0', 'color': '00B0F0'},
                    left={'val': 'single', 'sz': '12', 'space': '0', 'color': '00B0F0'},
                    right={'val': 'single', 'sz': '12', 'space': '0', 'color': '00B0F0'},
                    insideH={'val': 'none'},
                    insideV={'val': 'none'},
                )

                for tr in tbl.findall(w_tag('tr')):
                    for tc in tr.findall(w_tag('tc')):
                        openxml_core.set_cell_shading(tc, fill_hex="FFFFFF")
                        openxml_core.set_cell_margins(tc, top=100, bottom=100, left=140, right=140)
                continue

            # D. CÁC BẢNG NỘI BỘ: Xóa viền
            openxml_core.clear_table_borders(tbl)
            for tr in tbl.findall(w_tag('tr')):
                for tc in tr.findall(w_tag('tc')):
                    openxml_core.remove_cell_shading(tc)

    return openxml_core.serialize_xml(root, "word/document.xml")


def inject_header_and_footer(temp_dir: Union[str, Path], sample_docx: str, sheet_title="Toán 7 - Phiếu bài tập"):
    """
    Extract required media from sample docx, inject pristine header and footer XML parts,
    and dynamically allocate safe rIds in document.xml.rels and [Content_Types].xml.
    """
    # 1. Extract required media from sample docx
    openxml_core.extract_media_from_docx(
        sample_docx,
        temp_dir,
        pattern_prefixes=["word/media/image12", "word/media/image1"]
    )

    # 2. Prepare relationship files for header and footer parts
    header_rels = '''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
  <Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/image" Target="media/image126.png"/>
  <Relationship Id="rId2" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/image" Target="media/image127.png"/>
</Relationships>'''

    footer_rels = '''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
  <Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/image" Target="media/image129.png"/>
</Relationships>'''

    # 3. Inject parts and allocate safe non-colliding rIds
    rel_ids = openxml_core.inject_header_footer_parts(
        temp_dir,
        header_xml=build_pristine_header_xml(),
        footer_xml=build_pristine_footer_xml(sheet_title),
        header_rels=header_rels,
        footer_rels=footer_rels,
    )
    return rel_ids["header_rid"], rel_ids["footer_rid"]


def polish_homework_docx_file(docx_path, sample_docx=None, sheet_title="Toán 7 - Phiếu bài tập"):
    if not sample_docx or not os.path.exists(sample_docx):
        for candidate in [
            os.path.join(os.path.dirname(os.path.abspath(docx_path)), "homework_template.docx"),
            os.path.join(os.path.dirname(os.path.abspath(__file__)), "homework_template.docx"),
            "/home/minhdn3/Downloads/aaa.docx"
        ]:
            if os.path.exists(candidate):
                sample_docx = candidate
                break

    with openxml_core.docx_context(docx_path) as ctx:
        header_rid, footer_rid = None, None
        if sample_docx and os.path.exists(sample_docx):
            header_rid, footer_rid = inject_header_and_footer(ctx.directory, sample_docx, sheet_title)

        doc_xml_path = "word/document.xml"
        if ctx.exists(doc_xml_path):
            root = ctx.read_xml(doc_xml_path)
            new_xml = polish_homework_xml(root, header_rid=header_rid, footer_rid=footer_rid)
            ctx.write_xml(doc_xml_path, new_xml)

    print(f"Polished {docx_path} cleanly with Header & Footer injection!")


if __name__ == "__main__":
    target = sys.argv[1] if len(sys.argv) > 1 else "homework.docx"
    title = sys.argv[2] if len(sys.argv) > 2 else "Toán 7 - Phiếu bài tập số 2"
    polish_homework_docx_file(target, sheet_title=title)
