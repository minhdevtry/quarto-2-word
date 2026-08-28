# Registry Mẫu Vàng (Golden Templates Registry)

Tài liệu đăng ký các bộ khung tài liệu Quarto mẫu chuẩn ("mẫu vàng" — Golden Templates) đã được chuẩn hóa kiểu dáng, kiểm chứng độ tương thích OpenXML và sẵn sàng để nhân bản sang tài liệu mới.

> **Lý do chọn định dạng Markdown (`registry.md`) thay vì JSON:**
> 1. **Biểu diễn trực quan Hợp đồng Cấu trúc**: Cho phép lưu trữ trực tiếp các khối cú pháp Markdown, YAML front-matter, Callout blocks, LaTeX math và bảng dữ liệu mẫu dưới dạng mã nguồn nguyên bản (code blocks) mà không gặp lỗi escaping chuỗi JSON.
> 2. **Tối ưu Context Load & Khả năng đọc**: Cả nhà phát triển và agent LLM đều có thể đọc, tra cứu nhanh và trích xuất hợp đồng cấu trúc một cách chính xác.
> 3. **Bảo trì mở rộng dễ dàng**: Việc thêm mẫu vàng mới chỉ cần thêm một section chuẩn hóa theo hướng dẫn ở cuối tài liệu.

---

## Mục Lục Các Mẫu Vàng

| Mã mẫu | Tên mẫu vàng | Loại văn bản | Thư mục bộ khung | Lệnh build |
|---|---|---|---|---|
| `homework-math7` | Phiếu bài tập Toán sư phạm | Phiếu bài tập, tài liệu học tập, đề kiểm tra toán | `quarto-homework/` | `quarto render <file>.qmd --to docx && python3 polish_homework_docx.py <file>.docx "<Tiêu đề>"` |
| `academic-report-vn` | Báo cáo NCKH / Hành chính VN | Đề tài NCKH, báo cáo kỹ thuật, văn bản quy chuẩn VN | `quarto-demo/` | `quarto render <file>.qmd --to docx && python3 polish_docx.py <file>.docx` |

---

## 1. Mẫu Vàng: `homework-math7`

### 1.1 Thông Tin Chung
- **Mã định danh**: `homework-math7`
- **Loại văn bản áp dụng**: Phiếu bài tập học sinh, phiếu học tập sư phạm, đề thi/kiểm tra có trắc nghiệm, bài tập tự luận, bài tập về nhà và bảng đáp án.
- **Đặc trưng thị giác**: 
  - Khổ giấy A4, lề 2.0 cm, font Palatino Linotype 12pt, dãn dòng 1.3 lines (`line="260"`).
  - Header & Footer thương hiệu riêng (icon sách, dải sọc xéo, số trang tự động, dòng kẻ chân trang).
  - Khung lý thuyết viền xanh Cyan (`#00B0F0`).
  - Thẻ câu hỏi (Question Card) viền xanh đậm (`#0D87D3`), thanh tiêu đề xanh chữ vàng (`#FFFF00`).
  - Bảng đáp án trắc nghiệm tự động căn giữa, header xanh số trắng, dòng đáp án xanh nhạt (`#E0F2FE`).

### 1.2 Đường Dẫn Bộ Khung
- **Thư mục gốc**: `quarto-homework/`
- **File QMD mẫu**: `quarto-homework/homework.qmd`
- **Reference Doc**: `quarto-homework/homework_template.docx`
- **Script Polish OpenXML**: `quarto-homework/polish_homework_docx.py`
- **Thư mục Media**: `quarto-homework/media/` (chứa `image1.jpeg`, `image3.png`, `image8.png`, `image14.png`, `image15.png`, `image22.png`, `image23.png`, `image101.png`, `image125.png`)

### 1.3 Lệnh Build Chuẩn
```bash
# Trong thư mục tài liệu mới:
quarto render <ten_file>.qmd --to docx
python3 polish_homework_docx.py <ten_file>.docx "<Tiêu đề phiếu hiển thị ở Footer>"
```

### 1.4 Hợp Đồng Cấu Trúc Bắt Buộc (Structural Contract)

Khi soạn nội dung mới, bắt buộc phải tuân theo các khối cú pháp chuẩn sau:

#### (a) YAML Front-matter & Header Logo
```yaml
---
format:
  docx:
    reference-doc: homework_template.docx
    number-sections: false
---

::: {custom-style="Normal"}
![](media/image1.jpeg){width="1.20in" fig-align="right"}
:::

::: {custom-style="Title"}
**TÊN BÀI HỌC IN HOA ĐẬM**
:::
```

#### (b) Tiêu Đề Mục Lý Thuyết & Khung Lý Thuyết (Cyan Box)
```markdown
![](media/image3.png){width="1.85in"}

[**1. Tên mục lý thuyết**]{style="color: #FF0000; font-weight: bold; font-size: 11.5pt;"}

::: {.callout-note icon=false}
![](media/image8.png){width="0.35in"} &nbsp; Nội dung định nghĩa, quy tắc...

[**➤**]{style="color: #FF0000;"} Với $x = \frac{a}{b}$ thì $x^2 = \frac{a^2}{b^2}$.
:::
```

#### (c) Tiêu Đề Phần Trắc Nghiệm / Tự Luận
```markdown
![](media/image22.png){width="1.85in"} ![](media/image23.png){width="0.38in"}

[**I. Bài tập trắc nghiệm**]{style="color: #FF0000; font-weight: bold; font-size: 12.5pt;"}

{{< pagebreak >}}
```

#### (d) Thẻ Câu Hỏi Trắc Nghiệm (Question Card)
```markdown
::: {.callout-tip}
## Câu 1
Nội dung câu hỏi ở đây:

[**Ⓐ**]{style="color: #0070C0;"} Phương án A. &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp; [**Ⓑ**]{style="color: #FF0000;"} Phương án B (đúng).\
[**Ⓒ**]{style="color: #0070C0;"} Phương án C. &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp; [**Ⓓ**]{style="color: #0070C0;"} Phương án D.
:::
```

#### (e) Thẻ Bài Tập Tự Luận
```markdown
::: {.callout-tip}
## Bài 1
**Tính giá trị các biểu thức sau:**\
a) $A = \frac{1}{2} + \frac{3}{4}$ &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp; b) $B = \left(-\frac{2}{3}\right)^2$
:::
```

#### (f) Huy Hiệu Kết Thúc & Bảng Đáp Án
```markdown
![](media/image125.png){width="0.55in"} **PHIẾU HỌC TẬP SỐ X TỔNG ÔN**

{{< pagebreak >}}

::: {custom-style="Title"}
**HƯỚNG DẪN ĐÁP SỐ**
:::

[**I. TRẮC NGHIỆM**]{style="color: #FF0000; font-weight: bold; font-size: 13pt;"}

| 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 |
|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|
| A | B | C | D | A | B | C | D | A | B |

[**II. TỰ LUẬN**]{style="color: #FF0000; font-weight: bold; font-size: 13pt;"}

**Bài 1:**
a) $A = \frac{5}{4}$ &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp; b) $B = \frac{4}{9}$
```

---

## 2. Mẫu Vàng: `academic-report-vn`

### 2.1 Thông Tin Chung
- **Mã định danh**: `academic-report-vn`
- **Loại văn bản áp dụng**: Báo cáo đề tài nghiên cứu khoa học, tài liệu kỹ thuật, báo cáo chuyên đề, văn bản quy chuẩn hành chính học thuật tại Việt Nam.
- **Đặc trưng thị giác**:
  - Khổ giấy A4, font Times New Roman / Palatino chuẩn mực, cấu trúc mục lục phân cấp (TOC) tự động.
  - Heading đánh số tự động (`number-sections: true`).
  - Bảng biểu chuẩn xuất bản Booktabs (viền ngang trên/dưới 1.5pt, viền header 0.5pt, không viền dọc, tự động căn giữa).
  - Tích hợp trích dẫn tài liệu tham khảo qua BibTeX (`bibliography: references.bib`) và liên kết chéo (@sec-*, @tbl-*, @eq-*).
  - Hộp ghi chú / điểm cốt lõi với Callout Blocks chuẩn.

### 2.2 Đường Dẫn Bộ Khung
- **Thư mục gốc**: `quarto-demo/`
- **File QMD mẫu**: `quarto-demo/document.qmd`
- **Reference Doc**: `quarto-demo/custom_vn_template.docx`
- **Script Polish OpenXML**: `quarto-demo/polish_docx.py`
- **Tài liệu tham khảo**: `quarto-demo/references.bib`

### 2.3 Lệnh Build Chuẩn
```bash
# Trong thư mục tài liệu mới:
quarto render <ten_file>.qmd --to docx
python3 polish_docx.py <ten_file>.docx
```

