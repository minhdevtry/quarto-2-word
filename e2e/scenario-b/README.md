# Nghiệm Thu Kịch Bản B: qmd-from-golden (Số thập phân hữu hạn và vô hạn tuần hoàn)

Tài liệu được nhân bản và sinh tự động từ mẫu vàng **`homework-math7`** (`quarto-homework/`) theo quy trình của skill **`qmd-from-golden`**.

---

## 🎯 Cấu Trúc Thư Mục
```text
e2e/scenario-b/
├── homework-so-thap-phan.qmd       # Nội dung Quarto Markdown mới
├── homework_template.docx          # Template Word chuẩn (Palatino Linotype, lề 2cm)
├── polish_homework_docx.py         # Script hậu xử lý OpenXML
├── media/                          # Bộ tài nguyên hình ảnh biểu tượng
├── preview/                        # Ảnh chụp các trang thành phẩm (PNG 150 DPI)
├── comparison/                     # So sánh đối chiếu trực quan
└── README.md                       # Hướng dẫn biên dịch & nghiệm thu
```

---

## 🚀 Hướng Dẫn Biên Dịch One-Click
```bash
quarto render homework-so-thap-phan.qmd --to docx
python3 polish_homework_docx.py homework-so-thap-phan.docx "Toán 7 - Số thập phân & Làm tròn số"
```

---

## 🎨 Kết Quả Nghiệm Thu Bố Cục & Kiểu Dáng (Smoke Checklist)
- [x] **File DOCX biên dịch & polish thành công**: Thoát mã 0, không gặp lỗi cú pháp hay Schema OpenXML.
- [x] **Header & Footer**: Khởi tạo đầy đủ thương hiệu, icon sách, dải sọc xéo, số trang tự động `PAGE` và tiêu đề footer.
- [x] **Lề trang & Font**: Palatino Linotype 12pt đồng bộ, lề 2.0 cm chuẩn.
- [x] **Khung lý thuyết**: Viền Cyan `#00B0F0` (1.5pt) hiển thị chuẩn xác.
- [x] **Thẻ câu hỏi**: Toàn bộ câu hỏi trắc nghiệm & tự luận được đóng khung viền `#0D87D3`, thanh tiêu đề xanh chữ vàng, có thuộc tính `cantSplit`.
- [x] **Công thức OMML**: Toàn bộ công thức toán LaTeX chuyển đổi hoàn hảo sang vector native.
- [x] **Bảng đáp án**: Header xanh số trắng, dòng đáp án nền `#E0F2FE` căn giữa tự động mở rộng theo 6 câu hỏi.
- [x] **Độ tương đồng thị giác đối chiếu**: Đạt **100.00%** trên các trang câu hỏi (Trang 2, 3, 4, 5).
