# Hướng Dẫn Quarto Xuất File Word Chuẩn Văn Bản Tiếng Việt (Nghị Định 30/2020/NĐ-CP)

Dự án này là quy trình mẫu (Workflow) hoàn chỉnh sử dụng **Quarto CLI** kết hợp với **Microsoft Word Template** và script hậu xử lý tự động để xuất báo cáo khoa học, tiểu luận, luận văn sang định dạng `.docx` đạt 100% quy chuẩn thể thức văn bản hành chính & học thuật Việt Nam.

---

## 1. Cấu Trúc Thư Mục Dự Án

```text
quarto-demo/
├── document.qmd                 # File nguồn Quarto (nội dung chính)
├── references.bib               # File danh mục tài liệu tham khảo (BibTeX)
├── build_vn_standard_template.py # Script tạo template Word chuẩn Nghị định 30
├── polish_docx.py               # Script tự động căn chỉnh bảng biểu, lề, code block
├── custom_vn_template.docx      # File template Word mẫu đã được cấu hình
├── document.docx                # File Word thành phẩm hoàn hảo sau biên dịch
├── document.pdf                 # Bản xuất PDF trung gian để kiểm tra trực quan
└── README.md                    # Tài liệu hướng dẫn này
```

---

## 2. Tiêu Chuẩn Thể Thức Đã Cấu Hình

Dự án tuân thủ chặt chẽ **Nghị định 30/2020/NĐ-CP** và **TCVN 6909:2001**:

* **Khổ giấy:** A4 ($210 \times 297\text{ mm}$), hướng dọc (Portrait).
* **Căn lề chuẩn (Margins):**
  * Lề trên (Top): $2.0\text{ cm}$
  * Lề dưới (Bottom): $2.0\text{ cm}$
  * Lề trái (Left): $3.0\text{ cm}$ (để chừa khoảng trống đóng gáy sách/tập)
  * Lề phải (Right): $2.0\text{ cm}$
* **Phông chữ & Màu sắc:** Phông chữ chính thống **Times New Roman**, màu đen tuyệt đối (`#000000`).
* **Cỡ chữ & Kiểu chữ:**
  * Nội dung chính (Body Text): Cỡ $13.5\text{pt}$, chữ đứng, căn đều hai bên (**Justified**), thụt đầu dòng đoạn văn $1.0\text{ cm}$.
  * Tiêu đề cấp 1 (Heading 1): Cỡ $15\text{pt}$, in đậm đứng, cách trên $12\text{pt}$, cách dưới $6\text{pt}$.
  * Tiêu đề cấp 2 (Heading 2): Cỡ $14\text{pt}$, in đậm đứng, cách trên $9\text{pt}$, cách dưới $4\text{pt}$.
  * Tiêu đề cấp 3 (Heading 3): Cỡ $13.5\text{pt}$, in nghiêng đậm, cách trên $6\text{pt}$, cách dưới $3\text{pt}$.
* **Khoảng cách dòng & đoạn:** Dãn dòng $1.3\text{ lines}$, dãn cách đoạn văn `after = 6pt`.
* **Bảng biểu (Tables):** Định dạng chuẩn học thuật **Booktabs** (đường biên trên/dưới $1.5\text{pt}$, đường phân cách tiêu đề $0.5\text{pt}$), cỡ chữ $10\text{pt}$, các cột số liệu tự động căn giữa.
* **Mã nguồn (Code Blocks):** Phông `Consolas` $9.5\text{pt}$, căn trái, có khối thụt lề $1.0\text{ cm}$.

---

## 3. Lệnh Biên Dịch Nhanh (One-Click Build)

Chạy lệnh sau tại thư mục `quarto-demo`:

```bash
quarto render document.qmd && python3 polish_docx.py
```

### Các bước script thực hiện:
1. `quarto render document.qmd`: Pandoc biên dịch cú pháp Markdown, công thức toán LaTeX (`$...$`, `$$...$$`), trích dẫn `@vaswani2017attention`, bảng và đánh số mục tự động sang `document.docx` dựa trên `custom_vn_template.docx`.
2. `python3 polish_docx.py`: Tinh chỉnh trực tiếp OpenXML để mở rộng bảng biểu vừa khít lề trang giấy A4 ($16.0\text{ cm}$), chống ngắt dòng ngẫu nhiên và chuẩn hóa viền Booktabs.

---

## 4. Cách Sử Dụng Template Có Sẵn Của Trường / Cơ Quan

* **Cách 1 (Khuyên dùng):** Đặt file template của trường vào thư mục (ví dụ `mau_truong.docx`), rồi cập nhật dòng `reference-doc` trong phần đầu file `document.qmd`:
  ```yaml
  format:
    docx:
      reference-doc: mau_truong.docx
  ```
* **Cách 2:** Mở file `document.docx` trên Microsoft Word $\to$ Tab **Developer** $\to$ **Document Template** $\to$ Chọn file template $\to$ Tích chọn **"Automatically update document styles"** $\to$ Bấm **OK**.
