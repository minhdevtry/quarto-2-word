# Cẩm Nang Giải Phẫu File DOCX (Anatomy Cheatsheet)

Tài liệu tham khảo bổ trợ cho Bước 1 của skill `docx-template-to-qmd`. Hướng dẫn các đoạn mã Python để trích xuất nhanh cấu trúc OpenXML từ file mẫu.

---

## 1. Trích Xuất Kích Thước Trang & Lề (`sectPr`)

```python
import xml.etree.ElementTree as ET
import zipfile

W_NS = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
w_tag = lambda t: f"{{{W_NS}}}{t}"

with zipfile.ZipFile("sample.docx", "r") as z:
    doc_xml = z.read("word/document.xml")
    root = ET.fromstring(doc_xml)

for sectPr in root.iter(w_tag("sectPr")):
    pgSz = sectPr.find(w_tag("pgSz"))
    if pgSz is not None:
        print("Page Size:", pgSz.attrib)  # w:w="11907", w:h="16840" (A4)
    
    pgMar = sectPr.find(w_tag("pgMar"))
    if pgMar is not None:
        print("Page Margins:", pgMar.attrib)
        # top/bottom/left/right in twips (1134 dxa = 2.0 cm)
```

---

## 2. Trích Xuất Bảng Style & Font Mặc Định (`styles.xml`)

```python
with zipfile.ZipFile("sample.docx", "r") as z:
    styles_xml = z.read("word/styles.xml")
    root = ET.fromstring(styles_xml)

for style in root.iter(w_tag("style")):
    style_id = style.get(w_tag("styleId"))
    style_type = style.get(w_tag("type"))
    name = style.find(w_tag("name"))
    name_val = name.get(w_tag("val")) if name is not None else ""
    
    rPr = style.find(w_tag("rPr"))
    font_name = ""
    font_sz = ""
    if rPr is not None:
        rFonts = rPr.find(w_tag("rFonts"))
        if rFonts is not None:
            font_name = rFonts.get(w_tag("ascii")) or rFonts.get(w_tag("hAnsi"))
        sz = rPr.find(w_tag("sz"))
        if sz is not None:
            font_sz = f"{int(sz.get(w_tag('val')))/2} pt"
            
    print(f"Style: {style_id:20} | Type: {style_type:10} | Name: {name_val:20} | Font: {font_name} | Size: {font_sz}")
```

---

## 3. Trích Xuất Toàn Bộ Media / Ảnh

```python
import os
import zipfile

out_media_dir = "media"
os.makedirs(out_media_dir, exist_ok=True)

with zipfile.ZipFile("sample.docx", "r") as z:
    for name in z.namelist():
        if name.startswith("word/media/"):
            filename = os.path.basename(name)
            if filename:
                with open(os.path.join(out_media_dir, filename), "wb") as f:
                    f.write(z.read(name))
                print(f"Extracted media: {filename}")
```

---

## 4. Kiểm Tra Header/Footer & Quan Hệ Package

```python
with zipfile.ZipFile("sample.docx", "r") as z:
    files = z.namelist()
    headers = [f for f in files if f.startswith("word/header")]
    footers = [f for f in files if f.startswith("word/footer")]
    print("Found Headers:", headers)
    print("Found Footers:", footers)
    if "word/_rels/document.xml.rels" in files:
        rels_xml = z.read("word/_rels/document.xml.rels").decode("utf-8")
        print("Document Relationships:\n", rels_xml)
```
