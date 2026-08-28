# 🛠️ Bộ Công Cụ So Sánh Trực Quan DOCX ↔ DOCX (`tools/`)

Bộ công cụ phục vụ vòng lặp tự động hóa: **"Chụp mẫu → Chụp thành phẩm → So sánh thị giác → Tinh chỉnh"** dành cho AI Agent và lập trình viên khi biên dịch từ Quarto Markdown (`.qmd`) sang Microsoft Word (`.docx`).

---

## 📋 Yêu Cầu Hệ Thống & Cài Đặt

### 1. Phần mềm hệ thống (System Binaries)
Đảm bảo máy đã cài đặt các công cụ sau:
```bash
sudo apt-get update && sudo apt-get install -y libreoffice poppler-utils pandoc
```
*(Quarto tải từ trang chủ `quarto.org` hoặc cài qua package manager).*

### 2. Khởi tạo môi trường Python (Bootstrap Virtualenv)
Bộ công cụ sử dụng môi trường Python ảo riêng biệt tại `tools/.venv`, không can thiệp vào Python hệ thống.

```bash
# Khởi tạo venv và cài đặt dependencies
python3 -m venv tools/.venv
tools/.venv/bin/pip install -r tools/requirements.txt
```

---

## 🚀 Hướng Dẫn Sử Dụng

### 1. `tools/q2w.py` — CLI Helper Scaffold Mẫu Vàng & Build 1 Lệnh (Mới)
Công cụ dòng lệnh tổng hợp cung cấp các lệnh tương tác nhanh cho AI Agent và lập trình viên:
- `list-goldens`: Tra cứu danh mục mẫu vàng từ `goldens/registry.md`.
- `init`: Tự động nhân bản mẫu vàng, copy reference-doc, script polish, media và sinh file `.qmd` ban đầu.
- `build`: Tự động gọi `quarto render` và kích hoạt script polish tương ứng.
- `diff`: Gọi visual diff đối chiếu với template docx.

```bash
# Liệt kê các mẫu vàng:
python3 tools/q2w.py list-goldens
python3 tools/q2w.py list-goldens --json

# Khởi tạo tài liệu mới:
python3 tools/q2w.py init homework-math7 ./quarto-homework-test "PHIẾU BÀI TẬP SỐ 1"

# Biên dịch Quarto sang Docx kèm Polish tự động:
python3 tools/q2w.py build ./quarto-homework-test/homework.qmd

# So sánh trực quan thị giác:
python3 tools/q2w.py diff ./quarto-homework-test/homework.qmd ./quarto-homework-test/homework_template.docx --mode template
```

---

### 2. `tools/docx2png.py` — Chuyển đổi DOCX sang ảnh PNG từng trang
Chuyển đổi file `.docx` sang `.pdf` qua LibreOffice Headless (sử dụng UserInstallation độc lập tránh xung đột process), sau đó trích xuất ảnh PNG chất lượng cao chuẩn hóa tên `page-001.png`, `page-002.png`,...

```bash
# Chuyển đổi toàn bộ trang:
tools/docx2png.py input.docx --out /path/to/output_dir

# Tùy chỉnh DPI và chỉ định dải trang:
tools/docx2png.py input.docx --out /tmp/pages --dpi 200 --pages 1-5

# Giữ lại file PDF trung gian:
tools/docx2png.py input.docx --out /tmp/pages --keep-pdf
```

**Tham số:**
- `docx`: Đường dẫn file DOCX đầu vào.
- `-o, --out <dir>` *(bắt buộc)*: Thư mục lưu ảnh PNG từng trang.
- `-r, --dpi <N>`: Độ phân giải ảnh (mặc định: `150` DPI).
- `-p, --pages <range>`: Chọn trang cần chụp (ví dụ: `1-5`, `2`, `1,3,5`).
- `--keep-pdf`: Giữ lại file PDF sinh ra sau chuyển đổi.

---

