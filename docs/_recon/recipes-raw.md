# Recipes thô từ 2 script polish_docx

Dữ liệu thô trích từ:
- `quarto-homework/polish_homework_docx.py` (814 dòng) — script phiếu bài tập sư phạm.
- `quarto-demo/polish_docx.py` (224 dòng) — script báo cáo học thuật chuẩn Booktabs.

Mỗi recipe là một khối xử lý OpenXML thực sự tạo ra hiệu ứng nhìn thấy được trên file `.docx`. Đặt tên theo **hiệu ứng thị giác** trên file Word, không phải theo tên hàm Python. Kèm `file:dòng` đã kiểm chứng.

Phạm vi áp dụng:
- `HW` = chỉ có ở `polish_homework_docx.py`.
- `DEMO` = chỉ có ở `polish_docx.py`.
- `CẢ HAI` = cùng hiệu ứng nhưng cách làm khác nhau, hoặc chỉ cách này đúng ở một script nhưng có cách tương đương đáng đối chiếu ở script kia.

---

## Phần 1 — Catalog recipe

### Recipe 1 — Header 2 cột: icon sách + tiêu đề phiếu bài tập + số trang có ảnh inline

- **Phạm vi:** `HW`.
- **Nó làm gì:** Trên mỗi trang xuất hiện một bảng ẩn 2 cột nằm ngang đỉnh trang: cột trái có icon cuốn sách inline + dòng chữ "PHIẾU BÀI TẬP TOÁN 7 CÔ LINH ORI" màu xanh dương đậm; cột phải có chữ "Trang " + số trang tự sinh (trường `PAGE`) + dải sọc xéo. Có đường kẻ dưới cùng màu `0000CC` ngăn cách header với thân trang. Toàn bộ font là Palatino Linotype, tiêu đề 10.5pt (`sz="21"`), số trang 10pt.
- **Địa chỉ:** `quarto-homework/polish_homework_docx.py:29-182` (hàm `build_pristine_header_xml`); kết quả được ghi ra `word/header1.xml` tại `quarto-homework/polish_homework_docx.py:734-737`.
- **Snippet copy được:**
  ```xml
  <w:hdr xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"
         xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"
         xmlns:wp="http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing"
         xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main"
         xmlns:pic="http://schemas.openxmlformats.org/drawingml/2006/picture">
    <w:tbl>
      <w:tblPr>
        <w:tblW w:w="9600" w:type="dxa"/>
        <w:jc w:val="center"/>
        <w:tblBorders>
          <w:bottom w:val="single" w:sz="6" w:space="0" w:color="0000CC"/>
        </w:tblBorders>
      </w:tblPr>
      <w:tblGrid>
        <w:gridCol w:w="6800"/>
        <w:gridCol w:w="2800"/>
      </w:tblGrid>
      <w:tr>
        <w:trPr><w:cantSplit/></w:trPr>
        <w:tc>
          <w:tcPr><w:tcW w:w="6800" w:type="dxa"/></w:tcPr>
          <w:p>
            <w:r>
              <w:drawing>
                <wp:inline distT="0" distB="0" distL="0" distR="0">
                  <wp:extent cx="450000" cy="225000"/>
                  <wp:docPr id="1" name="BookIcon"/>
                  <a:graphic>
                    <a:graphicData uri="http://schemas.openxmlformats.org/drawingml/2006/picture">
                      <pic:pic>
                        <pic:nvPicPr><pic:cNvPr id="1" name="BookIcon"/></pic:nvPicPr>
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
                <w:b/><w:color w:val="0000CC"/><w:sz w:val="21"/>
              </w:rPr>
              <w:t xml:space="preserve">  PHIẾU BÀI TẬP TOÁN 7 CÔ LINH ORI</w:t>
            </w:r>
          </w:p>
        </w:tc>
        <w:tc>...<w:fldSimple w:instr="PAGE"><w:r><w:rPr><w:rFonts w:ascii="Palatino Linotype" w:hAnsi="Palatino Linotype"/><w:b/><w:color w:val="0000CC"/><w:sz w:val="20"/></w:rPr><w:t>1</w:t></w:r></w:fldSimple>...</w:tc>
      </w:tr>
    </w:tbl>
  </w:hdr>
  ```
  (Phần cột phải với `<w:fldSimple w:instr="PAGE">` nằm trong `quarto-homework/polish_homework_docx.py:112-179`.)
- **Khi nào cần dùng:** Khi tài liệu Quarto xuất ra `.docx` mà Quarto/Pandoc không sinh header, hoặc sinh header trống. Triệu chứng: mở file Word thấy phần đầu trang trống trơn, không có logo/tiêu đề/số trang. Cần tiêm một header đầy đủ gồm ảnh inline (icon), text branding và trường `PAGE` để Word tự render số trang.

### Recipe 2 — Footer 2 cột: tiêu đề phiếu + dải sọc ngang thương hiệu

- **Phạm vi:** `HW`.
- **Nó làm gì:** Dưới mỗi trang có bảng ẩn 2 cột: cột trái in tiêu đề phiếu (tham số `sheet_title` truyền vào, mặc định "Toán 7 - Phiếu bài tập") màu xám `#666666` size 9pt; cột phải chứa ảnh inline "FooterPattern" chiếm 1.000.000 EMU × 150.000 EMU. Có đường kẻ trên cùng màu `0000CC` ngăn cách. Toàn bộ font Palatino Linotype.
- **Địa chỉ:** `quarto-homework/polish_homework_docx.py:184-286` (hàm `build_pristine_footer_xml`); ghi ra file tại `quarto-homework/polish_homework_docx.py:739-741`.
- **Snippet copy được:**
  ```xml
  <w:ftr xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"
         xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"
         xmlns:wp="http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing"
         xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main"
         xmlns:pic="http://schemas.openxmlformats.org/drawingml/2006/picture">
    <w:tbl>
      <w:tblPr>
        <w:tblW w:w="9600" w:type="dxa"/>
        <w:jc w:val="center"/>
        <w:tblBorders>
          <w:top w:val="single" w:sz="6" w:space="0" w:color="0000CC"/>
        </w:tblBorders>
      </w:tblPr>
      <w:tblGrid>
        <w:gridCol w:w="6000"/>
        <w:gridCol w:w="3600"/>
      </w:tblGrid>
      <w:tr>
        <w:trPr><w:cantSplit/></w:trPr>
        <w:tc>
          <w:tcPr><w:tcW w:w="6000" w:type="dxa"/></w:tcPr>
          <w:p>
            <w:r>
              <w:rPr>
                <w:rFonts w:ascii="Palatino Linotype" w:hAnsi="Palatino Linotype"/>
                <w:color w:val="666666"/><w:sz w:val="18"/>
              </w:rPr>
              <w:t xml:space="preserve">{sheet_title}</w:t>
            </w:r>
          </w:p>
        </w:tc>
        <w:tc>
          <w:tcPr><w:tcW w:w="3600" w:type="dxa"/></w:tcPr>
          <w:p>
            <w:r>
              <w:drawing>
                <wp:inline distT="0" distB="0" distL="0" distR="0">
                  <wp:extent cx="1000000" cy="150000"/>
                  <wp:docPr id="3" name="FooterPattern"/>
                  <a:graphic>
                    <a:graphicData uri="http://schemas.openxmlformats.org/drawingml/2006/picture">
                      <pic:pic>
                        <pic:nvPicPr><pic:cNvPr id="3" name="FooterPattern"/></pic:nvPicPr>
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
  </w:ftr>
  ```
- **Khi nào cần dùng:** Cùng điều kiện với Recipe 1. Footer đặt tiêu đề phiếu cố định vào chân trang để học sinh dễ nhận biết đang làm bài số mấy. Tham số `sheet_title` của hàm (xem `quarto-homework/polish_homework_docx.py:184`) chính là chuỗi cần hiển thị — mỗi biến thể phiếu bài tập sẽ truyền chuỗi khác nhau (xem `quarto-homework/polish_homework_docx.py:813` — `title = sys.argv[2]`).

### Recipe 3 — Ép lề trang 2cm mọi hướng, header/footer 0.71cm, neo header1/footer1 vào sectPr

- **Phạm vi:** `HW`.
- **Nó làm gì:** Với từng `<w:sectPr>` trong `document.xml`, xóa sạch `headerReference`/`footerReference` cũ (nếu có) rồi chèn ở vị trí 0 và 1 hai reference loại `default` trỏ tới `rIdHeader1` và `rIdFooter1`. Đồng thời set `<w:pgMar>` với top/bottom/left/right = 1134 twips (= 2.0 cm) và header/footer offset = 403 twips (= 0.71 cm).
- **Địa chỉ:** `quarto-homework/polish_homework_docx.py:403-427`.
- **Snippet copy được:**
  ```python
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
  ```
- **Khi nào cần dùng:** Khi Quarto xuất ra docx mà file không có header/footer, hoặc có nhưng `pgMar` mặc định 1 inch (1440 twips) không khớp yêu cầu sư phạm 2cm. Triệu chứng: file Word mở ra, lề trang quá rộng, header/footer nằm sát mép giấy. Phải thay id reference bằng chuỗi cố định `rIdHeader1`/`rIdFooter1` để khớp với quan hệ đã ghi trong `document.xml.rels` (xem `quarto-homework/polish_homework_docx.py:766-767`).

### Recipe 4 — Ép line-height mọi đoạn về 1.3 lines (260 twips, lineRule=auto)

- **Phạm vi:** `HW`.
- **Nó làm gì:** Với từng `<w:p>` trong toàn bộ tài liệu, đảm bảo có `<w:pPr>` rồi tìm/ tạo `<w:spacing>` và set `w:line="260" w:lineRule="auto"` (chỉ khi chưa có thuộc tính `line`).
- **Địa chỉ:** `quarto-homework/polish_homework_docx.py:430-440`.
- **Snippet copy được:**
  ```python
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
  ```
