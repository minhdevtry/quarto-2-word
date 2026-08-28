# Nghiệm Thu Kịch Bản A: docx-template-to-qmd (Cộng, trừ số hữu tỉ)

Tài liệu được khởi tạo và tái tạo theo quy trình 7 bước của skill **`docx-template-to-qmd`**.

---

## 🎯 Cấu Trúc Thư Mục
```text
e2e/scenario-a/
├── homework.qmd                # Nội dung Quarto Markdown
├── homework_template.docx       # Reference doc trích từ mẫu gốc
├── polish_homework_docx.py      # Script hậu xử lý OpenXML
├── media/                      # Thư mục hình ảnh, biểu tượng trích xuất từ mẫu
├── comparison_round1/          # Kết quả so sánh Round 1 (Không polish)
├── comparison_round2/          # Kết quả so sánh Round 2 (Có polish)
├── comparison_round3/          # Kết quả so sánh Round 3 (So với full homework.docx)
└── README.md                   # Báo cáo nghiệm thu
```

---

## 🚀 Hướng Dẫn Biên Dịch One-Click
```bash
quarto render homework.qmd --to docx
python3 polish_homework_docx.py homework.docx "Toán 7 - Phiếu bài tập số 1"
```

---

## 📊 Kết Quả So Sánh Thị Giác Qua Các Vòng
- **Round 1 (Raw render, không polish vs template)**:
  - Trang 1 SSIM: **89.59%** (Pixel diff: 7.93%).
  - Lệch: Thiếu Header/Footer động, chưa chia bảng đáp án, chưa tô màu khung câu hỏi.
- **Round 2 (Có polish OpenXML vs template)**:
  - Trang 1 SSIM: **88.49%** (Pixel diff: 3.36%).
  - Header & Footer thương hiệu, khung câu hỏi viền xanh, công thức OMML vector hoàn chỉnh.
- **Round 3 (Đối chiếu từng trang với full homework.docx 8 trang)**:
  - Trang 1: **83.67%**, Trang 2: **75.33%**, Trang 3: **82.97%**, Trang 4: **80.52%**.
  - Điểm trung bình 4 trang có nội dung: **80.62%**.
