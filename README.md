# Quarto to Word (quarto-2-word)

Bộ skill và hệ thống công cụ hỗ trợ AI Agent tạo tài liệu Docx từ Quarto (`.qmd`) bám sát 100% template mẫu Docx bất kỳ, tích hợp vòng lặp so sánh ảnh trang trực quan (Visual Diff).

---

## 📂 Cấu Trúc Dự Án

```text
quarto-2-word/
├── .agents/skills/            # Skill pack định dạng cho Multica / AI agents
│   ├── docx-template-to-qmd/  # Skill tái tạo tài liệu bám mẫu Docx
│   └── qmd-from-golden/       # Skill sinh tài liệu từ mẫu vàng .qmd
├── .claude/skills/            # Skill pack tương thích Claude Code
├── docs/                      # Tài liệu tra cứu và cẩm nang
│   ├── openxml-cookbook.md    # Cẩm nang ranh giới năng lực & catalog recipe OpenXML
│   └── skill-authoring-flow.md# Taxonomy 7 loại văn bản & flow viết skill
├── goldens/                   # Registry các mẫu vàng đã kiểm chứng
│   └── registry.md
├── tools/                     # Bộ công cụ so sánh trực quan theo ảnh từng trang
│   ├── docx2png.py            # Chuyển Docx -> PDF -> PNG
│   ├── compare_pages.py       # So sánh SSIM, Pixel diff, Heat map, Side-by-side
│   └── render_and_compare.sh  # Script tự động hóa 1 lệnh (Render -> Diff)
├── quarto-homework/           # Pipeline mẫu: Phiếu bài tập Toán 7 (Thương hiệu)
├── quarto-demo/               # Pipeline mẫu: Văn bản hành chính VN (Nghị định 30)
├── quarto-homework-so-thap-phan/ # Tài liệu mới sinh từ mẫu vàng
└── e2e/                       # Nghiệm thu độc lập End-to-End
    └── REPORT.md
```

---

## 🚀 Các Tính Năng Chính

1. **Vòng lặp so sánh thị giác (Visual Diff Loop)**: Chụp ảnh từng trang docx do `.qmd` render ra so với docx mẫu, đo chỉ số SSIM + Pixel difference để tinh chỉnh liên tục.
2. **Cẩm nang OpenXML**: Tra cứu giải pháp patch trực tiếp vào OpenXML docx cho các thành phần vượt quá khả năng mặc định của Pandoc (Header/Footer nâng cao, viền câu hỏi, OMML, chống ngắt khối...).
3. **Mẫu vàng (Golden Templates)**: Kho lưu trữ các template đã chuẩn hóa để nhân bản nhanh tài liệu mới trong 1 lượt chạy.

---

## 🛠️ Yêu Cầu Môi Trường

- `quarto >= 1.10.x`
- `pandoc >= 3.x`
- `libreoffice` / `soffice` & `pdftoppm` (cho tính năng render ảnh docx2png)
- `python3` (kèm `Pillow` cho công cụ so ảnh cơ bản; `scikit-image`, `numpy` trong `tools/.venv` cho phân tích SSIM chuyên sâu)