- **Khi nào cần dùng:** Khi Quarto xuất docx với line-height mặc định 240 twips (1.0 line) hoặc 276 twips (1.15 line) của Pandoc. Triệu chứng: tài liệu trông dồn dòng, đọc khó. Cần nâng lên 1.3 lines để dễ chữa bài cho học sinh. Không ghi đè khi đoạn đã có `line` riêng — chỉ thiết lập nếu thiếu.


### Recipe 5 — Tô đỏ tiêu đề mục chính (15pt) khi đoạn bắt đầu bằng mẫu câu đặc trưng

- **Phạm vi:** `HW`.
- **Nó làm gì:** Lấy toàn bộ text thô của mỗi đoạn, `strip()` rồi kiểm tra `startswith` với danh sách tiền tố cứng: `"1. Nhân, chia"`, `"2. Tính chất"`, `"1. Định nghĩa"`, `"2. Các quy tắc"`, `"I. Bài tập trắc nghiệm"`, `"II. Bài tập tự luận"`, `"III. Bài tập về nhà"`, `"I. TRẮC NGHIỆM"`, `"II. TỰ LUẬN"`, `"III. BTVN"`. Nếu khớp: thêm `before="120" after="50"` cho `<w:spacing>`, đổi/tạo `<w:color w:val="FF0000"/>`, thêm `<w:b/>`, set `<w:sz w:val="25"/>` (12.5pt) cho mọi `<w:r>` trong đoạn.
- **Địa chỉ:** `quarto-homework/polish_homework_docx.py:442-465`.
- **Snippet copy được:**
  ```python
  p_text = "".join(p.itertext()).strip()

  red_prefixes = ["1. Nhân, chia", "2. Tính chất", "1. Định nghĩa", "2. Các quy tắc",
                  "I. Bài tập trắc nghiệm", "II. Bài tập tự luận",
                  "III. Bài tập về nhà", "I. TRẮC NGHIỆM", "II. TỰ LUẬN", "III. BTVN"]
  if any(p_text.startswith(pref) for pref in red_prefixes):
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
  ```
- **Khi nào cần dùng:** Khi tài liệu Quarto dùng `<div>` hoặc callout làm tiêu đề đề mục lớn, nhưng Quarto không in đỏ/in đậm được. Mỗi lần sinh phiếu bài tập mới, danh sách tiền tố phải được cập nhật cho khớp với tiêu đề thực tế trong `homework.qmd` / `homework-luy-thua.qmd` (xem `quarto-homework/homework.qmd:18,28,49` — đề mục được Quarto render ra văn bản thường). Cảnh báo: tiền tố `"I. Bài tập trắc nghiệm"` viết thường sẽ đụng `"I. Bài tập..."` ở chuỗi khác; dùng chuỗi đầy đủ thay vì chuỗi rút gọn.

### Recipe 6 — Tô xanh lá tiêu đề phân mục con "Phần cơ bản / nâng cao" (12pt)

- **Phạm vi:** `HW`.
- **Nó làm gì:** Tương tự Recipe 5, nhưng với 2 tiền tố `"* Phần cơ bản"`, `"* Phần nâng cao"`. Khi khớp: `before="80" after="40"`, đổi màu `<w:color w:val="008000"/>` (xanh lá), thêm `<w:b/>`, set `<w:sz w:val="24"/>` (12pt).
- **Địa chỉ:** `quarto-homework/polish_homework_docx.py:467-486`.
- **Snippet copy được:**
  ```python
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
  ```
- **Khi nào cần dùng:** Khi trong phiếu bài tập có đề mục con đánh dấu mức độ khó (cơ bản vs nâng cao) và cần phân biệt thị giác với đề mục chính màu đỏ (Recipe 5). Dấu hoa thị `"* "` ở đầu là literal từ file `.qmd` nên cần giữ nguyên trong danh sách.

### Recipe 7 — Căn giữa + đặt width 9600 dxa cho mọi bảng trong body

- **Phạm vi:** `HW`.
- **Nó làm gì:** Lặp qua tất cả `<w:tbl>` con trực tiếp của `<w:body>`. Với mỗi bảng đảm bảo có `<w:tblPr>`, sau đó tìm hoặc tạo `<w:jc>` set val=center và `<w:tblW>` set w=9600 type=dxa. Đây là tiền xử lý bắt buộc trước khi áp dụng các recipe 8-11 cho bảng.
- **Địa chỉ:** `quarto-homework/polish_homework_docx.py:489-510`.
- **Snippet copy được:**
  ```python
  body = root.find(w_tag('body'))
  for elem in list(body):
      if elem.tag != w_tag('tbl'):
          continue
      tbl = elem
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
  ```
- **Khi nào cần dùng:** Khi Quarto xuất bảng nhưng không căn giữa, hoặc để rộng theo `gridCol` tự nhiên của Pandoc (rộng hơn lề trang 2cm). Triệu chứng: bảng tràn lề phải. Cần chuẩn hóa về đúng 9600 dxa (16.93 cm) trước khi tô viền/bôi màu. Trong script này, bước này chạy cho mọi bảng; các bước sau (Recipe 8, 9, 10) sẽ phủ lên trên cùng `tblPr` đó.


### Recipe 8 — Tái cấu trúc bảng đáp án trắc nghiệm thành lưới 10 cột có header xanh

- **Phạm vi:** `HW`.
- **Nó làm gì:** Phát hiện bảng chứa chuỗi đáp án (heuristic: full text có `"1"` và (`"10"` hoặc `"20"`) và KHÔNG chứa `"Câu "` hoặc `"Bài "`). Nếu `re.findall(r'[A-D]', full_text)` thu được ≥10 khóa, tạo danh sách `(1, k1), (2, k2), …`, gọi `make_answer_table_xml` để tạo `<w:tbl>` mới, thay thế bảng cũ trong body. Bảng mới có: `<w:tblBorders>` đơn 1pt màu `0D87D3` mọi cạnh, grid 10 cột × `960` dxa, mỗi cặp hàng `(STT, đáp án)` cho 10 câu, hàng STT nền `0D87D3` chữ trắng bold 12pt, hàng đáp án nền `E0F2FE` chữ xanh `0000CC` bold 12pt.
- **Địa chỉ:** `quarto-homework/polish_homework_docx.py:512-524` (phát hiện + thay thế); cấu trúc bảng mới ở `quarto-homework/polish_homework_docx.py:288-397` (hàm `make_answer_table_xml`).
- **Snippet copy được:**
  ```python
  is_ans_table = ("1" in full_text and ("10" in full_text or "20" in full_text)
                  and not ("Câu " in full_text or "Bài " in full_text))
  if is_ans_table:
      keys = re.findall(r'[A-D]', full_text)
      if len(keys) >= 10:
          ans_pairs = [(str(i+1), k) for i, k in enumerate(keys)]
          new_table = make_answer_table_xml(ans_pairs)
          for i, child in enumerate(list(body)):
              if child is tbl:
                  body[i] = new_table
                  break
          continue
  ```
  Phần sinh grid + 2 hàng mẫu (xem `quarto-homework/polish_homework_docx.py:307-395`):
  ```xml
  <w:tbl>
    <w:tblPr>
      <w:tblStyle w:val="Table"/>
      <w:tblW w:w="9600" w:type="dxa"/>
      <w:jc w:val="center"/>
      <w:tblBorders>
        <w:top w:val="single" w:sz="8" w:space="0" w:color="0D87D3"/>
        ... 4 cạnh + insideH + insideV ...
      </w:tblBorders>
    </w:tblPr>
    <w:tblGrid>
      <w:gridCol w:w="960"/><w:gridCol w:w="960"/>... (10 cột)
    </w:tblGrid>
    <w:tr>
      <w:trPr><w:cantSplit/></w:trPr>
      <w:tc>
        <w:tcPr>
          <w:tcW w:w="960" w:type="dxa"/>
          <w:shd w:val="clear" w:color="auto" w:fill="0D87D3"/>
        </w:tcPr>
        <w:p>
          <w:pPr><w:jc w:val="center"/><w:spacing w:before="20" w:after="20"/></w:pPr>
          <w:r>
            <w:rPr><w:color w:val="FFFFFF"/><w:b/><w:sz w:val="24"/>
              <w:rFonts w:ascii="Palatino Linotype" w:hAnsi="Palatino Linotype"/>
            </w:rPr>
            <w:t>1</w:t>
          </w:r>
        </w:p>
      </w:tc>
      ...
    </w:tr>
    <w:tr>... hàng key answer nền E0F2FE chữ 0000CC ...</w:tr>
  </w:tbl>
  ```
- **Khi nào cần dùng:** Khi Quarto xuất bảng chứa các đáp án A/B/C/D dưới dạng text thuần (do tác giả gõ tay trong `.qmd`), thay vì để bảng thô, cần trình bày lại thành dạng "phiếu đáp án 10 cột" dễ chấm. Heuristic dựa trên chuỗi `"1"` + `"10"`/`"20"` + không có `"Câu "`/`"Bài "` — bất cứ bảng nào thỏa thì bị thay thế. Lưu ý: bảng có chữ "10" hoặc "20" trong cell mà không phải đáp án (ví dụ bảng "Top 10") sẽ bị nhận nhầm; tác giả script không có bảo vệ.

### Recipe 9 — Viền Cyan 1.5pt quanh khung lý thuyết + bỏ hàng rỗng đầu