### 3. `tools/compare_pages.py` — So sánh trực quan 2 thư mục ảnh trang
So sánh từng cặp trang ảnh giữa file mẫu và file thành phẩm, tính điểm SSIM (0–100%), phát hiện lệch số trang, tô màu tương phản vùng lệch (`diff-*.png`), sinh ảnh đối chiếu 3 cột (`side-*.png`), và xuất báo cáo `report.json` + `report.md`.

```bash
# So sánh 2 thư mục ảnh (chế độ full mặc định):
tools/compare_pages.py /path/to/template_pages /path/to/candidate_pages --out ./diff_result --threshold 98.0

# So sánh khi mẫu là reference-doc sạch 1 trang (chế độ template):
tools/compare_pages.py /path/to/template_pages /path/to/candidate_pages --mode template --out ./diff_result
```

**Tham số:**
- `template_dir`: Thư mục chứa ảnh trang file mẫu (`page-001.png`,...).
- `candidate_dir`: Thư mục chứa ảnh trang file thành phẩm cần kiểm tra.
- `-o, --out <dir>`: Thư mục lưu kết quả diff và báo cáo (mặc định: `<candidate_dir>/diff`).
- `-m, --mode {full, template}`: Chế độ so sánh (mặc định: `full`). Chế độ `template` không phạt điểm 0% cho các trang thừa của thành phẩm so với template sạch 1 trang.
- `-t, --threshold <N>`: Ngưỡng điểm tương đồng đạt chuẩn theo % (mặc định: `98.0` cho `full`, `80.0` cho `template`). Exit code trả về `0` nếu đạt, `1` nếu chưa đạt hoặc thiếu trang.

### 4. `tools/render_and_compare.sh` — One-shot Pipeline toàn diện
Quy trình trọn gói 1 lệnh: Biên dịch `.qmd` → Chạy script hậu xử lý XML (nếu có) → Chụp ảnh 2 bên → So sánh → In báo cáo tóm tắt ra màn hình.

```bash
# Chạy one-shot cơ bản (chế độ full):
./tools/render_and_compare.sh document.qmd template.docx

# Chạy kèm script hậu xử lý (polish) ở chế độ template:
./tools/render_and_compare.sh quarto-homework/homework.qmd quarto-homework/homework_template.docx \
    --polish quarto-homework/polish_homework_docx.py \
    --mode template \
    --out /tmp/hw_compare
```

---

### 5. `tools/openxml_core.py` — Module lõi thao tác OpenXML thuần Python
Module độc lập cung cấp các hàm tiện ích can thiệp và chuẩn hóa file `.docx` (XML Package) chỉ dựa trên thư viện chuẩn Python (`xml.etree.ElementTree` + `zipfile`), không phụ thuộc `lxml` hay `python-docx`.

- **Quản lý Package & Relationships**: Tự động giải nén/đóng gói `.docx` (`docx_context`, `pack_docx`, `unpack_docx`), cấp phát an toàn Relationship ID (`allocate_safe_rel_id`), đăng ký quan hệ `_rels` (`add_or_update_relationship`), đăng ký Content-Types (`add_content_type_override`), trích xuất tài nguyên hình ảnh (`extract_media_from_docx`).
- **Xử lý Bảng & Viền Booktabs**: Chuẩn hóa Booktabs (`set_booktabs_borders`), căn giữa & đặt độ rộng (`set_table_width`), đệm ô (`set_table_margins`, `set_cell_margins`), độ rộng từng cột (`set_column_widths`), chống rách trang (`set_row_cant_split`), lặp tiêu đề bảng (`set_row_header`), màu nền ô (`set_cell_shading`).
- **Đoạn văn & Chữ**: Khoảng cách dòng & đoạn (`set_paragraph_spacing`), căn lề (`set_paragraph_alignment`), xóa thụt lề thừa (`remove_paragraph_indent`), phông chữ/cỡ chữ/màu sắc (`set_run_font_and_size`).
- **Header, Footer & Section**: Căn lề trang & header/footer offset (`set_section_margins`), chèn và neo Header/Footer tự động (`inject_header_footer_parts`, `attach_header_footer_to_section`).

