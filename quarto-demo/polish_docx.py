import zipfile
import xml.etree.ElementTree as ET
import shutil
import os

W_NS = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
ET.register_namespace('w', W_NS)

def w_tag(tag):
    return f"{{{W_NS}}}{tag}"

def polish_document_xml(xml_content):
    root = ET.fromstring(xml_content)

    for tbl in root.iter(w_tag('tbl')):
        tblGrid = tbl.find(w_tag('tblGrid'))
        if tblGrid is None:
            continue
        cols = list(tblGrid.findall(w_tag('gridCol')))
        num_cols = len(cols)
        
        # Chỉ xử lý bảng dữ liệu (>= 2 cột)
        if num_cols < 2:
            continue

        tblPr = tbl.find(w_tag('tblPr'))
        if tblPr is None:
            tblPr = ET.SubElement(tbl, w_tag('tblPr'))
        
        # Căn giữa bảng trên trang
        jc = tblPr.find(w_tag('jc'))
        if jc is None:
            jc = ET.SubElement(tblPr, w_tag('jc'))
        jc.set(w_tag('val'), 'center')
        
        # Chiều rộng bảng chuẩn A4: 9070 twips (16.0 cm)
        tblW = tblPr.find(w_tag('tblW'))
        if tblW is None:
            tblW = ET.SubElement(tblPr, w_tag('tblW'))
        tblW.set(w_tag('w'), '9070')
        tblW.set(w_tag('type'), 'dxa')

        # Cell margins chuẩn: 40 twips
        tblCellMar = tblPr.find(w_tag('tblCellMar'))
        if tblCellMar is None:
            tblCellMar = ET.SubElement(tblPr, w_tag('tblCellMar'))
        for side in ['top', 'bottom']:
            m = tblCellMar.find(w_tag(side))
            if m is None:
                m = ET.SubElement(tblCellMar, w_tag(side))
            m.set(w_tag('w'), '80')
            m.set(w_tag('type'), 'dxa')
        for side in ['left', 'right']:
            m = tblCellMar.find(w_tag(side))
            if m is None:
                m = ET.SubElement(tblCellMar, w_tag(side))
            m.set(w_tag('w'), '40')
            m.set(w_tag('type'), 'dxa')

        # Viền bảng chuẩn học thuật (Booktabs)
        tblBorders = tblPr.find(w_tag('tblBorders'))
        if tblBorders is None:
            tblBorders = ET.SubElement(tblPr, w_tag('tblBorders'))
        
        topB = tblBorders.find(w_tag('top'))
        if topB is None:
            topB = ET.SubElement(tblBorders, w_tag('top'))
        topB.set(w_tag('val'), 'single')
        topB.set(w_tag('sz'), '12') # 1.5 pt
        topB.set(w_tag('space'), '0')
        topB.set(w_tag('color'), '000000')

        bottomB = tblBorders.find(w_tag('bottom'))
        if bottomB is None:
            bottomB = ET.SubElement(tblBorders, w_tag('bottom'))
        bottomB.set(w_tag('val'), 'single')
        bottomB.set(w_tag('sz'), '12') # 1.5 pt
        bottomB.set(w_tag('space'), '0')
        bottomB.set(w_tag('color'), '000000')

        insideHB = tblBorders.find(w_tag('insideH'))
        if insideHB is None:
            insideHB = ET.SubElement(tblBorders, w_tag('insideH'))
        insideHB.set(w_tag('val'), 'single')
        insideHB.set(w_tag('sz'), '4') # 0.5 pt
        insideHB.set(w_tag('space'), '0')
        insideHB.set(w_tag('color'), 'E5E7EB')

        for side in ['left', 'right', 'insideV']:
            b = tblBorders.find(w_tag(side))
            if b is None:
                b = ET.SubElement(tblBorders, w_tag(side))
            b.set(w_tag('val'), 'none')

        # Phân bổ chiều rộng cột chuẩn xác
        if num_cols == 5:
            # Mô hình (3000), Tham số (1500), Chính xác (1500), F1-Score (1400), Tốc độ (1670)
            col_widths = ['3000', '1500', '1500', '1400', '1670']
        elif num_cols == 4:
            # Mô hình (2900), Thời gian (2150), VRAM (1850), Thông lượng (2170)
            col_widths = ['2900', '2150', '1850', '2170']
        else:
            col_widths = [str(int(9070 / num_cols))] * num_cols

        for i, col in enumerate(cols):
            col.set(w_tag('w'), col_widths[i])

        # Định dạng từng hàng và ô
        is_first_row = True
        for tr in tbl.findall(w_tag('tr')):
            trPr = tr.find(w_tag('trPr'))
            if trPr is None:
                trPr = ET.SubElement(tr, w_tag('trPr'))
            if trPr.find(w_tag('cantSplit')) is None:
                ET.SubElement(trPr, w_tag('cantSplit'))
            if is_first_row and trPr.find(w_tag('tblHeader')) is None:
                ET.SubElement(trPr, w_tag('tblHeader'))

            cells = tr.findall(w_tag('tc'))
            for col_idx, tc in enumerate(cells):
                tcPr = tc.find(w_tag('tcPr'))
                if tcPr is None:
                    tcPr = ET.SubElement(tc, w_tag('tcPr'))
                
                tcW = tcPr.find(w_tag('tcW'))
                if tcW is None:
                    tcW = ET.SubElement(tcPr, w_tag('tcW'))
                tcW.set(w_tag('type'), 'dxa')
                tcW.set(w_tag('w'), col_widths[col_idx])

                if is_first_row:
                    shd = tcPr.find(w_tag('shd'))
                    if shd is None:
                        shd = ET.SubElement(tcPr, w_tag('shd'))
                    shd.set(w_tag('val'), 'clear')
                    shd.set(w_tag('color'), 'auto')
                    shd.set(w_tag('fill'), 'F9FAFB')

                for p in tc.findall(w_tag('p')):
                    pPr = p.find(w_tag('pPr'))
                    if pPr is None:
                        pPr = ET.SubElement(p, w_tag('pPr'))
                    
                    jc = pPr.find(w_tag('jc'))
                    if jc is None:
                        jc = ET.SubElement(pPr, w_tag('jc'))
                    jc.set(w_tag('val'), 'left' if (col_idx == 0 and not is_first_row) else 'center')
                    
                    sp = pPr.find(w_tag('spacing'))
                    if sp is None:
                        sp = ET.SubElement(pPr, w_tag('spacing'))
                    sp.set(w_tag('line'), '240')
                    sp.set(w_tag('lineRule'), 'auto')
                    sp.set(w_tag('before'), '40')
                    sp.set(w_tag('after'), '40')
                    
                    ind = pPr.find(w_tag('ind'))
                    if ind is not None:
                        pPr.remove(ind)

                    # Font chữ: Times New Roman, 10pt (20 half-pts)
                    for r in p.findall(w_tag('r')):
                        rPr = r.find(w_tag('rPr'))
                        if rPr is None:
                            rPr = ET.SubElement(r, w_tag('rPr'))
                        
                        rFonts = rPr.find(w_tag('rFonts'))
                        if rFonts is None:
                            rFonts = ET.SubElement(rPr, w_tag('rFonts'))
                        rFonts.set(w_tag('ascii'), 'Times New Roman')
                        rFonts.set(w_tag('hAnsi'), 'Times New Roman')
                        rFonts.set(w_tag('cs'), 'Times New Roman')

                        sz = rPr.find(w_tag('sz'))
                        if sz is None:
                            sz = ET.SubElement(rPr, w_tag('sz'))
                        sz.set(w_tag('val'), '20')
                        szCs = rPr.find(w_tag('szCs'))
                        if szCs is None:
                            szCs = ET.SubElement(rPr, w_tag('szCs'))
                        szCs.set(w_tag('val'), '20')
                        
                        color = rPr.find(w_tag('color'))
                        if color is None:
                            color = ET.SubElement(rPr, w_tag('color'))
                        color.set(w_tag('val'), '000000')

                        if is_first_row:
                            b = rPr.find(w_tag('b'))
                            if b is None:
                                ET.SubElement(rPr, w_tag('b'))
            is_first_row = False

    return ET.tostring(root, encoding='utf-8', xml_declaration=True)

def polish_docx_file(docx_path):
    temp_dir = "/tmp/polish_docx_tmp6"
    if os.path.exists(temp_dir):
        shutil.rmtree(temp_dir)
    os.makedirs(temp_dir, exist_ok=True)

    with zipfile.ZipFile(docx_path, 'r') as zf:
        zf.extractall(temp_dir)

    doc_xml_path = os.path.join(temp_dir, "word", "document.xml")
    if os.path.exists(doc_xml_path):
        with open(doc_xml_path, 'rb') as f:
            content = f.read()
        new_content = polish_document_xml(content)
        with open(doc_xml_path, 'wb') as f:
            f.write(new_content)

    with zipfile.ZipFile(docx_path, 'w', zipfile.ZIP_DEFLATED) as zf:
        for root_dir, dirs, files in os.walk(temp_dir):
            for file in files:
                full_path = os.path.join(root_dir, file)
                rel_path = os.path.relpath(full_path, temp_dir)
                zf.write(full_path, rel_path)

    shutil.rmtree(temp_dir)
    print(f"Polished {docx_path} to publication quality!")

if __name__ == "__main__":
    import sys
    target = sys.argv[1] if len(sys.argv) > 1 else "document.docx"
    polish_docx_file(target)