- **Phạm vi:** `HW`.
- **Nó làm gì:** Phát hiện bảng lý thuyết bằng chuỗi khóa (`"Ta có thể nhân, chia"`, `"tính chất giống với"`, `"Lũy thừa bậc"`, `"thừa số x"`, `"Nhân hai lũy thừa"`, `"Lũy thừa của một tích"`). Nếu bảng có >1 hàng và hàng đầu KHÔNG chứa các cụm từ lý thuyết, xóa hàng đầu (loại bỏ header thừa). Sau đó set `<w:tblBorders>`: 4 cạnh ngoài `val="single" sz="12" color="00B0F0"` (1.5pt cyan), `insideH`/`insideV` = `none`. Mỗi `<w:tc>` được thêm `<w:shd fill="FFFFFF"/>` (nền trắng) và `<w:tcMar>` với top/bottom 100, left/right 140 dxa.
- **Địa chỉ:** `quarto-homework/polish_homework_docx.py:526-577`.
- **Snippet copy được:**
  ```python
  is_theory_box = ("Ta có thể nhân, chia" in full_text or "tính chất giống với" in full_text or
                   "Lũy thừa bậc" in full_text or "thừa số x" in full_text or
                   "Nhân hai lũy thừa" in full_text or "Lũy thừa của một tích" in full_text)
  if is_theory_box:
      rows = tbl.findall(w_tag('tr'))
      if len(rows) > 1:
          first_row_text = "".join(rows[0].itertext()).strip()
          if not any(k in first_row_text for k in ["Ta có thể", "Lũy thừa bậc",
                                                    "Nhân hai lũy thừa", "thừa số"]):
              tbl.remove(rows[0])
      # ... đặt 4 cạnh ngoài single 12pt cyan 00B0F0, inside = none,
      # mỗi cell nền trắng, cellMar 100/100/140/140
  ```
- **Khi nào cần dùng:** Khi Quarto/Pandoc render callout-note thành bảng 1 cột, bảng đó chứa lý thuyết. Triệu chứng: callout có viền xám mặc định, không nổi bật. Cần thay bằng viền cyan 1.5pt quanh ngoài, không có đường kẻ ngang/dọc bên trong, nền trắng. Hàng đầu tiên nếu chỉ là header rỗng (do Pandoc tự sinh) cần được gỡ để lý thuyết không bị tách rời khỏi nội dung.

### Recipe 10 — Khung câu hỏi có thanh tiêu đề xanh chữ vàng, viền 1pt xanh dương

- **Phạm vi:** `HW`.
- **Nó làm gì:** Phát hiện bảng câu hỏi bằng `"Câu "` hoặc `"Bài "`. Vẽ viền ngoài `<w:tblBorders>` `val="single" sz="8" color="0D87D3"` (1pt) cho 4 cạnh, viền trong `insideH`/`insideV` cùng màu nhưng `sz="4"` (0.5pt). Từng hàng (`<w:tr>`) phải có `<w:cantSplit/>` (chống ngắt giữa trang). Hàng đầu tiên (`row_idx == 0`) là thanh tiêu đề: nền `<w:shd fill="0D87D3"/>`, mỗi đoạn thêm `<w:keepNext/>`, `before/after="30"`, mọi run đổi màu `FFFF00` (vàng) bold size 12.5pt, font Palatino Linotype. Trong thanh tiêu đề, mọi `<w:r>` có `<w:drawing>` và không có `<w:t>` (icon trang trí) bị xóa — đây là cơ chế dọn icon rác. Nếu đoạn có nhiều `<w:pPr>` thì chỉ giữ cái đầu. Các hàng còn lại: nền trắng, mỗi đoạn được gỡ `<w:ind>` (thụt đầu dòng) và gỡ pPr thừa.
- **Địa chỉ:** `quarto-homework/polish_homework_docx.py:579-701`.
- **Snippet copy được:**
  ```python
  is_question_box = ("Câu " in full_text or "Bài " in full_text)
  if is_question_box:
      border_color = "0D87D3"
      header_bg = "0D87D3"
      header_text_color = "FFFF00"
      # ... 4 cạnh ngoài single 8pt 0D87D3, inside single 4pt 0D87D3
      for row_idx, tr in enumerate(rows):
          # cantSplit trên mọi hàng
          # hàng 0: shd fill=0D87D3, các run: color FFFF00, b, sz 25, font Palatino
          # trong hàng 0, xóa mọi r có drawing mà không có t (icon rác)
          # các hàng khác: gỡ ind, gỡ pPr thừa
  ```
- **Khi nào cần dùng:** Khi callout-tip trong Quarto render thành bảng 1 cột có chữ "Câu 1" / "Bài 1" trong header row, cần biến thành "phiếu câu hỏi" có thanh tiêu đề màu xanh nổi bật, chữ vàng, viền liền 1pt. Cơ chế `cantSplit` (xem `quarto-homework/polish_homework_docx.py:611-612`) ngăn không cho Word tách một câu hỏi làm nhiều trang. Cơ chế dọn icon rác (xem `quarto-homework/polish_homework_docx.py:645-650`) chỉ áp dụng cho hàng tiêu đề, nên nếu icon nằm trong thân câu hỏi sẽ KHÔNG bị xóa.


### Recipe 11 — Bảng phụ: gỡ toàn bộ viền, gỡ nền shading

- **Phạm vi:** `HW`.
- **Nó làm gì:** Với bất kỳ bảng nào KHÔNG phải đáp án (Recipe 8), KHÔNG phải khung lý thuyết (Recipe 9), KHÔNG phải khung câu hỏi (Recipe 10) — tức là bảng "nội bộ" còn lại — script set 6 cạnh `<w:tblBorders>` `val="none"`, đồng thời gỡ `<w:shd>` khỏi mọi `<w:tcPr>` nếu có.
- **Địa chỉ:** `quarto-homework/polish_homework_docx.py:703-719`.
- **Snippet copy được:**
  ```python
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
  ```
- **Khi nào cần dùng:** Phần "fallback" cho mọi bảng Quarto sinh ra không thuộc 3 loại trên. Triệu chứng: bảng phụ (bảng bố cục 2 cột, bảng chú thích, …) bị Pandoc tô viền xám mặc định, làm rối mắt. Script gỡ hết. Lưu ý: chỉ gỡ `<w:shd>`, KHÔNG reset `<w:tcW>` hay `<w:tcMar>`, nên nếu cell có nền từ style cha, vẫn hiển thị.

### Recipe 12 — Trích ảnh từ file mẫu (image12*, image1*) vào `word/media/`

- **Phạm vi:** `HW`.
- **Nó làm gì:** Mở file mẫu `sample_docx` (mặc định `/home/minhdn3/Downloads/aaa.docx`), liệt kê `namelist()`. Với mỗi entry có tên bắt đầu bằng `word/media/image12` HOẶC `word/media/image1`, ghi binary xuống `temp_dir/word/media/<filename>` (tự tạo thư mục nếu chưa có).
- **Địa chỉ:** `quarto-homework/polish_homework_docx.py:724-731`.
- **Snippet copy được:**
  ```python
  with zipfile.ZipFile(sample_docx, 'r') as z:
      for name in z.namelist():
          if name.startswith('word/media/image12') or name.startswith('word/media/image1'):
              dest = os.path.join(temp_dir, name)
              os.makedirs(os.path.dirname(dest), exist_ok=True)
              with open(dest, 'wb') as f:
                  f.write(z.read(name))
  ```
- **Khi nào cần dùng:** Khi header/footer mới cần tham chiếu ảnh nhưng file docx đầu vào KHÔNG có sẵn ảnh đó. Phải "mượn" ảnh từ file mẫu (`aaa.docx`). Ảnh được tiêm vào package theo đúng tên `image126.png`, `image127.png`, `image129.png` đã hardcode trong `word/_rels/header1.xml.rels` và `word/_rels/footer1.xml.rels` (xem Recipe 13). Nếu file mẫu không chứa 3 file ảnh này với đúng tên, header/footer sẽ hiển thị ảnh trống.

### Recipe 13 — Ghi header1.xml, footer1.xml, và `_rels` riêng cho từng cái

- **Phạm vi:** `HW`.
- **Nó làm gì:** Tạo `word/header1.xml` bằng nội dung `build_pristine_header_xml()`, tạo `word/footer1.xml` bằng `build_pristine_footer_xml(sheet_title)`. Tạo `word/_rels/header1.xml.rels` với 2 relationship: `rId1` → `media/image126.png`, `rId2` → `media/image127.png`. Tạo `word/_rels/footer1.xml.rels` với 1 relationship: `rId1` → `media/image129.png`. Mỗi file rels dùng namespace package mặc định, content-type không khai báo (để Content_Types xử lý — xem Recipe 15).
- **Địa chỉ:** `quarto-homework/polish_homework_docx.py:733-758`.
- **Snippet copy được:**
  ```xml
  <!-- word/_rels/header1.xml.rels -->
  <?xml version="1.0" encoding="UTF-8" standalone="yes"?>
  <Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
    <Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/image" Target="media/image126.png"/>
    <Relationship Id="rId2" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/image" Target="media/image127.png"/>
  </Relationships>

  <!-- word/_rels/footer1.xml.rels -->
  <?xml version="1.0" encoding="UTF-8" standalone="yes"?>
  <Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
    <Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/image" Target="media/image129.png"/>
  </Relationships>
  ```
- **Khi nào cần dùng:** Bắt buộc chạy ngay sau Recipe 12. Mỗi part header/footer có file `.rels` riêng (không nằm chung `word/_rels/document.xml.rels`). `rId1`/`rId2` ở đây là id **nội bộ** trong phạm vi part đó — không trùng với `rIdHeader1`/`rIdFooter1` đã dùng trong `document.xml.rels` (xem Recipe 14).

### Recipe 14 — Nối 2 relationship mới vào `word/_rels/document.xml.rels`