---

### 6. `tools/filters/custom_styles.lua` — Pandoc Lua Filter can thiệp AST Tầng 3
Bộ lọc Lua Filter can thiệp trực tiếp vào Pandoc AST trước khi xuất sang DOCX:
- **Chuẩn hóa Div**: Tự động nhận diện `.callout-*` (`.callout-note`, `.callout-tip`, `.callout-warning`), `.box-theory`, `.question-card`, `.booktabs-table` và gán thuộc tính `custom-style` trực tiếp trong AST.
- **Chuẩn hóa Span**: Tự động nhận diện các lớp màu sắc (`.red-text`, `.green-text`, `.blue-text`, `.highlight`) và inline CSS (`style="color: #FF0000;"`) để ánh xạ sang character styles.
- **Tự động gắn thuộc tính bảng**: Tự động phát sinh `<w:cantSplit/>` cho mọi hàng bảng và `<w:tblHeader/>` cho hàng tiêu đề, xuất bản chuẩn Booktabs.

---

## 📊 Cấu Trúc Đầu Ra (Output Artifacts)

Khi chạy so sánh, thư mục đầu ra sẽ chứa:

```
output_dir/
├── diff-001.png         # Ảnh highlight vùng lệch (Đỏ: thiếu, Xanh: thừa, Magenta: lệch màu)
├── diff-002.png
├── side-001.png         # Ảnh ghép 3 cột (Mẫu | Thành phẩm | Vùng lệch) kèm Header Banner
├── side-002.png
├── report.json          # Báo cáo JSON chi tiết (tọa độ bounding box, điểm số, trạng thái)
└── report.md            # Báo cáo Markdown ngắn gọn, trực quan cho Agent / Người dùng
```

### 🎨 Quy ước màu sắc trong ảnh `diff-*.png` và `side-*.png`:
- **Nền mờ xám**: Khung bài viết thành phẩm làm mốc đối chiếu.
- **Màu Đỏ (`#E61428`)**: Nội dung có trong file mẫu nhưng **bị thiếu** ở thành phẩm.
- **Màu Xanh Dương/Cyan (`#0082FF`)**: Nội dung xuất hiện ở thành phẩm nhưng **không có hoặc bị lệch vị trí** so với mẫu.
- **Màu Tím Magenta (`#DC00B4`)**: Lệch màu sắc / kiểu định dạng chữ.
- **Khung chữ nhật màu cam `[1]`, `[2]`**: Bounding box bao quanh các cụm lệch lớn kèm nhãn số thứ tự.

---

## 🤖 Vòng Lặp Làm Việc Dành Cho AI Agent

1. **Bước 1 — Lấy ảnh mẫu**: Dùng `tools/docx2png.py` để chụp toàn bộ trang của file mẫu word gốc.
2. **Bước 2 — Biên dịch & So sánh**: Chạy `tools/render_and_compare.sh`.
3. **Bước 3 — Phân tích báo cáo**:
   - Đọc `report.md` để biết tổng điểm và trang bị lệch nhiều nhất.
   - Quan sát file ảnh `side-XXX.png` tương ứng của trang lệch nhất để định vị chính xác sai lệch (lề trang, khoảng cách dòng, độ cao bảng, header/footer, thẻ câu hỏi).
4. **Bước 4 — Sửa đổi & Lặp lại**:
   - Tinh chỉnh file `.qmd` (CSS, layout, thuộc tính bảng) hoặc script `polish_*.py` (thêm `cantSplit`, `keepNext`, `w:spacing`, lề `w:pgMar`).
   - Chạy lại `render_and_compare.sh` cho đến khi `report.md` báo **PASS (ĐẠT)**.
