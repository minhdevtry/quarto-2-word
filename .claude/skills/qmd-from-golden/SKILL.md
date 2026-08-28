---
name: qmd-from-golden
description: Use when generating a new document of an existing standardized style from a vetted golden template (qmd + template + polish script) in the registry, or cloning an existing document type with new content without running the full visual diff loop.
---

# qmd-from-golden

Quy trình chuẩn nhân bản và sinh tài liệu Quarto (`.qmd`) mới từ **mẫu vàng** (Golden Template) đã được chuẩn hóa kiểu dáng trong registry, đảm bảo kế thừa 100% phong cách thiết kế và cơ chế OpenXML mà không cần lặp lại vòng lặp so sánh ảnh từ đầu.

- Tra cứu danh mục mẫu vàng: [`goldens/registry.md`](file:///home/minhdn3/Documents/quarto-2-word/goldens/registry.md).
- Tra cứu công thức OpenXML & ranh giới kỹ thuật: [`docs/openxml-cookbook.md`](file:///home/minhdn3/Documents/quarto-2-word/docs/openxml-cookbook.md).

---

## 1. Phân Định Ranh Giới: Khi Nào Dùng Skill Nào?

| Tiêu chí | `qmd-from-golden` (Skill này) | `docx-template-to-qmd` (Skill anh em) |
|---|---|---|
| **Đầu vào** | Đã có một mẫu vàng chuẩn trong `goldens/registry.md` | Chỉ có file `.docx` mẫu từ người dùng, chưa có mẫu vàng |
| **Mục tiêu** | Sinh tài liệu mới **cùng kiểu dáng, khác nội dung** | Tái tạo và giải phẫu mẫu Word thành bộ khung Quarto chuẩn |
| **Quy trình** | Nhân bản scaffold $\to$ Viết theo Hợp đồng Cấu trúc $\to$ Render & Kiểm chứng nhẹ | Giải phẫu OpenXML $\to$ Dựng template $\to$ So sánh ảnh visual diff 7 bước |
| **Tốc độ** | Rất nhanh (1 lượt build + kiểm tra nhẹ) | Nhiều vòng lặp tinh chỉnh vi mô (iterative visual refinement) |

---

## 2. Hợp Đồng Cấu Trúc (Structural Contract)

**Hợp đồng cấu trúc** là tập hợp các quy ước cú pháp Markdown, YAML front-matter, Div custom-style, Callout blocks, cấu trúc bảng biểu và quy tắc dãn cách mà script hậu xử lý (`polish_*.py`) và reference-doc (`*_template.docx`) dựa vào để nhận diện và định kiểu cho tài liệu.

### Nguyên Tắc Bất Biến
1. **Giữ nguyên khối khung**: Không thay đổi tên `custom-style`, cấu trúc class của Callout (`{.callout-note}`, `{.callout-tip}`), hoặc định dạng heading được script polish định nghĩa.
2. **Chỉ thay nội dung bên trong**: Thay đổi chữ, công thức toán LaTeX `$x$`, dữ liệu hàng/cột trong bảng, các phương án lựa chọn.
3. **Bảo toàn inline styles định vị**: Giữ nguyên các thẻ định dạng màu sắc/cỡ chữ đặc biệt (ví dụ `[**Ⓐ**]{style="color: #0070C0;"}`) nếu mẫu vàng yêu cầu.

---

## 3. Quy Trình 6 Bước Thực Thi

```mermaid
flowchart TD
    S1["Bước 1: Tra cứu & Chọn Mẫu Vàng"] --> S2{"Có mẫu phù hợp?"}
    S2 -- "Không có" --> S_Brother["Chuyển sang docx-template-to-qmd"]
    S2 -- "Có mẫu" --> S3["Bước 2: Nhân bản Bộ Khung"]
    S3 --> S4["Bước 3: Trích Hợp Đồng Cấu Trúc"]
    S4 --> S5["Bước 4: Soạn Nội Dung Mới"]
    S5 --> S6["Bước 5: Render & Kiểm Chứng Nhẹ"]
    S6 --> S7["Bước 6: Chốt & Bàn Giao README"]
```

### Bước 1 — Tra Cứu & Chọn Mẫu Vàng
1. Đọc file [`goldens/registry.md`](file:///home/minhdn3/Documents/quarto-2-word/goldens/registry.md) để đối chiếu yêu cầu của người dùng với các mẫu vàng hiện có:
   - Phiếu bài tập, tài liệu học tập, đề thi trắc nghiệm/tự luận $\to$ Chọn `homework-math7` (`quarto-homework/`).
   - Báo cáo NCKH, tài liệu kỹ thuật, văn bản học thuật quy chuẩn VN $\to$ Chọn `academic-report-vn` (`quarto-demo/`).
   - Văn bản hành chính nhà nước (Kế hoạch, Quyết định, Công văn, Tờ trình) $\to$ Chọn `administrative-vn-nd30` (`goldens/administrative-vn-nd30/`).
   - Kế hoạch bài dạy / Giáo án sư phạm chuẩn CV 5512/BGDĐT $\to$ Chọn `lesson-plan-5512` (`goldens/lesson-plan-5512/`).
2. Nếu yêu cầu người dùng thuộc loại tài liệu hoàn toàn mới chưa có trong registry $\to$ Thông báo cho người dùng và chuyển sang kích hoạt skill `docx-template-to-qmd`.

> **Tiêu chí hoàn thành Bước 1 (Completion Criterion)**: Xác định chính xác mã mẫu vàng (`golden_id`) và đường dẫn thư mục bộ khung nguồn.

---

### Bước 2 — Nhân Bản Bộ Khung (Clone Scaffold)
1. Tạo thư mục tài liệu mới: `<document-dir>/`.
2. Sao chép toàn bộ các thành phần của bộ khung mẫu sang thư mục mới:
   - File template reference-doc: `*_template.docx`
   - Script polish OpenXML: `polish_*_docx.py`
   - Thư mục hình ảnh & tài nguyên: `media/`
   - File tham khảo khác (nếu có): `references.bib`
   - File QMD mẫu: sao chép và đổi tên thành `<name>.qmd`.

```bash
mkdir -p <document-dir>
cp <source-dir>/<source_template>.docx <document-dir>/<name>_template.docx
cp <source-dir>/polish_<source>_docx.py <document-dir>/polish_<name>_docx.py
cp -r <source-dir>/media <document-dir>/media 2>/dev/null || true
cp <source-dir>/references.bib <document-dir>/ 2>/dev/null || true
cp <source-dir>/<source>.qmd <document-dir>/<name>.qmd
```

3. Cập nhật đường dẫn `reference-doc` trong YAML front-matter của `<name>.qmd` trỏ tới `<name>_template.docx` tương ứng.

> **Lưu ý quan trọng về đồng bộ tên Template**:
> Nên giữ nguyên tên file template chuẩn gốc (ví dụ `homework_template.docx` hoặc `custom_vn_template.docx`) hoặc nếu đổi tên, phải đảm bảo tên file template đồng bộ chính xác 100% trên cả 3 vị trí:
> 1. Tên file template vật lý trong thư mục `<document-dir>/`
> 2. Cấu hình `reference-doc: <name>_template.docx` trong YAML front-matter của `<name>.qmd`
> 3. Đường dẫn template trong script `polish_<name>_docx.py` (khi script có logic đọc/fallback template mẫu).

> **Tiêu chí hoàn thành Bước 2 (Completion Criterion)**: Thư mục `<document-dir>` chứa đầy đủ file QMD, file template docx, script polish và thư mục `media/`.

---

### Bước 3 — Trích Hợp Đồng Cấu Trúc
1. Đọc mục Hợp Đồng Cấu Trúc của mẫu vàng trong `goldens/registry.md`.
2. Lập danh sách kiểm tra (checklist) các khối cấu trúc cần có trong tài liệu mới:
   - **Header & Title**: Tiêu đề chính, logo/badge, căn lề.
   - **Phân đoạn & Heading**: Cú pháp tiêu đề mục (Markdown `#` hoặc Span có màu style).
   - **Khung nội dung (Callout Boxes)**: Khung lý thuyết, hộp câu hỏi, hộp điểm cốt lõi.
   - **Bảng biểu**: Bảng đáp án trắc nghiệm, bảng kết quả Booktabs.
   - **Ngắt trang (`{{< pagebreak >}}`)**: Đặt ở các vị trí chuyển đổi phân mục quan trọng.

> **Tiêu chí hoàn thành Bước 3 (Completion Criterion)**: Có danh sách checklist đầy đủ các khối cấu trúc bắt buộc cần giữ nguyên định dạng.

---

### Bước 4 — Soạn Nội Dung Mới Theo Hợp Đồng
1. Mở file `<name>.qmd` và thay thế nội dung văn bản, câu hỏi, công thức toán theo yêu cầu mới.
2. **Quy tắc soạn thảo**:
   - Sử dụng cú pháp LaTeX Math chuẩn `$x$` (inline) hoặc `$$...$$` (block) để Pandoc chuyển sang OMML native.
   - Giữ nguyên các tiền tố biểu tượng và màu sắc của các phương án trắc nghiệm: `[**Ⓐ**]{style="color: #0070C0;"}`, `[**Ⓑ**]{style="color: #FF0000;"}` (phương án đúng có thể đánh dấu đỏ nếu là tài liệu hướng dẫn/đáp án).
   - Đảm bảo bảng đáp án có số cột khớp với tổng số câu hỏi.
   - Không tự ý xóa bỏ các thuộc tính style bọc ngoài (như `::: {custom-style="..."}`).

> **Lưu ý quan trọng về LaTeX Math & Raw Strings**:
> Khi agent hoặc script Python/NodeJS sinh nội dung `.qmd` tự động, bắt buộc dùng raw string (`r'...'` hoặc `r"""..."""`) cho các biểu thức LaTeX chứa `\frac`, `\mathbb`, `\implies`, `\left`, `\right` để tránh bị Python escape thành ký tự điều khiển (ví dụ `\f` thành form feed `\x0c`), khiến Pandoc không parse được công thức toán và in mã nguồn thô ra văn bản.

> **Tiêu chí hoàn thành Bước 4 (Completion Criterion)**: File `<name>.qmd` chứa toàn bộ nội dung mới và tuân thủ 100% cú pháp của hợp đồng cấu trúc.

---

### Bước 5 — Render & Kiểm Chứng Nhẹ (Lightweight Verification)

Khác với skill `docx-template-to-qmd` (so sánh pixel với file Word gốc có cùng nội dung), tài liệu mới từ mẫu vàng có nội dung chữ khác biệt nên điểm số tương đồng pixel toàn cục sẽ tự nhiên thấp. 

Mục tiêu kiểm chứng ở bước này là **kiểm tra tính toàn vẹn của bố cục và kiểu dáng (Layout & Style Integrity)**:

1. **Biên dịch và Hậu xử lý**:
   ```bash
   cd <document-dir>
   quarto render <name>.qmd --to docx
   python3 polish_<name>_docx.py <name>.docx "<Tiêu đề tài liệu>"
   ```
2. **Chụp ảnh trang đầu để kiểm tra trực quan**:
   ```bash
   python3 tools/docx2png.py <document-dir>/<name>.docx --out /tmp/smoke_<name> --dpi 150
   ```
3. **Danh mục kiểm tra nhẹ (Smoke Checklist)**:
   - [ ] File `.docx` biên dịch và chạy polish thành công (mã thoát 0, không báo lỗi XML).
   - [ ] Header & Footer xuất hiện đúng (icon, tiêu đề phiếu, trường số trang tự động `PAGE`).
   - [ ] Lề trang, font chữ mặc định (Palatino Linotype / Times New Roman) đồng nhất.
   - [ ] Các khung Callout (Khung lý thuyết Cyan, Thẻ câu hỏi viền xanh) hiển thị đúng màu nền và thanh tiêu đề.
   - [ ] Công thức toán LaTeX hiển thị mượt mà dạng vector OMML, không bị vỡ hoặc lộ mã nguồn thô.
   - [ ] Bảng đáp án / bảng Booktabs căn giữa, viền chuẩn, không tràn lề.

> **Tiêu chí hoàn thành Bước 5 (Completion Criterion)**: File `<name>.docx` hoàn thiện được tạo ra, không gặp lỗi cú pháp hay Schema OpenXML, và ảnh render xác nhận bố cục giữ đúng 100% theo mẫu vàng.

---

### Bước 6 — Chốt & Bàn Giao
1. Khởi tạo file `<document-dir>/README.md` ghi rõ:
   - Tên tài liệu, mẫu vàng đã sử dụng.
   - Lệnh biên dịch one-click chính xác.
   - Tóm tắt nội dung tài liệu mới và xác nhận nghiệm thu bố cục.
2. Chụp ảnh trang 1 thành phẩm (`page-001.png`) để đính kèm báo cáo nghiệm thu.

> **Tiêu chí hoàn thành Bước 6 (Completion Criterion)**: File `<document-dir>/README.md` tồn tại với lệnh build chạy thành công và có ảnh trang 1 thành phẩm.

---

## 4. Cách Thêm Mẫu Vàng Mới Vào Registry

Khi một loại tài liệu mới đã hoàn thiện qua skill `docx-template-to-qmd` và muốn đưa vào registry làm mẫu chuẩn:

1. **Chuẩn hóa bộ khung**: Đảm bảo thư mục tài nguyên có đủ file `.qmd` mẫu, `<name>_template.docx`, `polish_<name>_docx.py`, thư mục `media/` và file `README.md`.
2. **Làm sạch Script Polish**:
   - Đảm bảo script nhận đường dẫn file docx từ `sys.argv[1]`.
   - Sử dụng cơ chế fallback tự tìm file template trong cùng thư mục thay vì hardcode đường dẫn tuyệt đối.
3. **Trích xuất Hợp Đồng Cấu Trúc**: Xác định danh sách các thẻ Markdown/Div/Span đặc thù mà script polish yêu cầu.
4. **Cập nhật `goldens/registry.md`**: Thêm một mục mới vào bảng mục lục và tạo section chi tiết gồm 4 phần: Thông Tin Chung, Đường Dẫn Bộ Khung, Lệnh Build Chuẩn, và Hợp Đồng Cấu Trúc Bắt Buộc.