- **Phạm vi:** `HW`.
- **Nó làm gì:** Mở `word/_rels/document.xml.rels` dạng text. Nếu chuỗi `"rIdHeader1"` chưa tồn tại, chèn ngay trước `</Relationships>` 2 thẻ: `Id="rIdHeader1" Type="…/relationships/header" Target="header1.xml"` và `Id="rIdFooter1" Type="…/relationships/footer" Target="footer1.xml"`. Có cờ kiểm tra idempotent: chạy lần 2 không ghi đè.
- **Địa chỉ:** `quarto-homework/polish_homework_docx.py:760-769`.
- **Snippet copy được:**
  ```python
  doc_rels_path = os.path.join(temp_dir, 'word', '_rels', 'document.xml.rels')
  if os.path.exists(doc_rels_path):
      with open(doc_rels_path, 'rb') as f:
          content = f.read().decode('utf-8')

      if 'rIdHeader1' not in content:
          content = content.replace('</Relationships>',
              '<Relationship Id="rIdHeader1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/header" Target="header1.xml"/>'
              '<Relationship Id="rIdFooter1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/footer" Target="footer1.xml"/>'
              '</Relationships>')
          with open(doc_rels_path, 'wb') as f:
              f.write(content.encode('utf-8'))
  ```
- **Khi nào cần dùng:** Khi sectPr đã tham chiếu `rIdHeader1`/`rIdFooter1` (xem Recipe 3) mà package chưa khai báo relationship tương ứng — Word sẽ mở file nhưng header/footer hiển thị trống. Id `rIdHeader1`/`rIdFooter1` chọn cố định (không dùng `Id="rIdNN"` tự sinh) để khớp với id đã ghi trong sectPr.

### Recipe 15 — Khai báo Content-Type cho header1.xml và footer1.xml

- **Phạm vi:** `HW`.
- **Nó làm gì:** Mở `[Content_Types].xml` dạng text. Nếu chuỗi `"/word/header1.xml"` chưa có, chèn ngay trước `</Types>` 2 thẻ `<Override>`: một cho `PartName="/word/header1.xml"` ContentType=`application/vnd.openxmlformats-officedocument.wordprocessingml.header+xml`, một cho `PartName="/word/footer1.xml"` tương ứng. Idempotent.
- **Địa chỉ:** `quarto-homework/polish_homework_docx.py:771-780`.
- **Snippet copy được:**
  ```python
  ct_path = os.path.join(temp_dir, '[Content_Types].xml')
  if os.path.exists(ct_path):
      with open(ct_path, 'rb') as f:
          content = f.read().decode('utf-8')
      if '/word/header1.xml' not in content:
          content = content.replace('</Types>',
              '<Override PartName="/word/header1.xml" '
              'ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.header+xml"/>'
              '<Override PartName="/word/footer1.xml" '
              'ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.footer+xml"/>'
              '</Types>')
          with open(ct_path, 'wb') as f:
              f.write(content.encode('utf-8'))
  ```
- **Khi nào cần dùng:** Mỗi khi thêm part mới (header/footer) vào package, `[Content_Types].xml` phải được cập nhật với ContentType đúng — nếu không, Word sẽ từ chối mở hoặc hiển thị lỗi "file is corrupt". Triệu chứng khi thiếu: file docx mở được nhưng header/footer biến mất. Cờ kiểm tra `'/word/header1.xml' not in content` dùng chuỗi literal — nếu Quarto/Pandoc thay đổi cách ghi path (ví dụ thêm `./` ở đầu) thì cờ này sẽ đánh giả.


### Recipe 16 — Bỏ qua bảng không phải dữ liệu (< 2 cột) trong script demo

- **Phạm vi:** `DEMO`.
- **Nó làm gì:** Lặp `<w:tbl>` trong `document.xml`. Với mỗi bảng, tìm `<w:tblGrid>` rồi đếm `<w:gridCol>`. Nếu `<w:tblGrid>` không tồn tại hoặc số cột `< 2`, `continue` — bảng đó không bị động vào.
- **Địa chỉ:** `quarto-demo/polish_docx.py:15-24`.
- **Snippet copy được:**
  ```python
  for tbl in root.iter(w_tag('tbl')):
      tblGrid = tbl.find(w_tag('tblGrid'))
      if tblGrid is None:
          continue
      cols = list(tblGrid.findall(w_tag('gridCol')))
      num_cols = len(cols)
      if num_cols < 2:
          continue
  ```
- **Khi nào cần dùng:** Khi bảng 1 cột dùng làm khung chứa (callout, hộp lý thuyết) bị script dân dụng thao tác nhầm — lệch viền, lệch font. Heuristic 2 cột trở lên được chọn vì bảng dữ liệu luôn có ≥ 2 cột. Bảng 1 cột được để nguyên, giữ nguyên style cha.
- **So sánh với `HW`:** `HW` không có bước lọc này — nó xử lý tất cả bảng rồi phân loại bằng heuristic nội dung (Recipe 8-11). Hai script dùng hai triết lý khác nhau: `DEMO` lọc sớm theo cấu trúc, `HW` phân loại muộn theo nội dung.

### Recipe 17 — Căn giữa + width 9070 dxa (16.0 cm) cho bảng dữ liệu

- **Phạm vi:** `DEMO`.
- **Nó làm gì:** Với mỗi bảng ≥ 2 cột, đảm bảo có `<w:tblPr>`, tìm/ tạo `<w:jc val="center"/>` và `<w:tblW w="9070" type="dxa"/>`. Width 9070 dxa tương ứng 16.0 cm — bằng chiều rộng A4 (21cm) trừ lề 2cm + 3cm + 2cm = 7cm.
- **Địa chỉ:** `quarto-demo/polish_docx.py:31-41`.
- **Snippet copy được:**
  ```python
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
  tblW.set(w_tag('w'), '9070')
  tblW.set(w_tag('type'), 'dxa')
  ```
- **Khi nào cần dùng:** Bảng dữ liệu Markdown (`| col | col |`) trong Quarto bị Pandoc render với width tự nhiên (không vừa lề) hoặc lệch trái. Cần ép về 16.0 cm và căn giữa. Khác với `HW` (Recipe 7 dùng 9600 dxa ≈ 16.93 cm cho lề 2cm đều), `DEMO` dùng 9070 vì lề trái 3cm cho đóng gáy.
- **So sánh với `HW`:** Cùng hiệu ứng "căn giữa + đặt width chuẩn A4", khác con số. `HW:9600 / DEMO:9070`. Lý do: `HW` lề đều 2cm nên lề trái 2cm → body width = 21 − 4 = 17 cm = 9639 dxa, lấy 9600; `DEMO` lề trái 3cm nên body = 21 − 5 = 16 cm = 9072 dxa, lấy 9070.

### Recipe 18 — Cell margin chuẩn: trên/dưới 80 dxa, trái/phải 40 dxa

- **Phạm vi:** `DEMO`.
- **Nó làm gì:** Trong `<w:tblPr>`, tìm/ tạo `<w:tblCellMar>`, đặt `top/bottom` = 80 dxa và `left/right` = 40 dxa. Đây là cell margin dùng khi cell không khai báo `<w:tcMar>` riêng.
- **Địa chỉ:** `quarto-demo/polish_docx.py:44-58`.
- **Snippet copy được:**
  ```python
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
  ```
- **Khi nào cần dùng:** Cell margin quá nhỏ (Pandoc mặc định 0) làm bảng trông dồn cục. Triệu chứng: chữ sát viền, đọc khó. Cần nới top/bottom 80 dxa, left/right 40 dxa. So với `HW` Recipe 9 dùng 100/100/140/140 cho lý thuyết và 80/80/140/140 cho câu hỏi (Recipe 10), `DEMO` dùng số nhỏ hơn nhiều vì ưu tiên hiển thị data dày đặc.

### Recipe 19 — Viền Booktabs: top/bottom đen 1.5pt, insideH xám 0.5pt, các cạnh khác none

- **Phạm vi:** `DEMO`.
- **Nó làm gì:** Trong `<w:tblPr>`, tìm/ tạo `<w:tblBorders>`. Đặt `top` và `bottom` `val="single" sz="12" color="000000"` (1.5pt đen). Đặt `insideH` `val="single" sz="4" color="E5E7EB"` (0.5pt xám nhạt). Đặt `left`, `right`, `insideV` `val="none"`. Đây là style Booktabs — chỉ có 3 đường ngang, không có đường dọc.
- **Địa chỉ:** `quarto-demo/polish_docx.py:60-93`.
- **Snippet copy được:**
  ```python
  topB.set(w_tag('val'), 'single')
  topB.set(w_tag('sz'), '12') # 1.5 pt
  topB.set(w_tag('space'), '0')
  topB.set(w_tag('color'), '000000')
  # ... bottom tương tự
  insideHB.set(w_tag('val'), 'single')
  insideHB.set(w_tag('sz'), '4') # 0.5 pt
  insideHB.set(w_tag('space'), '0')
  insideHB.set(w_tag('color'), 'E5E7EB')
  # left, right, insideV = none
  ```
- **Khi nào cần dùng:** Khi bảng cần phong cách học thuật (kiểu LaTeX `booktabs` với 3 đường `\toprule`, `\midrule`, `\bottomrule`). Triệu chứng mong muốn: đường viền dọc biến mất, đường ngang chỉ còn trên/dưới và giữa các hàng tiêu đề. Màu `E5E7EB` (xám rất nhạt) cho phép đường phân cách hàng hiện diện nhẹ nhàng.
- **So sánh với `HW`:** `HW` Recipe 10 dùng viền `0D87D3` 1pt 4 cạnh + 0.5pt bên trong (khuôn câu hỏi khép kín); `DEMO` Recipe 19 dùng đen 1.5pt trên/dưới + xám 0.5pt insideH (Booktabs mở). Hai phong cách thị giác khác hẳn nhau.

### Recipe 20 — Phân bổ width cột theo 3 kịch bản (5 cột, 4 cột, còn lại chia đều)

