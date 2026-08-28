import zipfile
import xml.etree.ElementTree as ET
import shutil
import os
import sys
import re
from xml.sax.saxutils import escape as xml_escape

W_NS = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
R_NS = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
REL_NS = "http://schemas.openxmlformats.org/package/2006/relationships"
CT_NS = "http://schemas.openxmlformats.org/package/2006/content-types"
WP_NS = "http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing"
A_NS = "http://schemas.openxmlformats.org/drawingml/2006/main"
PIC_NS = "http://schemas.openxmlformats.org/drawingml/2006/picture"

ET.register_namespace('w', W_NS)
ET.register_namespace('r', R_NS)
ET.register_namespace('wp', WP_NS)
ET.register_namespace('a', A_NS)
ET.register_namespace('pic', PIC_NS)
ET.register_namespace('', CT_NS)

def w_tag(tag):
    return f"{{{W_NS}}}{tag}"

def r_tag(tag):
    return f"{{{R_NS}}}{tag}"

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
    tbl = ET.Element(w_tag('tbl'))
    tblPr = ET.SubElement(tbl, w_tag('tblPr'))
    tblStyle = ET.SubElement(tblPr, w_tag('tblStyle'))
    tblStyle.set(w_tag('val'), 'Table')
    tblW = ET.SubElement(tblPr, w_tag('tblW'))
    tblW.set(w_tag('w'), '9600')
    tblW.set(w_tag('type'), 'dxa')
    jc = ET.SubElement(tblPr, w_tag('jc'))
    jc.set(w_tag('val'), 'center')
    
    tblBorders = ET.SubElement(tblPr, w_tag('tblBorders'))
    for side in ['top', 'left', 'bottom', 'right', 'insideH', 'insideV']:
        b = ET.SubElement(tblBorders, w_tag(side))
        b.set(w_tag('val'), 'single')
        b.set(w_tag('sz'), '8')
        b.set(w_tag('space'), '0')
        b.set(w_tag('color'), '0D87D3')
        
    num_cols = min(10, len(answers)) if len(answers) > 0 else 10
    col_w = int(9600 / num_cols)

    tblGrid = ET.SubElement(tbl, w_tag('tblGrid'))
    for _ in range(num_cols):
        gc = ET.SubElement(tblGrid, w_tag('gridCol'))
        gc.set(w_tag('w'), str(col_w))
        
    # Split answers into chunks of num_cols
    chunks = [answers[i:i + num_cols] for i in range(0, len(answers), num_cols)]
    for chunk in chunks:
        # Row: Question Numbers
        tr0 = ET.SubElement(tbl, w_tag('tr'))
        trPr0 = ET.SubElement(tr0, w_tag('trPr'))
        ET.SubElement(trPr0, w_tag('cantSplit'))
        for q_num, _ in chunk:
            tc = ET.SubElement(tr0, w_tag('tc'))
            tcPr = ET.SubElement(tc, w_tag('tcPr'))
            tcW = ET.SubElement(tcPr, w_tag('tcW'))
            tcW.set(w_tag('w'), str(col_w))
            tcW.set(w_tag('type'), 'dxa')
            shd = ET.SubElement(tcPr, w_tag('shd'))
            shd.set(w_tag('val'), 'clear')
            shd.set(w_tag('color'), 'auto')
            shd.set(w_tag('fill'), '0D87D3')
            tcMar = ET.SubElement(tcPr, w_tag('tcMar'))
            for s, v in [('top', '100'), ('bottom', '100'), ('left', '50'), ('right', '50')]:
                m = ET.SubElement(tcMar, w_tag(s))
                m.set(w_tag('w'), v)
                m.set(w_tag('type'), 'dxa')
                
            p = ET.SubElement(tc, w_tag('p'))
            pPr = ET.SubElement(p, w_tag('pPr'))
            jc_p = ET.SubElement(pPr, w_tag('jc'))
            jc_p.set(w_tag('val'), 'center')
            sp = ET.SubElement(pPr, w_tag('spacing'))
            sp.set(w_tag('before'), '20')
            sp.set(w_tag('after'), '20')
            
            r = ET.SubElement(p, w_tag('r'))
            rPr = ET.SubElement(r, w_tag('rPr'))
            color = ET.SubElement(rPr, w_tag('color'))
            color.set(w_tag('val'), 'FFFFFF')
            ET.SubElement(rPr, w_tag('b'))
            sz = ET.SubElement(rPr, w_tag('sz'))
            sz.set(w_tag('val'), '24')
            rFonts = ET.SubElement(rPr, w_tag('rFonts'))
            rFonts.set(w_tag('ascii'), 'Palatino Linotype')
            rFonts.set(w_tag('hAnsi'), 'Palatino Linotype')
            t = ET.SubElement(r, w_tag('t'))
            t.text = str(q_num)

        # Row: Key Answers
        tr1 = ET.SubElement(tbl, w_tag('tr'))
        trPr1 = ET.SubElement(tr1, w_tag('trPr'))
        ET.SubElement(trPr1, w_tag('cantSplit'))
        for _, ans_key in chunk:
            tc = ET.SubElement(tr1, w_tag('tc'))
            tcPr = ET.SubElement(tc, w_tag('tcPr'))
            tcW = ET.SubElement(tcPr, w_tag('tcW'))
            tcW.set(w_tag('w'), str(col_w))
            tcW.set(w_tag('type'), 'dxa')
            shd = ET.SubElement(tcPr, w_tag('shd'))
            shd.set(w_tag('val'), 'clear')
            shd.set(w_tag('color'), 'auto')
            shd.set(w_tag('fill'), 'E0F2FE')
            tcMar = ET.SubElement(tcPr, w_tag('tcMar'))
            for s, v in [('top', '100'), ('bottom', '100'), ('left', '50'), ('right', '50')]:
                m = ET.SubElement(tcMar, w_tag(s))
                m.set(w_tag('w'), v)
                m.set(w_tag('type'), 'dxa')
                
            p = ET.SubElement(tc, w_tag('p'))
            pPr = ET.SubElement(p, w_tag('pPr'))
            jc_p = ET.SubElement(pPr, w_tag('jc'))
            jc_p.set(w_tag('val'), 'center')
            sp = ET.SubElement(pPr, w_tag('spacing'))
            sp.set(w_tag('before'), '20')
            sp.set(w_tag('after'), '20')
            
            r = ET.SubElement(p, w_tag('r'))
            rPr = ET.SubElement(r, w_tag('rPr'))
            color = ET.SubElement(rPr, w_tag('color'))
            color.set(w_tag('val'), '0000CC')
            ET.SubElement(rPr, w_tag('b'))
            sz = ET.SubElement(rPr, w_tag('sz'))
            sz.set(w_tag('val'), '24')
            rFonts = ET.SubElement(rPr, w_tag('rFonts'))
            rFonts.set(w_tag('ascii'), 'Palatino Linotype')
            rFonts.set(w_tag('hAnsi'), 'Palatino Linotype')
            t = ET.SubElement(r, w_tag('t'))
            t.text = str(ans_key)

    return tbl

