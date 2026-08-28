---
name: docx-template-to-qmd
description: Use when the user provides any sample `.docx` file and wants to recreate a visually identical document using Quarto (`.qmd`) + template + OpenXML polish script with visual page comparison loop, or mentions cloning Word templates into Quarto.
---

# docx-template-to-qmd

Quy trình chuẩn tái tạo tài liệu Quarto (`.qmd`) đạt độ tương đồng thị giác tối đa so với file Word (`.docx`) mẫu, kiểm chứng qua vòng lặp so sánh ảnh từng trang (visual diff loop).

Toàn bộ catalog recipe OpenXML và ranh giới năng lực kỹ thuật: tra cứu tại [`docs/openxml-cookbook.md`](file:///home/minhdn3/Documents/quarto-2-word/docs/openxml-cookbook.md).

---

## 1. Cấu Trúc Thư Mục Chuẩn Cho Tài Liệu Mới

Mọi tài liệu được sinh ra phải tuân thủ cấu trúc thư mục đồng nhất:

```text
<document-dir>/
├── <name>.qmd                 # Nội dung Quarto Markdown + YAML front-matter
├── <name>_template.docx        # Reference doc (style template sạch)
├── polish_<name>_docx.py      # Script hậu xử lý OpenXML (khi cần can thiệp tầng 4)
├── media/                     # Thư mục hình ảnh, biểu tượng trích xuất từ mẫu
├── noi-dung.md                # (Tùy chọn) Nội dung thô trích xuất từ file mẫu
└── README.md                  # Hướng dẫn build one-click & báo cáo nghiệm thu
```

---

## 2. Thứ Tự Ưu Tiên 4 Tầng Sửa Đổi

Khi phát hiện sai lệch so với mẫu gốc, luôn xử lý từ tầng thấp nhất lên tầng cao nhất:

1. **Tầng 1 — Quarto YAML & Markdown**: Căn chỉnh thuộc tính Markdown (`{width="..." fig-align="..."}`), cú pháp LaTeX Math (`$...$`), cấu trúc Heading, Div attributes.
2. **Tầng 2 — Reference Doc (`<name>_template.docx`)**: Điều chỉnh bảng kiểu dáng (`word/styles.xml`) như font chữ mặc định, cỡ chữ `BodyText`/`Normal`, màu sắc style, dãn dòng cơ bản.
3. **Tầng 3 — Pandoc Lua Filter**: Chèn thuộc tính hoặc can thiệp cấu trúc AST cho các khối Div/Span đặc thù trước khi xuất sang DOCX.
4. **Tầng 4 — Polish OpenXML Script (Python)**: Hậu xử lý trực tiếp gói DOCX (`xml.etree.ElementTree` + `zipfile`). Dành riêng cho các thành phần Pandoc bỏ qua hoặc không thể cấu hình qua style: Header/Footer, viền Booktabs, độ rộng cột, `cantSplit`, `keepNext`, `tblHeader`, màu nền `shd`.

> **Nguyên tắc kỹ thuật**: Sửa ở tầng càng thấp thì tài liệu càng bền vững và dễ bảo trì. Tầng 4 chỉ áp dụng cho những hạng mục bắt buộc can thiệp XML trực tiếp theo [`docs/openxml-cookbook.md`](file:///home/minhdn3/Documents/quarto-2-word/docs/openxml-cookbook.md).

---

## 3. Quy Trình 7 Bước Thực Thi

```mermaid
flowchart TD
    S1["Bước 1: Giải phẫu file mẫu"] --> S2["Bước 2: Chụp ảnh file mẫu"]
    S2 --> S3["Bước 3: Dựng reference-doc"]
    S3 --> S4["Bước 4: Viết file .qmd"]
    S4 --> S5["Bước 5: Render & So sánh ảnh"]
    S5 --> S6{"Bước 6: Đạt điều kiện dừng?"}
    S6 -- "Chưa đạt (lệch)" --> S6_Fix["Sửa theo 4 tầng ưu tiên"]
    S6_Fix --> S5
    S6 -- "Đạt chuẩn / Chạm ngưỡng" --> S7["Bước 7: Chốt & Đóng gói README"]
```

### Bước 1 — Giải Phẫu File Mẫu

Giải nén và phân tích cấu trúc OpenXML nội tại của file `.docx` mẫu để trích xuất các thông số thiết kế.

1. Giải nén file mẫu vào thư mục tạm:
   ```bash
   python3 -c "import zipfile; zipfile.ZipFile('sample.docx').extractall('/tmp/sample_extracted')"
   ```
2. Đọc và ghi nhận các thông số cốt lõi:
   - **Khổ giấy & Lề**: Đọc `<w:sectPr>`, `<w:pgSz>`, `<w:pgMar>` trong `word/document.xml`.
   - **Font & Cỡ chữ**: Đọc `word/styles.xml` tìm `rFonts`, `sz` của style `Normal` và `BodyText`.
   - **Styles thực dùng**: Danh sách `styleId` xuất hiện trong `word/document.xml`.
   - **Header & Footer**: Kiểm tra sự tồn tại của `word/header*.xml`, `word/footer*.xml` và các ảnh liên kết trong `word/_rels/`.
   - **Bảng biểu & Hộp màu**: Kiểm tra các thẻ `<w:tbl>`, `<w:tblBorders>`, `<w:shd>`, `<w:tcMar>`.
   - **Media**: Toàn bộ ảnh/biểu tượng nằm trong thư mục `/tmp/sample_extracted/word/media/`.

> **Tiêu chí hoàn thành Bước 1 (Completion Criterion)**: Bảng thông số kỹ thuật tối thiểu gồm khổ giấy, 4 hướng lề (dxa), font/cỡ chữ mặc định, danh sách style thực dùng, trạng thái Header/Footer và thư mục media giải nén tại `/tmp/sample_extracted/word/media/`.

---

### Bước 2 — Chụp Ảnh File Mẫu (Ground Truth)

Chuyển đổi từng trang của file Word mẫu thành ảnh PNG ở độ phân giải 150 DPI làm chuẩn đối chiếu thị giác tuyệt đối.

```bash
python3 tools/docx2png.py sample.docx --out /tmp/sample_groundtruth --dpi 150
```

> **Tiêu chí hoàn thành Bước 2 (Completion Criterion)**: Thư mục `/tmp/sample_groundtruth` chứa đầy đủ các file ảnh `page-001.png`, `page-002.png`, ... khớp đúng 100% tổng số trang của file mẫu gốc.

---

### Bước 3 — Dựng `reference-doc` & Sao Chép Media

Thiết lập file Word template làm chuẩn style cho Quarto biên dịch và sao chép đầy đủ tài nguyên hình ảnh.

1. **Dựng Template Word**:
   - **Kịch bản A (Mẫu là template sạch)**: File mẫu chỉ chứa định nghĩa style, không có nội dung văn bản thân bài $\to$ Dùng trực tiếp file mẫu làm `<name>_template.docx`.
   - **Kịch bản B (Mẫu chứa nội dung hoàn chỉnh)**: File mẫu có chữ, bảng biểu, hộp hình $\to$ Tạo bản sao `<name>_template.docx`, mở file giải nén và làm sạch `word/document.xml` chỉ giữ lại 1 đoạn rỗng `<w:p/>` cùng thẻ `<w:sectPr>`, bảo toàn nguyên vẹn `word/styles.xml`.

2. **Sao chép Media vào thư mục dự án**:
   ```bash
   mkdir -p <document-dir>/media
   cp -r /tmp/sample_extracted/word/media/* <document-dir>/media/ 2>/dev/null || true
   ```
   > **Lưu ý**: Việc sao chép đầy đủ thư mục `media/` là bắt buộc để Quarto/Pandoc không cảnh báo thiếu ảnh và script polish có thể tái nhúng icon, logo cho Header/Footer.

> **Tiêu chí hoàn thành Bước 3 (Completion Criterion)**: File `<name>_template.docx` tồn tại trong thư mục tài liệu, có `word/styles.xml` chứa đầy đủ style của file mẫu, `word/document.xml` không chứa nội dung văn bản thừa, và thư mục `<document-dir>/media/` đã được sao chép đầy đủ hình ảnh.

---

### Bước 4 — Viết File `.qmd`

Soạn thảo nội dung tài liệu theo định dạng Quarto Markdown với YAML front-matter tối thiểu:

```yaml
---
format:
  docx:
    reference-doc: <name>_template.docx
    number-sections: false
---
```

- Cấu trúc tiêu đề Markdown `#`, `##` tương ứng với các cấp Heading.
- Chuyển toàn bộ công thức toán sang chuẩn LaTeX inline `$x$` hoặc block `$$...$$` để Pandoc tự động chuyển sang OMML native.
- Nhúng hình ảnh với đường dẫn tương đối và chỉ định kích thước: `![](media/image1.png){width="1.5in" fig-align="center"}`.
- Bọc các đoạn văn đặc thù bằng Custom Style hoặc Callout Div nếu cần.

> **Lưu ý quan trọng về LaTeX Math & Raw Strings**: Khi tạo hoặc sinh file `.qmd` bằng script Python/NodeJS/Agent, luôn sử dụng raw string (`r'...'` hoặc `r"""..."""`) để tránh Python nuốt dấu gạch chéo ngược (ví dụ `\frac`, `\mathbb`, `\implies` biến thành `\x0c`rac do `\f` là form feed). Công thức toán phải đảm bảo bảo toàn cú pháp LaTeX chuẩn `$x$` và `$$...$$`.

> **Tiêu chí hoàn thành Bước 4 (Completion Criterion)**: File `<name>.qmd` biên dịch thành công ra file `.docx` thông qua lệnh `quarto render <name>.qmd --to docx` mà không gặp lỗi cú pháp.

---

### Bước 5 — Render, Chụp Thành Phẩm & So Sánh Thị Giác

Thực hiện quy trình đối chiếu one-shot tự động qua công cụ tích hợp với cờ `--mode` phù hợp:

```bash
# Trường hợp 1: Mẫu là tài liệu hoàn chỉnh có nội dung tương ứng (chế độ full mặc định):
./tools/render_and_compare.sh <name>.qmd sample.docx \
    [--polish polish_<name>_docx.py] \
    [--title "<Tiêu đề tài liệu>"] \
    --mode full \
    --out ./comparison_<name> \
    --threshold 98.0

# Trường hợp 2: Mẫu là template sạch 1 trang / reference-doc (chế độ template):
./tools/render_and_compare.sh <name>.qmd <name>_template.docx \
    [--polish polish_<name>_docx.py] \
    [--title "<Tiêu đề tài liệu>"] \
    --mode template \
    --out ./comparison_<name>
```

Pipeline sẽ tự động:
1. Chạy `quarto render <name>.qmd --to docx`.
2. Thực thi script hậu xử lý `--polish` (nếu được khai báo).
3. Chụp ảnh toàn bộ các trang của 2 file thành PNG 150 DPI.
4. Đo lường chỉ số SSIM, tỷ lệ pixel lệch, khoanh vùng bất đồng trên ảnh `side-*.png` và sinh `report.md`, `report.json` (ở chế độ `template`, các trang nội dung sinh thêm không bị phạt 0% điểm số).

> **Tiêu chí hoàn thành Bước 5 (Completion Criterion)**: Báo cáo `report.md` và các ảnh đối chiếu `side-*.png` được tạo đầy đủ trong thư mục xuất `./comparison_<name>/`.

---

### Bước 6 — Vòng Lặp Sửa Đổi (Iterative Refinement)

Đọc file `report.md` và kiểm tra trực quan các ảnh `side-*.png`:

1. Xác định vị trí và nguyên nhân gây sai lệch (xem Bảng Tra Nhanh ở Mục 4).
2. Sửa đổi theo đúng thứ tự ưu tiên 4 tầng. Nếu cần can thiệp OpenXML, tra cứu công thức tương ứng trong [`docs/openxml-cookbook.md`](file:///home/minhdn3/Documents/quarto-2-word/docs/openxml-cookbook.md).
3. Chạy lại `./tools/render_and_compare.sh` và kiểm tra lại điểm số.
4. Lặp lại chu trình cho đến khi thỏa mãn **Điều Kiện Dừng** (Mục 5).

> **Tiêu chí hoàn thành Bước 6 (Completion Criterion)**: Kết quả so sánh đạt điểm số tương đồng SSIM ≥ 98% hoặc đã tối ưu hết mức và ghi nhận chi tiết các điểm lệch chạm giới hạn kỹ thuật không thể khắc phục.

---

### Bước 7 — Chốt & Đóng Gói

Khởi tạo tài liệu hướng dẫn bàn giao `README.md` tại thư mục tài liệu:
- Ghi rõ cấu trúc thư mục thành phẩm.
- Hướng dẫn lệnh build one-click chính xác.
- Báo cáo điểm số visual regression cuối cùng và các điểm kỹ thuật nổi bật.

> **Tiêu chí hoàn thành Bước 7 (Completion Criterion)**: File `README.md` tồn tại trong thư mục tài liệu và lệnh build one-click trong `README.md` thực thi thành công từ đầu đến cuối tạo ra file `.docx` chuẩn.

---

## 4. Bảng Tra Nhanh: Triệu Chứng Lệch $\to$ Tầng Cần Sửa

| # | Triệu chứng lệch thị giác | Nguyên nhân kỹ thuật | Tầng sửa | Giải pháp can thiệp | Tra cứu Recipe |
|---|---|---|:---:|---|:---:|
| 1 | **Sai font chữ / cỡ chữ mặc định toàn bài** | Style `Normal`/`BodyText` chưa cập nhật font mong muốn | **Tầng 2** | Sửa thẻ `<w:rFonts>` và `<w:sz>` trong `<name>_template.docx` (`word/styles.xml`) | `openxml-cookbook.md: Phần 1, Mục 2` |
| 2 | **Sai lề trang / Khổ giấy** | Quarto/Pandoc áp dụng lề mặc định 1 inch (1440 dxa) | **Tầng 2 / 4** | Cấu hình `sectPr` trong template hoặc ép `<w:pgMar>` (ví dụ 1134 dxa = 2.0cm) và `<w:pgSz>` trong script polish | `openxml-cookbook.md: Recipe 3` |
| 3 | **Thừa hoặc thiếu trang so với mẫu** | Dãn dòng quá rộng, padding ô bảng lớn hoặc thiếu ngắt trang | **Tầng 1 / 4** | Chỉnh cỡ ảnh/spacing ở Tầng 1; hoặc ép `line="260"`, giảm `tblCellMar`, chèn `cantSplit`/`keepNext` ở Tầng 4 | `openxml-cookbook.md: Recipe 4, 18, 21` |
| 4 | **Bảng tràn lề, sai độ rộng cột, lệch tâm chữ** | Pandoc kế thừa thụt dòng `w:ind` hoặc không cố định `tblW`/`gridCol` | **Tầng 4** | Ép `<w:tblW w:w="9600"/>`, chia lại `<w:gridCol>`, gỡ bỏ `<w:ind>`, ép `<w:jc>` | `openxml-cookbook.md: Recipe 7, 17, 20, 23` |
| 5 | **Mất Header / Footer / Số trang tự động** | Pandoc 3.1.3 bỏ qua toàn bộ Header/Footer từ reference-doc | **Tầng 4** | Tự sinh `header1.xml`, `footer1.xml`, chèn `<w:fldSimple w:instr="PAGE"/>`, đăng ký `rels` và `[Content_Types].xml` | `openxml-cookbook.md: Recipe 1, 2, 13, 14, 15` |
| 6 | **Công thức toán vỡ / hiển thị văn bản thô** | Dùng sai cú pháp LaTeX hoặc công thức OLE MathType cũ | **Tầng 1** | Viết công thức bằng Markdown LaTeX chuẩn `$x$`, Pandoc tự sinh thẻ OMML `<m:oMath>` native | `openxml-cookbook.md: Phần 1, Mục 11` |
| 7 | **Hình ảnh sai kích thước hoặc lệch vị trí** | Thiếu thuộc tính width/align hoặc kích thước drawing EMU sai lệch | **Tầng 1 / 4** | Gán `{width="X.Xin" fig-align="..."}` ở Tầng 1; hoặc tính lại `cx, cy` EMU trong drawing ở Tầng 4 | `openxml-cookbook.md: Recipe 12, Mục 2.6.2` |
| 8 | **Câu hỏi / Hàng bảng bị xé đôi qua 2 trang** | Thiếu thuộc tính chống gãy hàng và giữ khối liên tục | **Tầng 4** | Chèn `<w:cantSplit/>` vào mọi `<w:trPr>` và `<w:keepNext/>` vào `<w:pPr>` của tiêu đề câu hỏi | `openxml-cookbook.md: Recipe 21, Phần 1 Mục 13` |
| 9 | **Bảng thiếu chuẩn Booktabs / Sai viền / Sai màu nền** | Pandoc chỉ tạo viền lưới ô vuông cơ bản | **Tầng 4** | Thiết lập `<w:tblBorders>` (top/bottom 1.5pt, insideH 0.5pt), tô màu nền `<w:shd>` cho header | `openxml-cookbook.md: Recipe 8, 19, 22` |
| 10 | **Tiêu đề mục cần đổi màu / cỡ chữ theo ngữ cảnh** | Quarto chỉ hỗ trợ Heading thông thường, không phân nhánh màu động | **Tầng 4** | Quét text theo mẫu chuỗi (hoặc Custom Class), can thiệp `<w:color>`, `<w:sz>`, `<w:b>` trong `<w:rPr>` | `openxml-cookbook.md: Recipe 5, 6, 10` |

---

## 5. Điều Kiện Dừng & Xử Lý Giới Hạn Kỹ Thuật

### Điều Kiện Dừng Chu Trình (Stop Criteria)

Quá trình lặp hiệu chỉnh ở Bước 6 dừng lại khi rơi vào một trong các trường hợp sau:

1. **ĐẠT CHUẨN HOÀN TOÀN (Success)**:
   - Điểm tương đồng trung bình SSIM $\ge 98.0\%$.
   - Tổng số trang khớp $100\%$ so với mẫu gốc.
   - Không có trang nào dưới $95.0\%$.
2. **HỘI TỤ & CHẠM GIỚI HẠN THỰC TẾ (Plateau & Known Limits)**:
   - Đã thực hiện tối đa **5 vòng lặp** và điểm số không tăng thêm $> 0.5\%$ trong 2 vòng liên tiếp.
   - Hoặc các sai lệch còn lại đã được xác định rõ là thuộc danh mục giới hạn không thể khắc phục của pipeline (Mục bên dưới). Khi đó, dừng lặp và giải trình chi tiết trong `report.md` và `README.md`.

### Danh Mục Giới Hạn Kỹ Thuật Không Thể Khắc Phục (Known Limitations)

Khi gặp các yếu tố sau trong file mẫu gốc, chấp nhận sai số visual và không cố gắng can thiệp vô hạn:

- **Hình vẽ neo trôi nổi bọc chữ (`<wp:anchor>` text wrap)**: Pandoc/Quarto chuyển toàn bộ ảnh sang inline (`<wp:inline>`). Không thể bọc chữ dạng đa giác quanh ảnh.
- **Đối tượng OLE / MathType nhúng cũ**: Bắt buộc chuyển đổi sang LaTeX OMML native. Khác biệt vi mô về kerning giữa MathType và OMML là chấp nhận được.
- **Font chữ thương mại đặc thù không có trên hệ điều hành**: Nếu môi trường Linux thiếu font bản quyền (ví dụ Segoe UI bản mới hoặc font VNI cũ), LibreOffice sẽ tự fallback sang font tương đương.
- **Khung vẽ đồ họa VML / Shape phức tạp (`<v:shape>`)**: Cần xuất thành ảnh tĩnh raster `.png` và nhúng vào tài liệu thay vì tái tạo vector VML.
