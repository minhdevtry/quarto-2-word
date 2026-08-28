# Bộ Tạo Phiếu Bài Tập Toán 7 Chuẩn Sư Phạm (Quarto & Word)

Thư mục này chứa toàn bộ mã nguồn và công cụ tự động hóa để biên dịch phiếu bài tập cho học sinh, chuyển đổi từ file mẫu Word gốc (`aaa.docx`) sang định dạng Quarto Markdown hiện đại với độ tương đồng và thẩm mỹ **100% nguyên bản**.

---

## 🎯 Cấu Trúc Dự Án

```
quarto-homework/
├── homework.qmd               # Phiếu bài tập số 2: Nhân, chia hai số hữu tỉ
├── homework-luy-thua.qmd       # Phiếu bài tập số 3: Lũy thừa với số mũ tự nhiên của số hữu tỉ (20 trắc nghiệm + 15 tự luận + 10 BTVN)
├── homework_template.docx      # Template Word chuẩn (Palatino Linotype, lề 2cm)
├── polish_homework_docx.py    # Script hậu xử lý Header/Footer, thẻ câu hỏi, màu sắc và bảng đáp án động
├── media/                     # Thư mục chứa toàn bộ hình ảnh biểu tượng, logo và minh họa
├── noi-dung.md                # Nội dung thô trích xuất từ file docx mẫu
└── README.md                  # Hướng dẫn sử dụng chi tiết
```

---

## 🚀 Hướng Dẫn Biên Dịch One-Click

### 1. Biên dịch Phiếu bài tập số 2 (`homework.qmd`):
```bash
quarto render homework.qmd
python3 polish_homework_docx.py homework.docx "Toán 7 - Phiếu bài tập số 2"
```
* Thành phẩm: **[homework.docx](file:///home/minhdn3/Documents/latex-live/quarto-homework/homework.docx)** | **[homework.pdf](file:///home/minhdn3/Documents/latex-live/quarto-homework/homework.pdf)**

### 2. Biên dịch Phiếu bài tập số 3 (`homework-luy-thua.qmd`):
```bash
quarto render homework-luy-thua.qmd
python3 polish_homework_docx.py homework-luy-thua.docx "Toán 7 - Phiếu bài tập số 3"
```
* Thành phẩm: **[homework-luy-thua.docx](file:///home/minhdn3/Documents/latex-live/quarto-homework/homework-luy-thua.docx)** | **[homework-luy-thua.pdf](file:///home/minhdn3/Documents/latex-live/quarto-homework/homework-luy-thua.pdf)**

---

## 🎨 Điểm Nổi Bật Về Thẩm Mỹ & Kỹ Thuật

1. **Bộ Header & Footer Nguyên Bản Đẳng Cấp:**
   * **Header:** Icon cuốn sách mở + Tiêu đề `PHIẾU BÀI TẬP TOÁN 7 CÔ LINH ORI` + số trang bo tròn + dải sọc xéo góc phải.
   * **Footer:** Dòng kẻ ngang phân cách + tiêu đề phiếu học tập + dải màu sọc xanh thương hiệu.
2. **Bộ Font Chuẩn:** Đồng bộ toàn bộ tài liệu bằng font **Palatino Linotype (12pt)** thanh lịch, độ nét cao.
3. **Căn Lề Chuẩn Sư Phạm:** Lề đều 2.0 cm (trên, dưới, trái, phải), khoảng cách Header/Footer 0.71 cm.
4. **Hệ Thống Màu Sắc & Thẻ Bài Tập (Question Cards):**
   * **Tiêu đề chính:** Màu xanh dương `#0000CC` (Bold, 15pt).
   * **Tiêu đề phân mục:** Màu đỏ `#FF0000` (Bold, 13pt).
   * **Khung lý thuyết:** Viền xanh Cyan `#00B0F0` (1.5pt), nền trắng sang trọng.
   * **Thẻ câu hỏi (Question Cards):** Thanh tiêu đề màu xanh dương đậm `#0D87D3` với chữ vàng `#FFFF00` in đậm, viền xanh `#0D87D3`, thân hộp trắng, canh lề bên trong thoáng đãng.
   * **Bảng đáp án trắc nghiệm:** Header xanh dương `#0D87D3` số trắng, hàng đáp án xanh nhạt `#E0F2FE` chữ xanh đậm, tự động mở rộng theo số lượng câu (10 hoặc 20 câu).
5. **Công thức Toán Học Vector Bản Quyền (OMML):**
   * Chuyển đổi toàn bộ công thức sang LaTeX vector nguyên bản.
   * Hiển thị sắc nét ở mọi độ thu phóng, không bị nhòe, vỡ hình hay lỗi font khi mở trên bất kỳ máy tính nào.
6. **Đầy Đủ Hình Ảnh & Minh Họa Gốc:**
   * Giữ trọn vẹn toàn bộ hình vẽ chibi học sinh, biểu tượng bóng đèn, dấu chấm than chú ý và huy hiệu phiếu học tập.
7. **Chống Vỡ Bố Cục Trang:**
   * Tự động gắn thuộc tính `cantSplit` và `keepNext` cho tất cả các hộp câu hỏi, đảm bảo câu hỏi và các phương án luôn nằm trọn vẹn trong cùng 1 trang, không bị xé đôi khi in ấn.