def polish_homework_xml(xml_content, default_answers=None):
    root = ET.fromstring(xml_content)

    # 1. Update sectPr to reference header1 and footer1
    for sectPr in root.iter(w_tag('sectPr')):
        for h in list(sectPr.findall(w_tag('headerReference'))):
            sectPr.remove(h)
        for f in list(sectPr.findall(w_tag('footerReference'))):
            sectPr.remove(f)

        hRef = ET.Element(w_tag('headerReference'))
        hRef.set(w_tag('type'), 'default')
        hRef.set(r_tag('id'), 'rIdHeader1')
        sectPr.insert(0, hRef)

        fRef = ET.Element(w_tag('footerReference'))
        fRef.set(w_tag('type'), 'default')
        fRef.set(r_tag('id'), 'rIdFooter1')
        sectPr.insert(1, fRef)

        pgMar = sectPr.find(w_tag('pgMar'))
        if pgMar is None:
            pgMar = ET.SubElement(sectPr, w_tag('pgMar'))
        pgMar.set(w_tag('top'), '1134')
        pgMar.set(w_tag('bottom'), '1134')
        pgMar.set(w_tag('left'), '1134')
        pgMar.set(w_tag('right'), '1134')
        pgMar.set(w_tag('header'), '403')
        pgMar.set(w_tag('footer'), '403')

    # 2. Polish all paragraphs (Apply clean line spacing & colors)
    for p in root.iter(w_tag('p')):
        pPr = p.find(w_tag('pPr'))
        if pPr is None:
            pPr = ET.Element(w_tag('pPr'))
            p.insert(0, pPr)
        sp = pPr.find(w_tag('spacing'))
        if sp is None:
            sp = ET.SubElement(pPr, w_tag('spacing'))
        if 'line' not in sp.attrib:
            sp.set(w_tag('line'), '260')
            sp.set(w_tag('lineRule'), 'auto')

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
            sp.set(w_tag('before'), '120')
            sp.set(w_tag('after'), '50')
            for r in p.findall(w_tag('r')):
                rPr = r.find(w_tag('rPr'))
                if rPr is None:
                    rPr = ET.Element(w_tag('rPr'))
                    r.insert(0, rPr)
                color = rPr.find(w_tag('color'))
                if color is None:
                    color = ET.SubElement(rPr, w_tag('color'))
                color.set(w_tag('val'), 'FF0000')
                if rPr.find(w_tag('b')) is None:
                    ET.SubElement(rPr, w_tag('b'))
                sz = rPr.find(w_tag('sz'))
                if sz is None:
                    sz = ET.SubElement(rPr, w_tag('sz'))
                sz.set(w_tag('val'), '25')

        # Green subsections
        green_prefixes = ["* Phần cơ bản", "* Phần nâng cao"]
        if any(p_text.startswith(pref) for pref in green_prefixes):
            sp.set(w_tag('before'), '80')
            sp.set(w_tag('after'), '40')
            for r in p.findall(w_tag('r')):
                rPr = r.find(w_tag('rPr'))
                if rPr is None:
                    rPr = ET.Element(w_tag('rPr'))
                    r.insert(0, rPr)
                color = rPr.find(w_tag('color'))
                if color is None:
                    color = ET.SubElement(rPr, w_tag('color'))
                color.set(w_tag('val'), '008000')
                if rPr.find(w_tag('b')) is None:
                    ET.SubElement(rPr, w_tag('b'))
                sz = rPr.find(w_tag('sz'))
                if sz is None:
                    sz = ET.SubElement(rPr, w_tag('sz'))
                sz.set(w_tag('val'), '24')

    # 3. Identify all tables and parent relationships
    body = root.find(w_tag('body'))
    
    for elem in list(body):
        if elem.tag != w_tag('tbl'):
            continue
        
        tbl = elem
        full_text = "".join(tbl.itertext()).strip()
        tblPr = tbl.find(w_tag('tblPr'))
        if tblPr is None:
            tblPr = ET.SubElement(tbl, w_tag('tblPr'))

        jc = tblPr.find(w_tag('jc'))
        if jc is None:
            jc = ET.SubElement(tblPr, w_tag('jc'))
        jc.set(w_tag('val'), 'center')

        tblW = tblPr.find(w_tag('tblW'))
        if tblW is None:
            tblW = ET.SubElement(tblPr, w_tag('tblW'))
        tblW.set(w_tag('w'), '9600')
        tblW.set(w_tag('type'), 'dxa')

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

            tblBorders = tblPr.find(w_tag('tblBorders'))
            if tblBorders is None:
                tblBorders = ET.SubElement(tblPr, w_tag('tblBorders'))
            for side in ['top', 'bottom', 'left', 'right']:
                b = tblBorders.find(w_tag(side))
                if b is None:
                    b = ET.SubElement(tblBorders, w_tag(side))
                b.set(w_tag('val'), 'single')
                b.set(w_tag('sz'), '8')
                b.set(w_tag('space'), '0')
                b.set(w_tag('color'), border_color)
            
            for side in ['insideH', 'insideV']:
                b = tblBorders.find(w_tag(side))
                if b is None:
                    b = ET.SubElement(tblBorders, w_tag(side))
                b.set(w_tag('val'), 'single')
                b.set(w_tag('sz'), '4')
                b.set(w_tag('color'), border_color)

            rows = tbl.findall(w_tag('tr'))
            for row_idx, tr in enumerate(rows):
                trPr = tr.find(w_tag('trPr'))
                if trPr is None:
                    trPr = ET.SubElement(tr, w_tag('trPr'))
                if trPr.find(w_tag('cantSplit')) is None:
                    ET.SubElement(trPr, w_tag('cantSplit'))

                is_header_row = (row_idx == 0)

                for tc in tr.findall(w_tag('tc')):
                    tcPr = tc.find(w_tag('tcPr'))
                    if tcPr is None:
                        tcPr = ET.SubElement(tc, w_tag('tcPr'))

                    tcMar = tcPr.find(w_tag('tcMar'))
                    if tcMar is None:
                        tcMar = ET.SubElement(tcPr, w_tag('tcMar'))
                    for side, val in [('top', '80'), ('bottom', '80'), ('left', '140'), ('right', '140')]:
                        m = tcMar.find(w_tag(side))
                        if m is None:
                            m = ET.SubElement(tcMar, w_tag(side))
                        m.set(w_tag('w'), val)
                        m.set(w_tag('type'), 'dxa')

                    shd = tcPr.find(w_tag('shd'))
                    if shd is None:
                        shd = ET.SubElement(tcPr, w_tag('shd'))
                    shd.set(w_tag('val'), 'clear')
                    shd.set(w_tag('color'), 'auto')
                    shd.set(w_tag('fill'), header_bg if is_header_row else 'FFFFFF')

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

                            pPr = p.find(w_tag('pPr'))
                            if pPr is None:
                                pPr = ET.Element(w_tag('pPr'))
                                p.insert(0, pPr)
                            
                            if pPr.find(w_tag('keepNext')) is None:
                                ET.SubElement(pPr, w_tag('keepNext'))

                            sp = pPr.find(w_tag('spacing'))
                            if sp is None:
                                sp = ET.SubElement(pPr, w_tag('spacing'))
                            sp.set(w_tag('before'), '30')
                            sp.set(w_tag('after'), '30')

                            for r in p.findall(w_tag('r')):
                                rPr = r.find(w_tag('rPr'))
                                if rPr is None:
                                    rPr = ET.Element(w_tag('rPr'))
                                    r.insert(0, rPr)
                                
                                color = rPr.find(w_tag('color'))
                                if color is None:
                                    color = ET.SubElement(rPr, w_tag('color'))
                                color.set(w_tag('val'), header_text_color)
                                
                                if rPr.find(w_tag('b')) is None:
                                    ET.SubElement(rPr, w_tag('b'))
                                
                                sz = rPr.find(w_tag('sz'))
                                if sz is None:
                                    sz = ET.SubElement(rPr, w_tag('sz'))
                                sz.set(w_tag('val'), '25')

                                rFonts = rPr.find(w_tag('rFonts'))
                                if rFonts is None:
                                    rFonts = ET.SubElement(rPr, w_tag('rFonts'))
                                rFonts.set(w_tag('ascii'), 'Palatino Linotype')
                                rFonts.set(w_tag('hAnsi'), 'Palatino Linotype')
                    else:
                        for p in tc.findall(w_tag('p')):
                            all_pPr = p.findall(w_tag('pPr'))
                            if len(all_pPr) > 1:
                                for extra in all_pPr[1:]:
                                    p.remove(extra)
                            pPr = p.find(w_tag('pPr'))
                            if pPr is not None:
                                ind = pPr.find(w_tag('ind'))
                                if ind is not None:
                                    pPr.remove(ind)
            continue

        # C. KHUNG LÝ THUYẾT (Theory Cyan Boxes)
        rows = tbl.findall(w_tag('tr'))
        if len(rows) > 0:
            first_row_text = "".join(rows[0].itertext()).strip()
            if len(rows) > 1 and (first_row_text.lower() in ["note", "chú ý", "ghi nhớ", "lưu ý"] or "note" in first_row_text.lower()):
                tbl.remove(rows[0])

            tblBorders = tblPr.find(w_tag('tblBorders'))
            if tblBorders is None:
                tblBorders = ET.SubElement(tblPr, w_tag('tblBorders'))
            for side in ['top', 'bottom', 'left', 'right']:
                b = tblBorders.find(w_tag(side))
                if b is None:
                    b = ET.SubElement(tblBorders, w_tag(side))
                b.set(w_tag('val'), 'single')
                b.set(w_tag('sz'), '12')  # 1.5pt cyan
                b.set(w_tag('space'), '0')
                b.set(w_tag('color'), '00B0F0')
            
            for side in ['insideH', 'insideV']:
                b = tblBorders.find(w_tag(side))
                if b is None:
                    b = ET.SubElement(tblBorders, w_tag(side))
                b.set(w_tag('val'), 'none')

            for tr in tbl.findall(w_tag('tr')):
                for tc in tr.findall(w_tag('tc')):
                    tcPr = tc.find(w_tag('tcPr'))
                    if tcPr is None:
                        tcPr = ET.SubElement(tc, w_tag('tcPr'))
                    shd = tcPr.find(w_tag('shd'))
                    if shd is None:
                        shd = ET.SubElement(tcPr, w_tag('shd'))
                    shd.set(w_tag('val'), 'clear')
                    shd.set(w_tag('color'), 'auto')
                    shd.set(w_tag('fill'), 'FFFFFF')
                    tcMar = tcPr.find(w_tag('tcMar'))
                    if tcMar is None:
                        tcMar = ET.SubElement(tcPr, w_tag('tcMar'))
                    for side, val in [('top', '100'), ('bottom', '100'), ('left', '140'), ('right', '140')]:
                        m = tcMar.find(w_tag(side))
                        if m is None:
                            m = ET.SubElement(tcMar, w_tag(side))
                        m.set(w_tag('w'), val)
                        m.set(w_tag('type'), 'dxa')
            continue

        # D. CÁC BẢNG NỘI BỘ: Xóa viền
        tblBorders = tblPr.find(w_tag('tblBorders'))
        if tblBorders is None:
            tblBorders = ET.SubElement(tblPr, w_tag('tblBorders'))
        for side in ['top', 'bottom', 'left', 'right', 'insideH', 'insideV']:
            b = tblBorders.find(w_tag(side))
            if b is None:
                b = ET.SubElement(tblBorders, w_tag(side))
            b.set(w_tag('val'), 'none')

        for tr in tbl.findall(w_tag('tr')):
            for tc in tr.findall(w_tag('tc')):
                tcPr = tc.find(w_tag('tcPr'))
                if tcPr is not None:
                    shd = tcPr.find(w_tag('shd'))
                    if shd is not None:
                        tcPr.remove(shd)

    return ET.tostring(root, encoding='utf-8', xml_declaration=True)