- **Phạm vi:** `DEMO`.
- **Nó làm gì:** Dựa vào `num_cols`:
  - 5 cột → `["3000", "1500", "1500", "1400", "1670"]` (Mô hình, Tham số, Chính xác, F1-Score, Tốc độ — bảng kết quả Transformer).
  - 4 cột → `["2900", "2150", "1850", "2170"]` (Mô hình, Thời gian, VRAM, Thông lượng).
  - còn lại → `[str(int(9070 / num_cols))] * num_cols` (chia đều tổng width 9070).
  Sau đó set `<w:gridCol w:w="...">` cho từng cột theo index.
- **Địa chỉ:** `quarto-demo/polish_docx.py:96-106`.
- **Snippet copy được:**
  ```python
  if num_cols == 5:
      col_widths = ['3000', '1500', '1500', '1400', '1670']
  elif num_cols == 4:
      col_widths = ['2900', '2150', '1850', '2170']
  else:
      col_widths = [str(int(9070 / num_cols))] * num_cols
  for i, col in enumerate(cols):
      col.set(w_tag('w'), col_widths[i])
  ```
- **Khi nào cần dùng:** Hai kịch bản hardcode (5 và 4 cột) tương ứng 2 bảng cụ thể trong `quarto-demo/document.qmd` (xem `quarto-demo/document.qmd:96-100` bảng 5 cột hiệu năng Transformer, và `quarto-demo/document.qmd:113-118` bảng 4 cột VRAM/thông lượng). Mọi số cột khác rơi vào nhánh chia đều. Triệu chứng khi Quarto/Pandoc tự dàn width không đều: cột số bị quá hẹp, số liệu dài bị wrap. Cần can thiệp để cột số liệu dài hơn cột nhãn.
- **So sánh với `HW`:** `HW` không phân bổ width cột — nó để nguyên `<w:gridCol>` của Quarto và chỉ set `<w:tblW>` tổng (Recipe 7). Lý do: phiếu bài tập chỉ có bảng đáp án 10 cột đều nhau, không cần width riêng.

### Recipe 21 — Mọi hàng `cantSplit`, hàng tiêu đề thêm `tblHeader`

- **Phạm vi:** `DEMO`.
- **Nó làm gì:** Với từng `<w:tr>` trong bảng, tìm/ tạo `<w:trPr>`. Nếu chưa có `<w:cantSplit/>` thì thêm. Nếu là hàng đầu tiên (`is_first_row`) và chưa có `<w:tblHeader/>` thì thêm — đánh dấu hàng tiêu đề lặp lại khi bảng bị ngắt trang.
- **Địa chỉ:** `quarto-demo/polish_docx.py:109-117`.
- **Snippet copy được:**
  ```python
  is_first_row = True
  for tr in tbl.findall(w_tag('tr')):
      trPr = tr.find(w_tag('trPr'))
      if trPr is None:
          trPr = ET.SubElement(tr, w_tag('trPr'))
      if trPr.find(w_tag('cantSplit')) is None:
          ET.SubElement(trPr, w_tag('cantSplit'))
      if is_first_row and trPr.find(w_tag('tblHeader')) is None:
          ET.SubElement(trPr, w_tag('tblHeader'))
      ...
      is_first_row = False
  ```
- **Khi nào cần dùng:** Khi bảng dài hơn 1 trang. Triệu chứng mong muốn: hàng tiêu đề tự động in lại ở đầu mỗi trang mới (`tblHeader`); không hàng nào bị xé giữa trang (`cantSplit`). Tương tự Recipe 10 của `HW` (chỉ áp dụng `cantSplit`, không có `tblHeader` vì phiếu bài tập không cần lặp tiêu đề).


### Recipe 22 — Cell width khớp `col_widths`, hàng tiêu đề có nền xám rất nhạt `F9FAFB`

- **Phạm vi:** `DEMO`.
- **Nó làm gì:** Với từng `<w:tc>` trong từng hàng, đảm bảo có `<w:tcPr>` rồi `<w:tcW type="dxa" w="<col_widths[col_idx]>"/>` (chiều rộng cell khớp gridCol). Nếu là hàng đầu, thêm `<w:shd val="clear" color="auto" fill="F9FAFB"/>` (xám rất nhạt làm nền tiêu đề).
- **Địa chỉ:** `quarto-demo/polish_docx.py:119-137`.
- **Snippet copy được:**
  ```python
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
  ```
- **Khi nào cần dùng:** Khi Word render bảng, độ rộng mỗi cell lấy từ `<w:gridCol>` nhưng nếu `<w:tcW>` của cell không khớp, dễ sinh lệch. Script đồng bộ lại. Nền `F9FAFB` (Tailwind gray-50) phù hợp với `E5E7EB` (insideH) tạo cảm giác header nhẹ nhàng.

### Recipe 23 — Căn lề đoạn trong cell: cột 0 body trái, còn lại giữa; spacing 240/40/40; gỡ `ind`

- **Phạm vi:** `DEMO`.
- **Nó làm gì:** Với mỗi `<w:p>` trong cell, tìm/ tạo `<w:pPr>`. Đặt `<w:jc val="left" if (col_idx == 0 and not is_first_row) else "center"/>`. Đặt `<w:spacing line="240" lineRule="auto" before="40" after="40"/>`. Nếu có `<w:ind>` thì xóa.
- **Địa chỉ:** `quarto-demo/polish_docx.py:139-159`.
- **Snippet copy được:**
  ```python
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
  ```
- **Khi nào cần dùng:** Khi cột đầu tiên của bảng data chứa tên mô hình (chuỗi dài, nhiều chữ) thì căn trái dễ đọc; các cột số liệu thì căn giữa để số thẳng hàng dọc. Hàng tiêu đề cũng căn giữa (vì `is_first_row` mặc định `True`). Gỡ `<w:ind>` để xóa thụt đầu dòng 1.27 cm mặc định của Quarto/Pandoc.
- **So sánh với `HW`:** `HW` Recipe 4 dùng line 260 (1.3 lines) cho mọi đoạn body; `DEMO` Recipe 23 dùng 240 (1.0 line) cho cell. Cùng có cơ chế gỡ indent nếu có.

### Recipe 24 — Run trong cell: Times New Roman 10pt (`sz=20`), đen, hàng tiêu đề bold

- **Phạm vi:** `DEMO`.
- **Nó làm gì:** Với từng `<w:r>` trong cell, tìm/ tạo `<w:rPr>`. Set `<w:rFonts ascii="Times New Roman" hAnsi="Times New Roman" cs="Times New Roman"/>`. Set `<w:sz val="20"/>` và `<w:szCs val="20"/>` (cả complex script size, 10pt). Set `<w:color val="000000"/>`. Nếu là hàng tiêu đề (`is_first_row`) thì thêm `<w:b/>` nếu chưa có.
- **Địa chỉ:** `quarto-demo/polish_docx.py:162-191`.
- **Snippet copy được:**
  ```python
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
  ```
- **Khi nào cần dùng:** Khi Quarto/Pandoc dùng font mặc định Calibri, cần ép về Times New Roman 10pt đen cho cả bảng. Hàng tiêu đề thêm bold. Lưu ý: `cs` (complex script) cũng phải set, vì chữ Arabic/Hebrew nếu có sẽ dùng size này. Màu `000000` ghi đè mọi màu khác (kể cả hyperlink xanh).
- **So sánh với `HW`:** `HW` Recipe 5, 6 dùng Palatino Linotype; `DEMO` Recipe 24 dùng Times New Roman. Hai phong cách thẩm mỹ khác nhau cho hai loại tài liệu (sư phạm vs học thuật).

### Recipe 25 — Đóng gói lại docx: extract ra `/tmp/polish_docx_tmp6`, sửa, nén lại bằng `ZIP_DEFLATED`

- **Phạm vi:** `DEMO` (và `HW` có biến thể).
- **Nó làm gì:** Tạo (hoặc xóa+tạo) thư mục `/tmp/polish_docx_tmp6`. Mở file docx đầu vào bằng `zipfile.ZipFile(path, 'r')`, `extractall` vào thư mục tạm. Gọi `polish_document_xml` (đã thao tác `word/document.xml`). Mở file docx đầu ra bằng `zipfile.ZipFile(path, 'w', zipfile.ZIP_DEFLATED)`, `os.walk` thư mục tạm, `zf.write` từng file với `rel_path`. Cuối cùng `shutil.rmtree` thư mục tạm. In `"Polished {docx_path} to publication quality!"`.
- **Địa chỉ:** `quarto-demo/polish_docx.py:196-221`.
- **Snippet copy được:**
  ```python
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
  ```
- **Khi nào cần dùng:** Quy trình chuẩn để sửa OpenXML bên trong file docx: giải nén → sửa XML → nén lại. `ZIP_DEFLATED` nén mọi entry; `os.walk` đảm bảo giữ đúng cấu trúc thư mục. Tên thư mục tạm `/tmp/polish_docx_tmp6` hardcode — chạy 2 phiên bản đồng thời sẽ xung đột.
- **So sánh với `HW`:** Cùng quy trình, khác tên thư mục tạm:
  - `HW`: `/tmp/polish_{os.path.basename(docx_path).replace('.docx', '')}` (xem `quarto-homework/polish_homework_docx.py:783`).
  - `DEMO`: `/tmp/polish_docx_tmp6` (xem `quarto-demo/polish_docx.py:197`).
  Biến thể `HW` tốt hơn vì tên riêng theo file đầu vào, cho phép chạy song song.


---

## Phần 2 — Cạm bẫy đọc được từ code

Mỗi mục là một rủi ro thật có bằng chứng trong code. `file:dòng` chỉ chính xác nơi phát sinh hoặc nơi có comment/dấu hiệu.

### 2.1 Vì sao ghi lại nguyên văn header/footer XML thay vì patch tại chỗ

