# Phiếu Bài Tập Toán 7: Số Thập Phân Hữu Hạn và Vô Hạn Tuần Hoàn

Tài liệu được sinh tự động từ mẫu vàng **`homework-math7`** (`quarto-homework/`) theo quy trình của skill **`qmd-from-golden`**.

---

## 🎯 Cấu Trúc Thư Mục

```text
quarto-homework-so-thap-phan/
├── homework-so-thap-phan.qmd       # Nội dung Quarto Markdown mới
├── homework_template.docx          # Template Word chuẩn (Palatino Linotype, lề 2cm)
├── polish_homework_docx.py         # Script hậu xử lý OpenXML
├── media/                          # Bộ tài nguyên hình ảnh biểu tượng
├── preview/                        # Ảnh chụp các trang thành phẩm (PNG 150 DPI)
└── README.md                       # Hướng dẫn biên dịch
```

---

## 🚀 Hướng Dẫn Biên Dịch One-Click

```bash
quarto render homework-so-thap-phan.qmd --to docx
python3 polish_homework_docx.py homework-so-thap-phan.docx "Toán 7 - Số thập phân & Làm tròn số"
```

---

## 🎨 Kết Quả Nghiệm Thu Bố Cục & Kiểu Dáng

- **Header & Footer**: Khởi tạo đầy đủ thương hiệu, icon sách, dải sọc, số trang tự động và tên phiếu bài tập ở footer.
- **Khung lý thuyết**: Viền xanh Cyan `#00B0F0` 1.5pt chuẩn xác.
- **Thẻ câu hỏi**: Toàn bộ câu hỏi trắc nghiệm & tự luận được đóng khung viền `#0D87D3`, thanh tiêu đề xanh chữ vàng, chống gãy hàng qua trang (`cantSplit`).
- **Bảng đáp án**: Header xanh số trắng, dòng đáp án nền `#E0F2FE` căn giữa tự động mở rộng theo 6 câu hỏi.
- **Công thức OMML**: Toàn bộ công thức toán LaTeX chuyển đổi hoàn hảo sang vector native.
