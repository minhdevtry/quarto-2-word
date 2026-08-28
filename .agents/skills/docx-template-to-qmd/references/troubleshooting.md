# Hướng Dẫn Khắc Phục Lỗi Lệch Thị Giác (Visual Troubleshooting)

Tài liệu tham khảo chuyên sâu về các lỗi thường gặp trong vòng lặp so sánh ảnh trang và hướng xử lý.

---

## 1. Lệch Số Trang Giữa Mẫu Và Thành Phẩm

### Triệu chứng
`report.md` cảnh báo: `Page Count Match: False` (ví dụ Mẫu có 10 trang, Thành phẩm chỉ có 8 trang hoặc phình ra 12 trang).

### Nguyên nhân & Cách khắc phục
1. **Dãn dòng văn bản quá rộng hoặc quá hẹp**:
   - Kiểm tra `line` trong `<w:spacing>`. Nếu văn bản dài bị tràn trang, giảm `line` từ `260` (1.3 lines) xuống `240` (1.0 line) hoặc giảm `before`/`after` của các đoạn văn.
2. **Padding ô bảng quá lớn (`tblCellMar`)**:
   - Nếu bảng chiếm quá nhiều chiều cao, giảm `top`/`bottom` cell margin xuống `60` hoặc `40` dxa.
3. **Hình ảnh quá lớn đẩy nội dung sang trang mới**:
   - Kiểm tra `{width="..."}` của ảnh trong `.qmd`, điều chỉnh tỷ lệ inch phù hợp (ví dụ giảm từ `2.0in` xuống `1.5in`).
4. **Thiếu hoặc thừa ngắt trang (`pageBreakBefore` / `w:br`)**:
   - Kiểm tra các tiêu đề có bị gán nhầm thuộc tính ngắt trang bắt buộc không.

---

## 2. Tiêu Đề Bài Bị Xé Đôi Khỏi Nội Dung Hoặc Bảng Bị Cắt Ngang

### Triệu chứng
Ảnh `side-*.png` cho thấy tiêu đề câu hỏi nằm ở đáy trang trước trong khi đáp án nhảy sang trang sau; hoặc bảng trắc nghiệm bị cắt đôi một nửa ở trang 1 và một nửa ở trang 2.

### Giải pháp can thiệp OpenXML
1. **Giữ tiêu đề liền kề nội dung (`keepNext`)**:
   Chèn thẻ `<w:keepNext/>` vào `<w:pPr>` của các đoạn tiêu đề mục hoặc dòng câu hỏi:
   ```python
   pPr = p.find(w_tag('pPr'))
   if pPr.find(w_tag('keepNext')) is None:
       pPr.insert(0, ET.Element(w_tag('keepNext')))
   ```
2. **Chống gãy hàng bảng (`cantSplit`)**:
   Duyệt qua tất cả `<w:tr>` trong bảng và chèn `<w:cantSplit/>`:
   ```python
   trPr = tr.find(w_tag('trPr'))
   if trPr.find(w_tag('cantSplit')) is None:
       trPr.append(ET.Element(w_tag('cantSplit')))
   ```
3. **Lặp lại tiêu đề bảng khi tràn trang (`tblHeader`)**:
   Chèn `<w:tblHeader/>` vào hàng 0 của bảng dữ liệu dài.

---

## 3. Lỗi Namespace & Corrupted Word Document

### Triệu chứng
Mở file `.docx` bị Microsoft Word hoặc LibreOffice báo lỗi "Unreadable content" hoặc mất định dạng sau khi chạy polish script.

### Danh sách kiểm tra an toàn
1. **Đã đăng ký đầy đủ namespaces ở đầu script chưa?**
   ```python
   ET.register_namespace('w', 'http://schemas.openxmlformats.org/wordprocessingml/2006/main')
   ET.register_namespace('r', 'http://schemas.openxmlformats.org/officeDocument/2006/relationships')
   ET.register_namespace('wp', 'http://schemas.openxmlformats.org/wordprocessingml/2006/wordprocessingDrawing')
   ET.register_namespace('a', 'http://schemas.openxmlformats.org/drawingml/2006/main')
   ET.register_namespace('pic', 'http://schemas.openxmlformats.org/drawingml/2006/picture')
   ```
2. **Đã khai báo Override trong `[Content_Types].xml` khi thêm part mới chưa?**
3. **Đã thêm Relationship trong `word/_rels/document.xml.rels` chưa?**
4. **Nén lại zip có dùng `zipfile.ZIP_DEFLATED` và đường dẫn chuẩn POSIX chưa?**