Bằng chứng:
- `quarto-homework/polish_homework_docx.py:30-182` chứa toàn bộ chuỗi XML `build_pristine_header_xml` — không phải patch từ header cũ, mà tạo mới hoàn toàn với namespace đầy đủ (`w:`, `r:`, `wp:`, `a:`, `pic:`).
- `quarto-homework/polish_homework_docx.py:185-286` tương tự cho footer.
- File này được ghi đè vào `word/header1.xml` tại `quarto-homework/polish_homework_docx.py:736-737` và `word/footer1.xml` tại `quarto-homework/polish_homework_docx.py:740-741` — nghĩa là **Quarto/Pandoc không giữ header1.xml trong output** (vì trong YAML của `quarto-homework/homework.qmd:2-6` không có cấu hình header), nên cách duy nhất là viết mới.
- Hàm `polish_homework_xml` (`quarto-homework/polish_homework_docx.py:399`) chỉ thao tác `word/document.xml`, không đụng header/footer. Nếu cố patch tại chỗ, sẽ phải đoán cấu trúc Quarto không sinh ra (vì YAML của `homework.qmd:2-6` không có cấu hình header), dẫn đến lỗi `FileNotFoundError` khi mở zip.

### 2.2 Khai báo namespace — chỗ nào dễ mất namespace

Bằng chứng:
- `HW` khai báo 5 namespace: `w`, `r`, `wp`, `a`, `pic` (xem `quarto-homework/polish_homework_docx.py:8-14`) + 2 namespace package `REL_NS`, `CT_NS` (xem `quarto-homework/polish_homework_docx.py:10-11`). `ET.register_namespace` được gọi cho cả 5 + namespace rỗng cho `CT_NS` (xem `quarto-homework/polish_homework_docx.py:16-21`).
- **`DEMO` chỉ khai báo 1 namespace** — `w` (xem `quarto-demo/polish_docx.py:6-7`). Không khai báo `r`, `wp`, `a`, `pic` vì script này không thao tác drawing/picture. Nếu copy code từ `HW` sang `DEMO` mà không thêm `register_namespace` thì Word sẽ từ chối file.
- Trong `HW`, helper `w_tag` (xem `quarto-homework/polish_homework_docx.py:23-24`) và `r_tag` (xem `quarto-homework/polish_homework_docx.py:26-27`) được dùng xuyên suốt để tránh sai namespace. **Mọi lệnh `ET.SubElement` phải wrap tag bằng helper này** — nếu quên và truyền chuỗi thô (ví dụ `'tblPr'` thay vì `w_tag('tblPr')`), namespace sẽ là rỗng và Word không nhận diện được element.
- Trong `HW`, cờ `xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"` được khai báo trên `<w:hdr>` (xem `quarto-homework/polish_homework_docx.py:32`) để các thuộc tính `r:embed="rId1"` hoạt động. Thiếu khai báo này thì chỉ namespace `w` hoạt động, mọi tham chiếu ảnh sẽ vô hiệu.

### 2.3 `[Content_Types].xml` — khi nào phải thêm `Default`/`Override`

Bằng chứng:
- `HW` thêm `<Override>` cho `header1.xml` và `footer1.xml` (xem `quarto-homework/polish_homework_docx.py:778`). Không thêm `<Default>` vì `png` đã có sẵn `Default Extension="png" ContentType="image/png"` trong file do Quarto tạo.
- Script kiểm tra `'/word/header1.xml' not in content` (xem `quarto-homework/polish_homework_docx.py:777`) — dùng chuỗi literal. Nếu Quarto đổi cách ghi path (ví dụ thêm `./` đầu, hoặc dùng path tương đối khác), cờ idempotent này sẽ đánh giả và ghi trùng `<Override>`, Word sẽ báo "duplicate content type".
- Không có cơ chế thêm `<Default>` cho extension mới (ví dụ `.svg`, `.webp`); nếu file mẫu `aaa.docx` chứa ảnh định dạng lạ, Content_Types sẽ thiếu và Word từ chối.

### 2.4 Relationship id (`rId`) — cách sinh id mới, cách tránh trùng

Bằng chứng:
- `HW` dùng id cố định `rIdHeader1` và `rIdFooter1` trong cả `sectPr` (xem `quarto-homework/polish_homework_docx.py:411, 416`) và `document.xml.rels` (xem `quarto-homework/polish_homework_docx.py:767`). Đây là id cứng, không sinh tự động. Nếu Quarto/Pandoc đã dùng `rIdHeader1` cho mục đích khác, sẽ xung đột.
- `HW` cũng dùng `rId1`, `rId2` trong `header1.xml.rels` (xem `quarto-homework/polish_homework_docx.py:749-750`) và `rId1` trong `footer1.xml.rels` (xem `quarto-homework/polish_homework_docx.py:757`). Đây là id **nội bộ phạm vi part** — không xung đột với `rIdHeader1` ở cấp document, nhưng trùng `rId1` giữa header và footer là chấp nhận được vì 2 file rels là 2 phạm vi khác nhau.
- Cờ idempotent `'rIdHeader1' not in content` (xem `quarto-homework/polish_homework_docx.py:766`) bảo vệ khỏi ghi trùng khi chạy script 2 lần. **Không có cờ tương tự cho `rId1`/`rId2` trong file rels của header/footer** — nếu chạy 2 lần mà phần trước không cleanup đúng, sẽ ghi đè vào file đã có (overwrite nguyên) nên an toàn.
- **`DEMO` không đụng relationship** vì không thêm part mới. Nếu cần thêm, phải tự thiết kế cơ chế sinh id mới.

### 2.5 Nhúng media vào `word/media/` và nối vào `document.xml.rels`

Bằng chứng:
- `HW` chỉ copy media từ file mẫu `aaa.docx` (xem `quarto-homework/polish_homework_docx.py:725-731`), không nhúng media mới. Cú pháp `name.startswith('word/media/image12') or name.startswith('word/media/image1')` chỉ bắt 2 prefix cụ thể — bỏ sót `image2*`, `image3*`, …, `image11*`, `image13*`, `image14*`, `image15*` (xem `quarto-homework/polish_homework_docx.py:727`).
- File mẫu `aaa.docx` phải chứa đúng `image126.png`, `image127.png`, `image129.png` (xem `quarto-homework/polish_homework_docx.py:749-750, 757`). Nếu file mẫu được tái sinh và đổi tên (ví dụ `image1.png` → `image200.png` do Quarto render mới), header/footer sẽ mất ảnh.
- Media KHÔNG được nối vào `word/_rels/document.xml.rels`. Chỉ nối vào `word/_rels/header1.xml.rels` và `word/_rels/footer1.xml.rels`. Đây là cách đúng của OpenXML — relationship của ảnh thuộc về part nào tham chiếu nó. Nếu copy nhầm vào document.xml.rels thì vẫn Word vẫn mở được nhưng cấu trúc kém chuẩn.

### 2.6 Thứ tự bắt buộc của thẻ con trong `w:pPr` / `w:rPr` / `w:tblPr`

Bằng chứng:
- `HW` xây `<w:pPr>` bằng `ET.SubElement` thẳng vào pPr (xem `quarto-homework/polish_homework_docx.py:336, 377, 433-434, 452-454`). Thứ tự SubElement quyết định thứ tự XML output. Schema yêu cầu: `pStyle` → `keepNext` → `keepLines` → `pageBreakBefore` → `spacing` → `ind` → `jc` → … (theo W3C OOXML). `HW` đặt `jc` trước `spacing` ở nhiều chỗ (ví dụ `quarto-homework/polish_homework_docx.py:337-339` với thứ tự `jc` → `spacing`). Word vẫn chấp nhận vì hầu hết trình đọc lenient, nhưng trình validate chặt sẽ báo lỗi.
- `HW` trong hàm `make_answer_table_xml` (xem `quarto-homework/polish_homework_docx.py:289-310`) đặt thứ tự: `tblStyle` → `tblW` → `jc` → `tblBorders` → `tblGrid` (trên `tbl` chứ không phải `tblPr`). Schema yêu cầu `tblPr` đi trước `tblGrid`. Code đặt `tblPr` đầu tiên (`quarto-homework/polish_homework_docx.py:290`), sau đó mới `tblGrid` (`quarto-homework/polish_homework_docx.py:307`) — đúng schema.
- Trong `<w:rPr>`, `HW` Recipe 5 đặt `color` → `b` → `sz` → `rFonts` (xem `quarto-homework/polish_homework_docx.py:458-465`). Schema yêu cầu: `rStyle` → `rFonts` → `b` → … → `color` → `sz` → … → `lang`. Thứ tự `color` trước `rFonts` sai schema — Word vẫn chấp nhận nhưng validator OpenXML SDK strict sẽ cảnh báo.

### 2.7 Cách đóng gói lại zip