def inject_header_and_footer(temp_dir, sample_docx, sheet_title="Toán 7 - Phiếu bài tập"):
    # 1. Extract required media from sample docx
    with zipfile.ZipFile(sample_docx, 'r') as z:
        for name in z.namelist():
            if name.startswith('word/media/image12') or name.startswith('word/media/image1'):
                dest = os.path.join(temp_dir, name)
                os.makedirs(os.path.dirname(dest), exist_ok=True)
                with open(dest, 'wb') as f:
                    f.write(z.read(name))

    # 2. Write pristine header1.xml and footer1.xml
    header_path = os.path.join(temp_dir, 'word', 'header1.xml')
    os.makedirs(os.path.dirname(header_path), exist_ok=True)
    with open(header_path, 'w', encoding='utf-8') as f:
        f.write(build_pristine_header_xml())

    footer_path = os.path.join(temp_dir, 'word', 'footer1.xml')
    with open(footer_path, 'w', encoding='utf-8') as f:
        f.write(build_pristine_footer_xml(sheet_title))

    # 3. Write relationships for header1 and footer1
    header_rels_path = os.path.join(temp_dir, 'word', '_rels', 'header1.xml.rels')
    os.makedirs(os.path.dirname(header_rels_path), exist_ok=True)
    with open(header_rels_path, 'w', encoding='utf-8') as f:
        f.write('''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
  <Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/image" Target="media/image126.png"/>
  <Relationship Id="rId2" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/image" Target="media/image127.png"/>
</Relationships>''')

    footer_rels_path = os.path.join(temp_dir, 'word', '_rels', 'footer1.xml.rels')
    with open(footer_rels_path, 'w', encoding='utf-8') as f:
        f.write('''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
  <Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/image" Target="media/image129.png"/>
</Relationships>''')

    # 4. Update document.xml.rels
    doc_rels_path = os.path.join(temp_dir, 'word', '_rels', 'document.xml.rels')
    if os.path.exists(doc_rels_path):
        with open(doc_rels_path, 'rb') as f:
            content = f.read().decode('utf-8')
        
        if 'rIdHeader1' not in content:
            content = content.replace('</Relationships>', '<Relationship Id="rIdHeader1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/header" Target="header1.xml"/><Relationship Id="rIdFooter1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/footer" Target="footer1.xml"/></Relationships>')
            with open(doc_rels_path, 'wb') as f:
                f.write(content.encode('utf-8'))

    # 5. Update [Content_Types].xml
    ct_path = os.path.join(temp_dir, '[Content_Types].xml')
    if os.path.exists(ct_path):
        with open(ct_path, 'rb') as f:
            content = f.read().decode('utf-8')
        
        if '/word/header1.xml' not in content:
            content = content.replace('</Types>', '<Override PartName="/word/header1.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.header+xml"/><Override PartName="/word/footer1.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.footer+xml"/></Types>')
            with open(ct_path, 'wb') as f:
                f.write(content.encode('utf-8'))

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

    temp_dir = f"/tmp/polish_{os.path.basename(docx_path).replace('.docx', '')}"
    if os.path.exists(temp_dir):
        shutil.rmtree(temp_dir)
    os.makedirs(temp_dir, exist_ok=True)

    with zipfile.ZipFile(docx_path, 'r') as zf:
        zf.extractall(temp_dir)

    inject_header_and_footer(temp_dir, sample_docx, sheet_title)

    doc_xml_path = os.path.join(temp_dir, "word", "document.xml")
    if os.path.exists(doc_xml_path):
        with open(doc_xml_path, 'rb') as f:
            content = f.read()
        new_content = polish_homework_xml(content)
        with open(doc_xml_path, 'wb') as f:
            f.write(new_content)

    with zipfile.ZipFile(docx_path, 'w', zipfile.ZIP_DEFLATED) as zf:
        for root_dir, dirs, files in os.walk(temp_dir):
            for file in files:
                full_path = os.path.join(root_dir, file)
                rel_path = os.path.relpath(full_path, temp_dir)
                zf.write(full_path, rel_path)

    shutil.rmtree(temp_dir)
    print(f"Polished {docx_path} cleanly with Header & Footer injection!")

if __name__ == "__main__":
    target = sys.argv[1] if len(sys.argv) > 1 else "homework.docx"
    title = sys.argv[2] if len(sys.argv) > 2 else "Toán 7 - Phiếu bài tập số 2"
    polish_homework_docx_file(target, sheet_title=title)
