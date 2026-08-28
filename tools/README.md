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

### 1. `tools/docx2png.py` — Chuyển đổi DOCX sang ảnh PNG từng trang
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

### 2. `tools/compare_pages.py` — So sánh trực quan 2 thư mục ảnh trang
So sánh từng cặp trang ảnh giữa file mẫu và file thành phẩm, tính điểm SSIM (0–100%), phát hiện lệch số trang, tô màu tương phản vùng lệch (`diff-*.png`), sinh ảnh đối chiếu 3 cột (`side-*.png`), và xuất báo cáo `report.json` + `report.md`.

```bash
# So sánh 2 thư mục ảnh:
tools/compare_pages.py /path/to/template_pages /path/to/candidate_pages --out ./diff_result --threshold 98.0
```

**Tham số:**
- `template_dir`: Thư mục chứa ảnh trang file mẫu (`page-001.png`,...).
- `candidate_dir`: Thư mục chứa ảnh trang file thành phẩm cần kiểm tra.
- `-o, --out <dir>`: Thư mục lưu kết quả diff và báo cáo (mặc định: `<candidate_dir>/diff`).
- `-t, --threshold <N>`: Ngưỡng điểm tương đồng đạt chuẩn theo % (mặc định: `98.0`). Exit code trả về `0` nếu đạt, `1` nếu chưa đạt hoặc lệch số trang.

---

### 3. `tools/render_and_compare.sh` — One-shot Pipeline toàn diện
Quy trình trọn gói 1 lệnh: Biên dịch `.qmd` → Chạy script hậu xử lý XML (nếu có) → Chụp ảnh 2 bên → So sánh → In báo cáo tóm tắt ra màn hình.

```bash
# Chạy one-shot cơ bản:
./tools/render_and_compare.sh document.qmd template.docx

# Chạy kèm script hậu xử lý (polish) và tùy chỉnh ngưỡng:
./tools/render_and_compare.sh quarto-homework/homework.qmd quarto-homework/homework_template.docx \
    --polish quarto-homework/polish_homework_docx.py \
    --out /tmp/hw_compare \
    --threshold 95.0
```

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