Bằng chứng:
- Cả `HW` (xem `quarto-homework/polish_homework_docx.py:801-806`) và `DEMO` (xem `quarto-demo/polish_docx.py:213-218`) dùng `zipfile.ZIP_DEFLATED` cho mọi entry. **Không có entry nào dùng `ZIP_STORED`** (kể cả `[Content_Types].xml` và `_rels/*.rels`). OpenXML yêu cầu `[Content_Types].xml` đôi khi được nén, nhưng docx nói chung đều OK với deflate.
- Cả hai script đều dùng `os.walk` để lấy danh sách file, sau đó `os.path.relpath` để tính path tương đối. Path trong zip dùng `/` (POSIX) — Windows build sẽ tạo path `\` gây lỗi. Hiện tại cả hai script chạy trên Linux nên OK.
- Không có cơ chế đảm bảo `[Content_Types].xml` được ghi **đầu tiên** trong zip. OpenXML không yêu cầu thứ tự entry, nhưng một số tool so sánh (vd: `git diff` binary) thấy khó khăn khi entry này ở vị trí khác nhau giữa hai bản build.
- **`HW` không có `mimetype` entry** trong khi đó EPUB yêu cầu — không phải lỗi vì docx không cần `mimetype` (chỉ ODF/EPUB cần). Nhưng nếu copy pattern này sang EPUB sẽ sai.
- `HW` xóa thư mục tạm bằng `shutil.rmtree(temp_dir)` ở cuối hàm `polish_homework_docx_file` (xem `quarto-homework/polish_homework_docx.py:808`). Nếu hàm ném exception giữa chừng, thư mục tạm **sẽ không bị xóa**. Chạy nhiều lần sẽ tích lũy `/tmp/polish_<name>/` rác.
- `DEMO` xóa tương tự (xem `quarto-demo/polish_docx.py:220`). Cùng rủi ro.

### 2.8 Vòng lặp / regex phụ thuộc chuỗi literal dễ vỡ

Bằng chứng:
- `HW` Recipe 5, 6 dựa vào `startswith` với chuỗi literal (xem `quarto-homework/polish_homework_docx.py:445-447, 468`). Nếu Quarto render thay `"1. Nhân, chia"` bằng `"Nhân, chia (1)"` hoặc thêm bullet `"* "` đầu dòng, heuristic gãy.
- `HW` Recipe 8 dùng `"Câu "` và `"Bài "` làm marker (xem `quarto-homework/polish_homework_docx.py:514, 580`). Nếu bài tập dùng `"Câu hỏi "` (có từ "hỏi") thay vì `"Câu "`, Recipe 10 sẽ bỏ sót.
- `HW` Recipe 9 dùng `"Lũy thừa bậc"`, `"thừa số x"`, `"Nhân hai lũy thừa"`, `"Lũy thừa của một tích"` (xem `quarto-homework/polish_homework_docx.py:527-529`). Đây là bài tập tuần 3 về lũy thừa. Bài tập tuần khác sẽ dùng chuỗi khác — script không có cấu hình ngoài, phải sửa code.
- `HW` Recipe 15 cờ idempotent `'/word/header1.xml' not in content` (xem `quarto-homework/polish_homework_docx.py:777`) dùng chuỗi literal. Nếu Quarto ghi `<Override PartName="word/header1.xml">` (không có `/` đầu), cờ đánh giả.
- `HW` Recipe 14 cờ `'rIdHeader1' not in content` (xem `quarto-homework/polish_homework_docx.py:766`) cũng tương tự — nếu Quarto/Pandoc thay đổi convention id (vd: thêm namespace prefix), cờ vô hiệu.
- `HW` Recipe 1-3 dùng `<w:fldSimple w:instr="PAGE">` với text bên trong là `"1"` (xem `quarto-homework/polish_homework_docx.py:138-147`). Word sẽ tự thay bằng số trang thật khi mở, nhưng nếu chạy validator OpenXML SDK strict, content text placeholder sẽ bị cảnh báo vì field `<w:fldSimple>` theo spec chỉ dùng `<w:r>` con để trình bày fallback, không phải nội dung thật.
- `DEMO` Recipe 20 hardcode `col_widths` cho 5 cột và 4 cột (xem `quarto-demo/polish_docx.py:97-101`). Bất kỳ bảng nào khác 5/4 cột sẽ rơi vào `else` chia đều — không tinh chỉnh cho từng bảng.


---

## Phần 3 — Đơn vị đo & hằng số OpenXML

Mọi hằng số đơn vị xuất hiện trong hai script, kèm công thức đổi và `file:dòng` nơi dùng. Lưu ý: OpenXML dùng 2 hệ đơn vị chính — EMU cho drawing (`wp:extent`, `a:ext`, `a:off`) và twips/dxa cho văn bản (`w:w` trên `pgMar`, `tblW`, `gridCol`, `tcW`, `tcMar`, `pgMar`). `w:sz` dùng half-point (nửa pt).

### 3.1 Twips (dxa) — đơn vị chính của kích thước văn bản

- **Định nghĩa:** 1 twip = 1/20 point = 1/1440 inch.
- **Công thức đổi:** twips = cm × 567; twips = inch × 1440; twips = pt × 20.
- **Hằng số xuất hiện:**
  - 1134 dxa = 2.0 cm (lề trang). Dùng trong Recipe 3: `quarto-homework/polish_homework_docx.py:422-425` (`pgMar top/bottom/left/right`).
  - 403 dxa = 0.71 cm (offset header/footer). Dùng trong Recipe 3: `quarto-homework/polish_homework_docx.py:426-427` (`pgMar header/footer`).
  - 9600 dxa ≈ 16.93 cm (width bảng HW, lề đều 2cm). Dùng trong Recipe 7, 8, header/footer: `quarto-homework/polish_homework_docx.py:39, 49, 194, 294, 509`.
  - 960 dxa (10 cột đáp án đều nhau = 9600/10). Dùng trong Recipe 8: `quarto-homework/polish_homework_docx.py:310, 323, 364`.
  - 6800 / 2800 dxa (2 cột header). Dùng trong Recipe 1: `quarto-homework/polish_homework_docx.py:51-52, 60, 114`.
  - 6000 / 3600 dxa (2 cột footer). Dùng trong Recipe 2: `quarto-homework/polish_homework_docx.py:206-207, 215, 241`.
  - 9070 dxa = 16.0 cm (width bảng DEMO, lề trái 3cm). Dùng trong Recipe 17, 20: `quarto-demo/polish_docx.py:40, 103`.
  - 9070/5 = 1814 (chia đều 5 cột), `int(9070/num_cols)` (chia đều n cột). Dùng trong Recipe 20: `quarto-demo/polish_docx.py:103`.
  - 3000/1500/1500/1400/1670 dxa (5 cột bảng Transformer). Dùng trong Recipe 20: `quarto-demo/polish_docx.py:98`.
  - 2900/2150/1850/2170 dxa (4 cột bảng VRAM). Dùng trong Recipe 20: `quarto-demo/polish_docx.py:101`.
  - 80 dxa (cellMar top/bottom DEMO). Dùng trong Recipe 18: `quarto-demo/polish_docx.py:51`.
  - 40 dxa (cellMar left/right DEMO). Dùng trong Recipe 18: `quarto-demo/polish_docx.py:57`.
  - 100 dxa (cellMar top/bottom HW đáp án/lý thuyết). Dùng trong Recipe 8, 9: `quarto-homework/polish_homework_docx.py:330, 371, 571`.
  - 50 dxa (cellMar left/right HW đáp án). Dùng trong Recipe 8: `quarto-homework/polish_homework_docx.py:330, 371`.
  - 140 dxa (cellMar left/right HW câu hỏi/lý thuyết). Dùng trong Recipe 9, 10: `quarto-homework/polish_homework_docx.py:571, 624`.
  - 80 dxa (cellMar top/bottom HW câu hỏi). Dùng trong Recipe 10: `quarto-homework/polish_homework_docx.py:624`.
  - 40 dxa (cellMar tcMar footer ô phải). Dùng trong Recipe 2: `quarto-homework/polish_homework_docx.py:64, 118, 218, 244`.
  - 60 dxa (cellMar tcMar footer ô trái top). Dùng trong Recipe 2: `quarto-homework/polish_homework_docx.py:218, 244`.
  - 260 dxa (line spacing HW = 1.3 lines × 200). Dùng trong Recipe 4: `quarto-homework/polish_homework_docx.py:439`.
  - 240 dxa (line spacing DEMO = 1.0 line × 240). Dùng trong Recipe 23: `quarto-demo/polish_docx.py:152`.
  - 120 dxa (before red heading HW). Dùng trong Recipe 5: `quarto-homework/polish_homework_docx.py:449`.
  - 50 dxa (after red heading HW). Dùng trong Recipe 5: `quarto-homework/polish_homework_docx.py:450`.
  - 80/40 dxa (before/after green heading HW). Dùng trong Recipe 6: `quarto-homework/polish_homework_docx.py:470-471`.
  - 30/30 dxa (before/after câu hỏi header). Dùng trong Recipe 10: `quarto-homework/polish_homework_docx.py:663-664`.
  - 20/20 dxa (before/after cell đáp án). Dùng trong Recipe 8: `quarto-homework/polish_homework_docx.py:340-341, 381-382`.
  - 40/40 dxa (before/after cell DEMO). Dùng trong Recipe 23: `quarto-demo/polish_docx.py:154-155`.

### 3.2 EMU (English Metric Units) — đơn vị của drawing

- **Định nghĩa:** 1 EMU = 1/914400 inch = 1/360000 cm = 1/360 mm.
- **Công thức đổi:** EMU = cm × 360000; EMU = inch × 914400; EMU = pt × 12700.
- **Hằng số xuất hiện:**
  - 450000 × 225000 EMU = 1.25 × 0.625 cm (icon sách header). Dùng trong Recipe 1: `quarto-homework/polish_homework_docx.py:77, 92`.
  - 1000000 × 200000 EMU = 2.78 × 0.56 cm (dải sọc header phải). Dùng trong Recipe 1: `quarto-homework/polish_homework_docx.py:154, 169`.
  - 1000000 × 150000 EMU = 2.78 × 0.42 cm (dải sọc footer). Dùng trong Recipe 2: `quarto-homework/polish_homework_docx.py:258, 273`.
- **Lưu ý:** Tất cả cặp `<wp:extent>` và `<a:ext>` (xfrm) phải giống nhau — nếu lệch, Word sẽ scale ảnh méo.

### 3.3 Half-point — đơn vị của `w:sz` và `w:szCs`

- **Định nghĩa:** `w:sz` value = pt × 2. `w:sz="24"` = 12pt.
- **Công thức đổi:** pt = w:sz / 2; w:sz = pt × 2.
- **Hằng số xuất hiện:**
  - `sz=20` (10pt body DEMO). Dùng trong Recipe 24: `quarto-demo/polish_docx.py:177, 181`.
  - `sz=21` (10.5pt tiêu đề "PHIẾU BÀI TẬP"). Dùng trong Recipe 1: `quarto-homework/polish_homework_docx.py:106`.
  - `sz=20` (10pt "Trang X"). Dùng trong Recipe 1: `quarto-homework/polish_homework_docx.py:133, 143`.
  - `sz=18` (9pt footer title). Dùng trong Recipe 2: `quarto-homework/polish_homework_docx.py:233`.
  - `sz=24` (12pt body đáp án; green heading). Dùng trong Recipe 6, 8: `quarto-homework/polish_homework_docx.py:349, 390, 486`.
  - `sz=25` (12.5pt red heading; header câu hỏi). Dùng trong Recipe 5, 10: `quarto-homework/polish_homework_docx.py:465, 683`.
- **`w:szCs` chỉ dùng trong `DEMO`** tại `quarto-demo/polish_docx.py:178-181`. Đây là size cho complex script (Arabic/Hebrew). Phải set song song với `w:sz` nếu tài liệu có chữ complex.

### 3.4 Border size `w:sz` (đơn vị khác với font size!)

- **Định nghĩa:** `w:sz` trong `<w:tblBorders>` đo bằng 1/8 point. `w:sz="8"` = 1pt. `w:sz="12"` = 1.5pt. `w:sz="4"` = 0.5pt.
- **Công thức đổi:** pt = w:sz / 8; w:sz = pt × 8.
- **Hằng số xuất hiện:**
  - `sz=6` (0.75pt — đường gạch chân header/footer HW). Dùng trong Recipe 1, 2: `quarto-homework/polish_homework_docx.py:44, 197`.
  - `sz=4` (0.5pt — insideH HW câu hỏi; insideH DEMO Booktabs). Dùng trong Recipe 10, 19: `quarto-homework/polish_homework_docx.py:603`, `quarto-demo/polish_docx.py:85`.
  - `sz=8` (1pt — viền ngoài bảng đáp án HW; viền ngoài câu hỏi HW). Dùng trong Recipe 8, 10: `quarto-homework/polish_homework_docx.py:303, 594`.
  - `sz=12` (1.5pt — viền cyan lý thuyết HW; viền top/bottom DEMO Booktabs). Dùng trong Recipe 9, 19: `quarto-homework/polish_homework_docx.py:548`, `quarto-demo/polish_docx.py:69, 77`.
- **Cảnh báo:** Cùng tên `w:sz` nhưng 2 nghĩa khác nhau — trong `<w:rPr>` là half-point (font), trong `<w:tblBorders>` là 1/8 point (border). Dễ nhầm khi copy code.

### 3.5 Màu sắc (hex RGB không có `#`)