### 2.4 Hợp Đồng Cấu Trúc Bắt Buộc (Structural Contract)

#### (a) YAML Front-matter
```yaml
---
title: "TIÊU ĐỀ TÀI LIỆU HOẶC BÁO CÁO NCKH"
subtitle: "Tiêu đề phụ / Đơn vị thực hiện"
author:
  - name: "Tên Tác Giả"
    affiliation: "Cơ Quan / Đơn Vị"
    email: "email@example.com"
date: today
lang: vi
format:
  docx:
    reference-doc: custom_vn_template.docx
    toc: true
    toc-depth: 3
    toc-title: "MỤC LỤC"
    number-sections: true
    highlight-style: github
bibliography: references.bib
---
```

#### (b) Phần Tóm Tắt & Từ Khóa
```markdown
# Tóm Tắt (Abstract)

Nội dung tóm tắt nghiên cứu hoặc báo cáo tổng quan ở đây...

**Từ khóa:** *Từ khóa 1, Từ khóa 2, Từ khóa 3.*

{{< pagebreak >}}
```

#### (c) Section Tiêu Đề Có Định Danh (Cross-referencing)
```markdown
# Giới Thiệu {#sec-intro}

Nội dung dẫn nhập... Như trình bày tại @sec-methods...

# Phương Pháp Nghiên Cứu {#sec-methods}
```

#### (d) Hộp Điểm Cốt Lõi (Callout Box)
```markdown
::: {.callout-note}
### Tiêu Đề Điểm Cốt Lõi
Nội dung nhấn mạnh quan trọng cần độc giả lưu ý...
:::
```

#### (e) Công Thức Toán Đánh Số
```markdown
$$
f(x) = \sum_{i=1}^n w_i x_i + b
$$ {#eq-linear-model}
```

#### (f) Bảng Dữ Liệu Chuẩn Booktabs
```markdown
## Bảng Kết Quả Thực Nghiệm

Chi tiết kết quả được mô tả tại @tbl-results.

| Phương Pháp | Độ Chính Xác | F1-Score | Thời Gian |
|:---|:---:|:---:|:---:|
| Baseline A | 85.2% | 0.82 | 45 ms |
| Phương pháp đề xuất | 94.8% | 0.93 | 18 ms |

: Kết quả đánh giá hiệu năng trên tập kiểm thử {#tbl-results}
```

---

## 3. Hướng Dẫn Thêm Mẫu Vàng Mới Vào Registry

Khi phát triển thành công một loại tài liệu mới (qua skill `docx-template-to-qmd` hoặc thiết kế độc lập) và muốn chuẩn hóa thành mẫu vàng để tái sử dụng, thực hiện theo 4 bước sau:

1. **Chuẩn hóa thư mục bộ khung**:
   - Đặt toàn bộ tài nguyên vào thư mục riêng (ví dụ: `goldens/<ten-mau>/` hoặc thư mục dự án chuẩn).
   - Bao gồm tối thiểu: file `.qmd` mẫu sạch, file `<ten-mau>_template.docx` (reference-doc chuẩn), file `polish_<ten-mau>_docx.py` (nếu có hậu xử lý), thư mục `media/` và file `README.md`.

2. **Kiểm tra tính độc lập và di động của Script Polish**:
   - Đảm bảo script polish nhận file `.docx` mục tiêu qua tham số dòng lệnh `sys.argv[1]`.
   - Không chứa hardcoded path tuyệt đối tới máy cục bộ của người tạo (sử dụng đường dẫn tương đối hoặc fallback tìm kiếm file template trong cùng thư mục).

3. **Trích xuất Hợp đồng Cấu trúc**:
   - Xác định danh sách các thẻ Div, Custom Style, Callout, cấu trúc bảng hoặc đánh dấu màu đặc thù mà script polish hoặc template dựa vào để xử lý.
   - Viết snippet code Markdown mẫu tương ứng cho từng khối.

4. **Đăng ký vào `registry.md`**:
   - Thêm một hàng vào bảng "Mục Lục Các Mẫu Vàng".
   - Tạo section chi tiết với đầy đủ 4 tiểu mục: Thông Tin Chung, Đường Dẫn Bộ Khung, Lệnh Build Chuẩn, và Hợp Đồng Cấu Trúc Bắt Buộc.