- **Định nghĩa:** `w:val` trong `<w:color>`, `<w:shd>`, `<w:tblBorders>` nhận hex RGB 6 ký tự, KHÔNG có `#` ở đầu.
- **Bảng màu xuất hiện:**
  - `0000CC` — xanh dương đậm (header text HW). Dùng trong Recipe 1: `quarto-homework/polish_homework_docx.py:44, 105, 132, 142, 197`.
  - `666666` — xám trung (footer title HW). Dùng trong Recipe 2: `quarto-homework/polish_homework_docx.py:232`.
  - `00B0F0` — cyan (viền lý thuyết HW). Dùng trong Recipe 9: `quarto-homework/polish_homework_docx.py:549`.
  - `0D87D3` — xanh dương (viền + header bảng câu hỏi HW). Dùng trong Recipe 8, 10: `quarto-homework/polish_homework_docx.py:305, 583, 596, 604`.
  - `FFFFFF` — trắng (chữ trên nền xanh, nền cell). Dùng trong Recipe 8, 9, 10: `quarto-homework/polish_homework_docx.py:346, 567, 636, 675`.
  - `E0F2FE` — xanh nhạt (nền hàng đáp án HW). Dùng trong Recipe 8: `quarto-homework/polish_homework_docx.py:369`.
  - `008000` — xanh lá (subsection HW). Dùng trong Recipe 6: `quarto-homework/polish_homework_docx.py:480`.
  - `FF0000` — đỏ (heading HW). Dùng trong Recipe 5: `quarto-homework/polish_homework_docx.py:459`.
  - `FFFF00` — vàng (chữ header câu hỏi HW). Dùng trong Recipe 10: `quarto-homework/polish_homework_docx.py:584, 675`.
  - `000000` — đen tuyệt đối (viền Booktabs DEMO; chữ body DEMO). Dùng trong Recipe 19, 24: `quarto-demo/polish_docx.py:71, 79, 186`.
  - `E5E7EB` — xám rất nhạt (insideH Booktabs DEMO). Dùng trong Recipe 19: `quarto-demo/polish_docx.py:87`.
  - `F9FAFB` — xám còn nhạt hơn (nền header DEMO). Dùng trong Recipe 22: `quarto-demo/polish_docx.py:137`.
  - `auto` — giá trị đặc biệt cho `w:color` của `<w:shd>` (xem `quarto-homework/polish_homework_docx.py:327, 368, 567, 636`, `quarto-demo/polish_docx.py:136`).
- **Lưu ý:** Nếu ghi nhầm `0000cc` thường (chữ thường) thì vẫn hợp lệ XML, nhưng một số phiên bản Word không nhận ra màu. Code trong hai script đều dùng chữ hoa.

### 3.6 pct (percent) — đơn vị không xuất hiện trong hai script

- **Không tìm thấy bằng chứng** trong cả hai script về việc dùng `w:type="pct"` hoặc thuộc tính phần trăm. Mọi width/spacing đều dùng `dxa` (twips). Không có `w:val="5000"` kiểu phần trăm.

### 3.7 Bảng tổng hợp nhanh

| Đơn vị | Ký hiệu OpenXML | Hệ số đổi sang cm | Hệ số đổi sang pt | Hệ số đổi sang inch |
|---|---|---|---|---|
| Twips (dxa) | `w:w`, `w:line`, `w:space`, `w:before`, `w:after` | ÷567 | ÷20 | ÷1440 |
| EMU | `cx`, `cy`, `x`, `y`, `cx`, `cy` của drawing | ÷360000 | ÷12700 | ÷914400 |
| Half-point (font) | `w:sz` trong `<w:rPr>` | ×0.0353 (pt×0.0353) | ÷2 | ÷72 |
| Border 1/8-pt | `w:sz` trong `<w:tblBorders>` | ×0.0353 (pt×0.0353) | ÷8 | ÷576 |
| Line height (lineRule=auto) | `w:line` | — | (1 line = 240 twips khi auto) | — |


---

## Phụ lục — Checklist phủ hàm

Để chứng minh không sót recipe nào. Liệt kê tất cả hàm định nghĩa trong cả hai script + recipe tương ứng (một hàm chứa nhiều recipe khi nó có nhiều khối xử lý XML độc lập, ví dụ `polish_homework_xml` chứa 9 khối → 9 recipe).

### A. `quarto-homework/polish_homework_docx.py` (814 dòng)

| # | Hàm | Dòng định nghĩa | Recipe phụ trách |
|---|---|---|---|
| 1 | `w_tag(tag)` | 23-24 | (helper, không phải recipe) |
| 2 | `r_tag(tag)` | 26-27 | (helper, không phải recipe) |
| 3 | `build_pristine_header_xml()` | 29-182 | Recipe 1 |
| 4 | `build_pristine_footer_xml(sheet_title)` | 184-286 | Recipe 2 |
| 5 | `make_answer_table_xml(answers)` | 288-397 | Recipe 8 (một phần: sinh bảng mới) |
| 6 | `polish_homework_xml(xml_content, default_answers)` | 399-721 | Recipe 3, 4, 5, 6, 7, 8, 9, 10, 11 (9 khối trong 1 hàm) |
| 7 | `inject_header_and_footer(temp_dir, sample_docx, sheet_title)` | 723-780 | Recipe 12, 13, 14, 15 |
| 8 | `polish_homework_docx_file(docx_path, sample_docx, sheet_title)` | 782-809 | Recipe 25 (biến thể HW) |
| 9 | (khối `if __name__ == "__main__"`) | 811-814 | (entry point CLI) |

Tổng `HW`: 8 hàm + 1 khối main, mapping sang 15 recipe HW độc lập (1-15) + 1 biến thể của Recipe 25 (đóng gói lại zip) = 16 mục recipe HW trong catalog.

### B. `quarto-demo/polish_docx.py` (224 dòng)

| # | Hàm | Dòng định nghĩa | Recipe phụ trách |
|---|---|---|---|
| 1 | `w_tag(tag)` | 9-10 | (helper, không phải recipe) |
| 2 | `polish_document_xml(xml_content)` | 12-194 | Recipe 16, 17, 18, 19, 20, 21, 22, 23, 24 (9 khối trong 1 hàm) |
| 3 | `polish_docx_file(docx_path)` | 196-221 | Recipe 25 |
| 4 | (khối `if __name__ == "__main__"`) | 223-224 | (entry point CLI) |

Tổng `DEMO`: 3 hàm + 1 khối main, mapping sang 10 recipe (16, 17, 18, 19, 20, 21, 22, 23, 24, 25) — 10 mục recipe DEMO trong catalog.

### C. Tổng kết

- **Tổng số recipe trong catalog:** 25 (≥ 10 tối thiểu, ≥ 14 mục tiêu).
- **Recipe `HW` độc lập:** 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15 + biến thể Recipe 25 (15 mục).
- **Recipe `DEMO` độc lập:** 16, 17, 18, 19, 20, 21, 22, 23, 24, 25 (10 mục).
- **Cùng hiệu ứng nhưng cách khác:** Recipe 7 vs 17 (căn giữa + width); Recipe 4 vs 23 (line spacing); Recipe 23 vs (HW không có, bỏ qua). Đã nêu rõ trong từng recipe.
- **Mọi hàm đều có ít nhất 1 recipe phụ trách** — không có hàm nào bị bỏ sót.

