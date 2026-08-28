# OpenXML Cookbook & Hiện trạng Pipeline Quarto-to-Word

Tài liệu tra cứu kỹ thuật về cấu trúc OpenXML (DOCX), ranh giới năng lực giữa các tầng công cụ, catalog công thức (recipes) can thiệp OpenXML, danh sách cạm bẫy và cơ chế kế thừa `reference-doc` của Quarto/Pandoc trong dự án `quarto-2-word`.

---

## Mục lục

- [Môi trường thực thi](#môi-trường-thực-thi)
- [Phần 1 — Bảng ranh giới năng lực](#phần-1--bảng-ranh-giới-năng-lực)
- [Phần 2 — Catalog recipe can thiệp OpenXML](#phần-2--catalog-recipe-can-thiệp-openxml)
  - [2.1 Nhóm Trang & Section (Page & Section)](#21-nhóm-trang--section-page--section)
  - [2.2 Nhóm Văn bản & Định dạng Style (Text & Formatting)](#22-nhóm-văn-bản--định-dạng-style-text--formatting)
  - [2.3 Nhóm Bảng biểu & Lưới đáp án (Tables & Grids)](#23-nhóm-bảng-biểu--lưới-đáp-án-tables--grids)
  - [2.4 Nhóm Khung hộp sư phạm & Viền màu (Pedagogical Callout Boxes)](#24-nhóm-khung-hộp-sư-phạm--viền-màu-pedagogical-callout-boxes)
  - [2.5 Nhóm Hình ảnh, Header/Footer Package & Đóng gói Zip](#25-nhóm-hình-ảnh-headerfooter-package--đóng-gói-zip)
  - [2.6 Bảng tra cứu đơn vị đo & Hằng số OpenXML](#26-bảng-tra-cứu-đơn-vị-đo--hằng-số-openxml)
- [Phần 3 — Cạm bẫy thực tế trong can thiệp OpenXML](#phần-3--cạm-bẫy-thực-tế-trong-can-thiệp-openxml)
  - [3.1 Thứ tự thẻ con bắt buộc theo OOXML Schema](#31-thứ-tự-thẻ-con-bắt-buộc-theo-ooxml-schema)
  - [3.2 Quản lý Namespace XML và bẫy mất tiền tố](#32-quản-lý-namespace-xml-và-bẫy-mất-tiền-tố)
  - [3.3 Khai báo Part mới trong `[Content_Types].xml`](#33-khai-báo-part-mới-trong-content_typesxml)
  - [3.4 Phạm vi Relationship ID (`rId`) và nguy cơ xung đột](#34-phạm-vi-relationship-id-rid-và-nguy-cơ-xung-đột)
  - [3.5 Trích xuất và nhúng Media vào `word/media/`](#35-trích-xuất-và-nhúng-media-vào-wordmedia)
  - [3.6 Cơ chế nén Zip và đường dẫn POSIX](#36-cơ-chế-nén-zip-và-đường-dẫn-posix)
  - [3.7 Sự phụ thuộc chuỗi văn bản thô (String Literals)](#37-sự-phụ-thuộc-chuỗi-văn-bản-thô-string-literals)
- [Phần 4 — Quarto xử lý `reference-doc` & Giới hạn thực tế của pipeline](#phần-4--quarto-xử-lý-reference-doc--giới-hạn-thực-tế-của-pipeline)
  - [4.1 Bản chất của file template trong repo](#41-bản-chất-của-file-template-trong-repo)
  - [4.2 Bảng style Pandoc 3.1.3 phát ra vs Template định nghĩa](#42-bảng-style-pandoc-313-phát-ra-vs-template-định-nghĩa)
  - [4.3 Các yếu tố trong template bị Pandoc bỏ qua](#43-các-yếu-tố-trong-template-bị-pandoc-bỏ-qua)
  - [4.4 Giới hạn thực tế của pipeline hiện tại (`aaa.docx` vs `homework.docx`)](#44-giới-hạn-thực-tế-của-pipeline-hiện-tại-aaadocx-vs-homeworkdocx)
- [Phần 5 — Module Lõi Chuẩn Hóa `tools/openxml_core.py`](#phần-5--module-lõi-chuẩn-hóa-toolsopenxml_corepy)
  - [5.1 Động lực & Nguyên lý thiết kế](#51-động-lực--nguyên-lý-thiết-kế)
  - [5.2 Bảng tra cứu API của `tools/openxml_core.py`](#52-bảng-tra-cứu-api-của-toolsopenxml_corepy)
  - [5.3 Cấu trúc tái cấu trúc các script Polish mẫu](#53-cấu-trúc-tái-cấu-trúc-các-script-polish-mẫu)
- [Phần 6 — Pandoc Lua Filter Chuẩn Hóa AST sang OpenXML `tools/filters/custom_styles.lua`](#phần-6--pandoc-lua-filter-chuẩn-hóa-ast-sang-openxml-toolsfilterscustom_styleslua)
  - [6.1 Vai trò & Nguyên lý can thiệp ở Tầng 3](#61-vai-trò--nguyên-lý-can-thiệp-ở-tầng-3)
  - [6.2 Bảng quy tắc ánh xạ Div, Span và Table](#62-bảng-quy-tắc-ánh-xạ-div-span-và-table)
  - [6.3 Hướng dẫn tích hợp vào Quarto / Pandoc Pipeline](#63-hướng-dẫn-tích-hợp-vào-quarto--pandoc-pipeline)
- [Phần 7 — Chưa kiểm chứng được](#phần-7--chưa-kiểm-chứng-được)

---

## Môi trường thực thi

Tất cả script và quy trình can thiệp OpenXML trong repo này vận hành trên môi trường với các ràng buộc cố định:

- **Công cụ hệ thống:**
  - `quarto`: phiên bản `1.10.18`
  - `pandoc`: phiên bản `3.1.3` (tích hợp hoặc đi kèm Quarto)
  - `libreoffice` / `soffice`: dùng để chuyển đổi `.docx` sang `.pdf` phục vụ visual regression testing
  - `pdftoppm`: chuyển đổi `.pdf` thành `.png` để đối chiếu từng trang
  - `python`: `python3` (CPython 3.10+)
- **Ràng buộc thư viện Python:**
  - Môi trường Python **CHỈ CÓ THƯ VIỆN `PIL` (Pillow)**.
  - **HOÀN TOÀN KHÔNG CÓ:** `numpy`, `lxml`, `python-docx`, `skimage`, `cv2`.
  - Mọi thao tác xử lý OpenXML bắt buộc phải sử dụng thư viện chuẩn của Python: `xml.etree.ElementTree`, `zipfile`, `os`, `shutil`, `re`.

---

## Phần 1 — Bảng ranh giới năng lực

Bảng phân định phương thức kỹ thuật để đạt được từng yêu cầu định dạng tài liệu Word từ Quarto.
Các ký hiệu phương thức (đường đạt được):
- **(a)** YAML front-matter của Quarto
- **(b)** `reference-doc` (`word/styles.xml`, `word/settings.xml`, template docx)
- **(c)** Lua filter (Pandoc AST filter)
- **(d)** Hậu xử lý OpenXML bằng Python (`xml.etree.ElementTree` + `zipfile`)
- **(e)** Không làm được trong pipeline hiện tại

| # | Hạng mục định dạng | Đường đạt được | Bằng chứng trong repo (`file:dòng`) | Vì sao (b) không đủ và phải dùng (d) |
|---|---|---|---|---|
| 1 | **Lề trang & Khổ giấy** (Page Margins & Size) | **(b)**, **(d)** | `quarto-homework/polish_homework_docx.py:421-428` (`pgMar`, `pgSz`), `quarto-homework/homework.qmd:4` (gọi `reference-doc`) | Template `reference-doc` có thể chứa kích thước lề trong `sectPr`, nhưng Pandoc 3.1.3 có thể áp dụng lề mặc định hoặc không đảm bảo đồng nhất lề 2.0cm (1134 dxa) và khoảng cách header/footer 0.71cm (403 dxa) trên mọi phiên bản. Python can thiệp trực tiếp `<w:sectPr>` để cố định chính xác tuyệt đối. |
| 2 | **Font chữ & Cỡ chữ** (Font Family & Size) | **(b)**, **(d)** | `quarto-homework/homework_template.docx` (`word/styles.xml`), `quarto-demo/polish_docx.py:173-189` | (b) quản lý font/size cho toàn bộ văn bản thông qua style `Normal`, `BodyText` (Palatino Linotype 12pt). Tuy nhiên, (b) không thể ép kiểu riêng biệt cho từng ô bảng (ví dụ ép ô bảng sang Times New Roman 10pt trong báo cáo học thuật) mà không làm đổi style cha; do đó (d) quét từng thẻ `<w:tc>` để ghi đè `<w:rFonts>` và `<w:sz>`. |
| 3 | **Heading** (Tiêu đề các cấp) | **(a)**, **(b)**, **(d)** | `quarto-homework/homework.qmd:18,38` (Markdown `#`, `##`), `quarto-homework/polish_homework_docx.py:444-489` | (a) và (b) sinh ra Heading 1..9 chuẩn. Nhưng tài liệu sư phạm đòi hỏi đổi màu động theo ngữ cảnh (ví dụ: mục "1. Nhân, chia...", "I. TRẮC NGHIỆM" tô màu đỏ `FF0000` 12.5pt; mục "Phần cơ bản" tô màu xanh lá `008000` 12pt). (b) không thể phân nhánh màu sắc dựa trên nội dung chuỗi tiêu đề. |
| 4 | **Căn đều & Thụt dòng** (Alignment & Indentation) | **(b)**, **(d)** | `quarto-demo/polish_docx.py:157-167` (`jc`, `ind`), `quarto-homework/homework_template.docx` (`styles.xml`) | (b) áp dụng căn lề mặc định cho đoạn văn (`w:jc val="left"`). Tuy nhiên đối với bảng biểu, Pandoc thường áp dụng style kế thừa chứa `w:ind` (thụt đầu dòng) làm lệch tâm chữ trong cell. (d) cần thiết để xóa bỏ thẻ `<w:ind>` và căn lề riêng biệt (cột 0 căn trái, các cột dữ liệu còn lại căn giữa). |
| 5 | **Dãn dòng & Khoảng cách đoạn** (Line & Paragraph Spacing) | **(b)**, **(d)** | `quarto-homework/polish_homework_docx.py:433-440` (ép 1.3 lines), `quarto-demo/polish_docx.py:150-155` (ép 240/40/40) | (b) chỉ thiết lập dãn dòng tĩnh ở mức style. Trong thực tế, Pandoc chèn các đoạn văn rời rạc hoặc dãn dòng không đồng nhất giữa thân bài và bảng biểu. (d) duyệt toàn bộ `<w:p>` để ép `line="260" lineRule="auto"` (1.3 lines) cho phiếu bài tập, và `line="240"` với `before="40" after="40"` cho ô bảng. |
| 6 | **Header & Footer** (Đầu trang & Chân trang) | **(d)**, *(b) không nhận* | `quarto-homework/polish_homework_docx.py:29-286, 723-780` (`header1.xml`, `footer1.xml`), `quarto-homework/homework_template.docx` | **(b) hoàn toàn thất bại:** Pandoc 3.1.3 bỏ qua toàn bộ phần Header/Footer có trong `reference-doc` nếu file `.qmd` không có cấu hình tương thích. Cách duy nhất là (d) tự tạo `header1.xml`/`footer1.xml`, đăng ký quan hệ trong `document.xml.rels`, định nghĩa trong `[Content_Types].xml` và nối ID vào `<w:sectPr>`. |
| 7 | **Số trang tự động** (Page Numbering) | **(d)**, *(b) không nhận* | `quarto-homework/polish_homework_docx.py:138-147` (`<w:fldSimple w:instr="PAGE">`) | Do Pandoc không kế thừa Header/Footer từ template (b), việc chèn trường số trang động (`w:fldSimple` chứa mã `PAGE`) bắt buộc phải thực hiện qua (d) khi khởi tạo XML header/footer. |
| 8 | **Bảng: Viền, Độ rộng, Màu nền** (Table Borders, Width, Shading) | **(a)**, **(d)**, *(b) rất hạn chế* | `quarto-demo/document.qmd:70-82`, `quarto-demo/polish_docx.py:35-144`, `quarto-homework/polish_homework_docx.py:288-397` | (b) thông qua `TableGrid` chỉ tạo được viền lưới cơ bản. Không thể tạo chuẩn Booktabs (viền trên/dưới 1.5pt đen, viền giữa 0.5pt, viền dọc rỗng) hoặc tô màu xen kẽ/tô màu header (`F9FAFB` hoặc `0D87D3`), cũng không thể cố định chiều rộng tuyệt đối từng cột (ví dụ 3000/1500/1500/1400/1670 dxa). (d) can thiệp sâu vào `<w:tblPr>`, `<w:tblGrid>`, `<w:tblBorders>`, `<w:tcMar>`, `<w:shd>`. |
| 9 | **Khung / Hộp có viền màu** (Callout / Theoretical / Question Boxes) | **(d)**, *(a/b) không đạt chuẩn* | `quarto-homework/polish_homework_docx.py:534-577` (Khung lý thuyết Cyan), `quarto-homework/polish_homework_docx.py:579-688` (Khung câu hỏi viền xanh) | Quarto Callout (`::: {.callout-note}`) khi render sang Word bị biến thành blockquote hoặc bảng đơn điệu. Để tạo khung lý thuyết viền Cyan `00B0F0` 1.5pt hoặc khung câu hỏi có thanh tiêu đề nền xanh `0D87D3` chữ vàng `FFFF00`, (d) tìm các bảng tương ứng và tái cấu trúc toàn bộ XML. |
| 10 | **Hình ảnh & Vị trí hiển thị** (Images & Inline / Anchor Positioning) | **(a)**, **(d)** | `quarto-homework/homework.qmd:12`, `quarto-homework/polish_homework_docx.py:48-69, 725-731` | (a) chỉ hỗ trợ chèn ảnh inline (`<wp:inline>`). Không hỗ trợ neo vị trí tuyệt đối (`<wp:anchor>`) hay nhúng icon trực tiếp vào header/footer. (d) giải nén media từ file mẫu, ghi vào `word/media/`, khai báo drawing ML trong header/footer XML. |
| 11 | **Công thức toán học OMML** (Math Formulas: `<m:oMath>`) | **(a)** | `quarto-homework/homework.qmd:19-20` (`$x^2$`, `$$\frac{a}{b}$$`), `docs/_recon/original-vs-output-raw.md:41` | (a) Pandoc 3.1.3 tích hợp sẵn bộ chuyển đổi LaTeX Math sang OMML (`<m:oMath>` / `<ns5:oMath>`). Hoạt động hoàn hảo qua cú pháp Markdown `$`, sinh ra 258 thẻ oMath trong `homework.docx`. (d) chỉ cần bảo toàn không làm vỡ cấu trúc OMML. |
| 12 | **Màu chữ** (Font Color) | **(b)**, **(d)** | `quarto-homework/polish_homework_docx.py:459` (`FF0000`), `quarto-homework/polish_homework_docx.py:480` (`008000`), `quarto-demo/polish_docx.py:186` (`000000`) | (b) quy định màu cố định theo từng Style trong `styles.xml`. Khi cần đổi màu động theo biểu thức logic, điều kiện nội dung hoặc màu chữ đặc thù trong bảng, (d) can thiệp trực tiếp thẻ `<w:color w:val="HEX"/>` trong `<w:rPr>`. |
| 13 | **Kiểm soát ngắt trang bảng** (`cantSplit`, `keepNext`, `tblHeader`) | **(d)**, *(b) không hỗ trợ trên bảng* | `quarto-demo/polish_docx.py:114-118`, `quarto-homework/polish_homework_docx.py:317, 359, 610` | Pandoc xuất bảng Word mặc định KHÔNG chèn `<w:cantSplit/>` (chống gãy hàng qua trang) và `<w:tblHeader/>` (lặp lại tiêu đề bảng ở trang mới). `styles.xml` (b) không thể cấu hình thuộc tính hàng bảng (`trPr`). Bắt buộc dùng (d) để chèn các thẻ này vào từng `<w:trPr>`. |
| 14 | **Section Break & Nhiều phân vùng** (Section Breaks) | **(d)**, *(a) rất hạn chế, (c) làm được một phần* | `quarto-homework/polish_homework_docx.py:408-429` (`sectPr` cấp tài liệu) | Quarto/Pandoc mặc định chỉ xuất 1 section duy nhất ở cuối file (`body > sectPr`). Nếu muốn ngắt section giữa tài liệu để đổi hướng trang (Landscape/Portrait) hoặc đổi header/footer từng chương, cần dùng (c) Lua filter hoặc (d) chèn `<w:pPr><w:sectPr>...</w:sectPr></w:pPr>`. |

---

## Phần 2 — Catalog recipe can thiệp OpenXML

Tập hợp 25 công thức (recipes) can thiệp OpenXML đã được kiểm chứng trực tiếp từ 2 script:
- `quarto-homework/polish_homework_docx.py` (ký hiệu **HW**): Xử lý phiếu bài tập toán sư phạm.
- `quarto-demo/polish_docx.py` (ký hiệu **DEMO**): Xử lý báo cáo học thuật chuẩn Booktabs.

---

### 2.1 Nhóm Trang & Section (Page & Section)

#### Recipe 1 — Header 2 cột: icon sách inline + tiêu đề phiếu + số trang tự động
- **Phạm vi:** `HW`
- **Nó làm gì:** Tạo bảng ẩn 2 cột trong header (`word/header1.xml`):
  - Cột trái: Chứa icon cuốn sách inline (kích thước $450.000 \times 225.000$ EMU) và dòng chữ thương hiệu "PHIẾU BÀI TẬP TOÁN 7 CÔ LINH ORI" (Palatino Linotype, 10.5pt `sz=21`, in đậm, màu xanh `0000CC`).
  - Cột phải: Chữ "Trang " + trường số trang động `<w:fldSimple w:instr="PAGE">` (10pt `sz=20`, màu xanh `0000CC`) + ảnh dải sọc xéo ($1.000.000 \times 200.000$ EMU).
  - Có đường kẻ đáy màu xanh `0000CC` 0.75pt (`sz=6`).
- **Địa chỉ:** `quarto-homework/polish_homework_docx.py:29-182` (hàm `build_pristine_header_xml`); ghi ra file tại `quarto-homework/polish_homework_docx.py:734-737`.
- **Snippet copy-paste được:**
  ```xml
  <w:hdr xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"
         xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"
         xmlns:wp="http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing"
         xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main"
         xmlns:pic="http://schemas.openxmlformats.org/drawingml/2006/picture">
    <w:tbl>
      <w:tblPr>
        <w:tblW w:w="9600" w:type="dxa"/>
        <w:jc w:val="center"/>
        <w:tblBorders>
          <w:bottom w:val="single" w:sz="6" w:space="0" w:color="0000CC"/>
        </w:tblBorders>
      </w:tblPr>
      <w:tblGrid>
        <w:gridCol w:w="6800"/>
        <w:gridCol w:w="2800"/>
      </w:tblGrid>
      <w:tr>
        <w:trPr><w:cantSplit/></w:trPr>
        <w:tc>
          <w:tcPr><w:tcW w:w="6800" w:type="dxa"/></w:tcPr>
          <w:p>
            <w:r>
              <w:drawing>
                <wp:inline distT="0" distB="0" distL="0" distR="0">
                  <wp:extent cx="450000" cy="225000"/>
                  <wp:docPr id="1" name="BookIcon"/>
                  <a:graphic>
                    <a:graphicData uri="http://schemas.openxmlformats.org/drawingml/2006/picture">
                      <pic:pic>
                        <pic:nvPicPr><pic:cNvPr id="1" name="BookIcon"/></pic:nvPicPr>
                        <pic:blipFill>
                          <a:blip r:embed="rId1"/>
                          <a:stretch><a:fillRect/></a:stretch>
                        </pic:blipFill>
                        <pic:spPr>
                          <a:xfrm><a:off x="0" y="0"/><a:ext cx="450000" cy="225000"/></a:xfrm>
                          <a:prstGeom prst="rect"><a:avLst/></a:prstGeom>
                        </pic:spPr>
                      </pic:pic>
                    </a:graphicData>
                  </a:graphic>
                </wp:inline>
              </w:drawing>
            </w:r>
            <w:r>
              <w:rPr>
                <w:rFonts w:ascii="Palatino Linotype" w:hAnsi="Palatino Linotype"/>
                <w:b/><w:color w:val="0000CC"/><w:sz w:val="21"/>
              </w:rPr>
              <w:t xml:space="preserve">  PHIẾU BÀI TẬP TOÁN 7 CÔ LINH ORI</w:t>
            </w:r>
          </w:p>
        </w:tc>
        <w:tc>
          <w:tcPr><w:tcW w:w="2800" w:type="dxa"/></w:tcPr>
          <w:p>
            <w:pPr><w:jc w:val="right"/></w:pPr>
            <w:fldSimple w:instr="PAGE">
              <w:r>
                <w:rPr>
                  <w:rFonts w:ascii="Palatino Linotype" w:hAnsi="Palatino Linotype"/>
                  <w:b/><w:color w:val="0000CC"/><w:sz w:val="20"/>
                </w:rPr>
                <w:t>1</w:t>
              </w:r>
            </w:fldSimple>
          </w:p>
        </w:tc>
      </w:tr>
    </w:tbl>
  </w:hdr>
  ```
- **Khi nào cần dùng:** Khi Quarto không tạo header hoặc Pandoc bỏ qua header từ reference-doc; cần chèn header chuẩn nhận diện thương hiệu kèm số trang tự động.

#### Recipe 2 — Footer 2 cột: tiêu đề phiếu tùy biến + dải sọc thương hiệu
- **Phạm vi:** `HW`
- **Nó làm gì:** Tạo bảng ẩn 2 cột ở chân trang (`word/footer1.xml`):
  - Cột trái: Chuỗi tiêu đề phiếu `sheet_title` (mặc định "Toán 7 - Phiếu bài tập", màu xám `#666666`, cỡ 9pt `sz=18`).
  - Cột phải: Ảnh inline FooterPattern ($1.000.000 \times 150.000$ EMU).
  - Có đường kẻ đỉnh màu xanh `0000CC` 0.75pt (`sz=6`).
- **Địa chỉ:** `quarto-homework/polish_homework_docx.py:184-286` (hàm `build_pristine_footer_xml`); ghi ra file tại `quarto-homework/polish_homework_docx.py:739-741`.
- **Snippet copy-paste được:**
  ```xml
  <w:ftr xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"
         xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"
         xmlns:wp="http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing"
         xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main"
         xmlns:pic="http://schemas.openxmlformats.org/drawingml/2006/picture">
    <w:tbl>
      <w:tblPr>
        <w:tblW w:w="9600" w:type="dxa"/>
        <w:jc w:val="center"/>
        <w:tblBorders>
          <w:top w:val="single" w:sz="6" w:space="0" w:color="0000CC"/>
        </w:tblBorders>
      </w:tblPr>
      <w:tblGrid>
        <w:gridCol w:w="6000"/>
        <w:gridCol w:w="3600"/>
      </w:tblGrid>
      <w:tr>
        <w:trPr><w:cantSplit/></w:trPr>
        <w:tc>
          <w:tcPr><w:tcW w:w="6000" w:type="dxa"/></w:tcPr>
          <w:p>
            <w:r>
              <w:rPr>
                <w:rFonts w:ascii="Palatino Linotype" w:hAnsi="Palatino Linotype"/>
                <w:color w:val="666666"/><w:sz w:val="18"/>
              </w:rPr>
              <w:t xml:space="preserve">Toán 7 - Phiếu bài tập</w:t>
            </w:r>
          </w:p>
        </w:tc>
        <w:tc>
          <w:tcPr><w:tcW w:w="3600" w:type="dxa"/></w:tcPr>
          <w:p>
            <w:pPr><w:jc w:val="right"/></w:pPr>
            <w:r>
              <w:drawing>
                <wp:inline distT="0" distB="0" distL="0" distR="0">
                  <wp:extent cx="1000000" cy="150000"/>
                  <wp:docPr id="3" name="FooterPattern"/>
                  <a:graphic>
                    <a:graphicData uri="http://schemas.openxmlformats.org/drawingml/2006/picture">
                      <pic:pic>
                        <pic:nvPicPr><pic:cNvPr id="3" name="FooterPattern"/></pic:nvPicPr>
                        <pic:blipFill>
                          <a:blip r:embed="rId1"/>
                          <a:stretch><a:fillRect/></a:stretch>
                        </pic:blipFill>
                        <pic:spPr>
                          <a:xfrm><a:off x="0" y="0"/><a:ext cx="1000000" cy="150000"/></a:xfrm>
                          <a:prstGeom prst="rect"><a:avLst/></a:prstGeom>
                        </pic:spPr>
                      </pic:pic>
                    </a:graphicData>
                  </a:graphic>
                </wp:inline>
              </w:drawing>
            </w:r>
          </w:p>
        </w:tc>
      </w:tr>
    </w:tbl>
  </w:ftr>
  ```
- **Khi nào cần dùng:** Khi tài liệu cần footer cố định mang thông tin chủ đề bài học và họa tiết chân trang đồng nhất.

#### Recipe 3 — Ép lề trang 2cm, offset header/footer 0.71cm, neo Header1/Footer1 vào sectPr
- **Phạm vi:** `HW`
- **Nó làm gì:** Duyệt `<w:sectPr>` trong `word/document.xml`, gỡ bỏ mọi header/footer reference cũ, chèn 2 thẻ `<w:headerReference w:type="default" r:id="rIdHeader1"/>` và `<w:footerReference w:type="default" r:id="rIdFooter1"/>`. Đồng thời ép lề `<w:pgMar>` 4 hướng về 1134 dxa (2.0 cm), header/footer về 403 dxa (0.71 cm).
- **Địa chỉ:** `quarto-homework/polish_homework_docx.py:408-429`.
- **Snippet copy-paste được:**
  ```python
  for sectPr in root.iter(w_tag('sectPr')):
      for h in list(sectPr.findall(w_tag('headerReference'))):
          sectPr.remove(h)
      for f in list(sectPr.findall(w_tag('footerReference'))):
          sectPr.remove(f)

      hRef = ET.Element(w_tag('headerReference'))
      hRef.set(w_tag('type'), 'default')
      hRef.set(r_tag('id'), 'rIdHeader1')
      sectPr.insert(0, hRef)

      fRef = ET.Element(w_tag('footerReference'))
      fRef.set(w_tag('type'), 'default')
      fRef.set(r_tag('id'), 'rIdFooter1')
      sectPr.insert(1, fRef)

      pgMar = sectPr.find(w_tag('pgMar'))
      if pgMar is None:
          pgMar = ET.SubElement(sectPr, w_tag('pgMar'))
      pgMar.set(w_tag('top'), '1134')
      pgMar.set(w_tag('bottom'), '1134')
      pgMar.set(w_tag('left'), '1134')
      pgMar.set(w_tag('right'), '1134')
      pgMar.set(w_tag('header'), '403')
      pgMar.set(w_tag('footer'), '403')
  ```
- **Khi nào cần dùng:** Khi Quarto xuất docx có lề mặc định 1 inch (1440 dxa) không khớp quy chuẩn in ấn 2.0 cm, hoặc cần kích hoạt hiển thị `header1.xml`/`footer1.xml` mới tạo.

---

### 2.2 Nhóm Văn bản & Định dạng Style (Text & Formatting)

#### Recipe 4 — Ép line-height mọi đoạn văn về 1.3 lines (260 twips, lineRule=auto)
- **Phạm vi:** `HW`
- **Nó làm gì:** Quét toàn bộ `<w:p>`, đảm bảo có `<w:pPr>`, nếu chưa có thuộc tính `line` trong `<w:spacing>` thì thiết lập `line="260"` và `lineRule="auto"` (tương đương 1.3 lần dãn dòng đơn).
- **Địa chỉ:** `quarto-homework/polish_homework_docx.py:433-440`.
- **Snippet copy-paste được:**
  ```python
  for p in root.iter(w_tag('p')):
      pPr = p.find(w_tag('pPr'))
      if pPr is None:
          pPr = ET.Element(w_tag('pPr'))
          p.insert(0, pPr)
      sp = pPr.find(w_tag('spacing'))
      if sp is None:
          sp = ET.SubElement(pPr, w_tag('spacing'))
      if 'line' not in sp.attrib:
          sp.set(w_tag('line'), '260')
          sp.set(w_tag('lineRule'), 'auto')
  ```
- **Khi nào cần dùng:** Khi văn bản Word xuất ra bị dính dòng (1.0 line / 240 dxa hoặc 1.15 line / 276 dxa), cần dãn dòng 1.3 lines để thoáng mắt và chừa khoảng trống chấm bài.

#### Recipe 5 — Tô đỏ tiêu đề mục chính (12.5pt) khi đoạn bắt đầu bằng mẫu chuỗi đặc trưng
- **Phạm vi:** `HW`
- **Nó làm gì:** Kiểm tra văn bản text của đoạn có bắt đầu bằng tiền tố mục lớn (ví dụ `"1. Nhân, chia"`, `"I. TRẮC NGHIỆM"`, `"III. BTVN"`). Nếu khớp: gán khoảng cách đoạn `before="120" after="50"`, đổi màu chữ sang đỏ `#FF0000`, in đậm `<w:b/>`, và đặt cỡ chữ 12.5pt (`sz="25"`).
- **Địa chỉ:** `quarto-homework/polish_homework_docx.py:444-465`.
- **Snippet copy-paste được:**
  ```python
  p_text = "".join(p.itertext()).strip()
  red_prefixes = ["1. Nhân, chia", "2. Tính chất", "1. Định nghĩa", "2. Các quy tắc",
                  "I. Bài tập trắc nghiệm", "II. Bài tập tự luận", 
                  "III. Bài tập về nhà", "I. TRẮC NGHIỆM", "II. TỰ LUẬN", "III. BTVN"]
  if any(p_text.startswith(pref) for pref in red_prefixes):
      sp.set(w_tag('before'), '120')
      sp.set(w_tag('after'), '50')
      for r in p.findall(w_tag('r')):
          rPr = r.find(w_tag('rPr'))
          if rPr is None:
              rPr = ET.Element(w_tag('rPr'))
              r.insert(0, rPr)
          color = rPr.find(w_tag('color'))
          if color is None:
              color = ET.SubElement(rPr, w_tag('color'))
          color.set(w_tag('val'), 'FF0000')
          if rPr.find(w_tag('b')) is None:
              ET.SubElement(rPr, w_tag('b'))
          sz = rPr.find(w_tag('sz'))
          if sz is None:
              sz = ET.SubElement(rPr, w_tag('sz'))
          sz.set(w_tag('val'), '25')
  ```
- **Khi nào cần dùng:** Khi Quarto không hỗ trợ cú pháp đánh dấu tiêu đề màu sắc theo phân loại sư phạm mà chỉ render ra Heading thông thường.

#### Recipe 6 — Tô xanh lá tiêu đề phân mục con "Phần cơ bản / nâng cao" (12pt)
- **Phạm vi:** `HW`
- **Nó làm gì:** Tương tự Recipe 5, nhưng nhận diện chuỗi `"a) Phần cơ bản"`, `"b) Phần nâng cao"` để gán khoảng cách `before="80" after="40"`, màu xanh lá `#008000`, in đậm, cỡ chữ 12pt (`sz="24"`).
- **Địa chỉ:** `quarto-homework/polish_homework_docx.py:467-489`.
- **Snippet copy-paste được:**
  ```python
  green_prefixes = ["a) Phần cơ bản", "b) Phần nâng cao", "a) Cơ bản", "b) Nâng cao"]
  if any(p_text.startswith(pref) for pref in green_prefixes):
      sp.set(w_tag('before'), '80')
      sp.set(w_tag('after'), '40')
      for r in p.findall(w_tag('r')):
          rPr = r.find(w_tag('rPr'))
          if rPr is None:
              rPr = ET.Element(w_tag('rPr'))
              r.insert(0, rPr)
          color = rPr.find(w_tag('color'))
          if color is None:
              color = ET.SubElement(rPr, w_tag('color'))
          color.set(w_tag('val'), '008000')
          if rPr.find(w_tag('b')) is None:
              ET.SubElement(rPr, w_tag('b'))
          sz = rPr.find(w_tag('sz'))
          if sz is None:
              sz = ET.SubElement(rPr, w_tag('sz'))
          sz.set(w_tag('val'), '24')
  ```
- **Khi nào cần dùng:** Phân cấp trực quan giữa đề mục chính (đỏ) và nhánh bài tập con (xanh lá).

#### Recipe 24 — Ép Run trong ô bảng: Times New Roman 10pt (`sz=20`), màu đen, in đậm hàng 0
- **Phạm vi:** `DEMO`
- **Nó làm gì:** Duyệt toàn bộ `<w:r>` bên trong ô bảng, thiết lập font Times New Roman, cỡ 10pt (`sz="20"` và `szCs="20"`), màu chữ đen `#000000`. Riêng các ô thuộc hàng đầu tiên (`is_first_row`), chèn thẻ `<w:b/>` để in đậm.
- **Địa chỉ:** `quarto-demo/polish_docx.py:173-189`.
- **Snippet copy-paste được:**
  ```python
  for r in p.findall(w_tag('r')):
      rPr = r.find(w_tag('rPr'))
      if rPr is None:
          rPr = ET.SubElement(r, w_tag('rPr'))
      
      sz = rPr.find(w_tag('sz'))
      if sz is None:
          sz = ET.SubElement(rPr, w_tag('sz'))
      sz.set(w_tag('val'), '20')
      szCs = rPr.find(w_tag('szCs'))
      if szCs is None:
          szCs = ET.SubElement(rPr, w_tag('szCs'))
      szCs.set(w_tag('val'), '20')
      
      color = rPr.find(w_tag('color'))
      if color is None:
          color = ET.SubElement(rPr, w_tag('color'))
      color.set(w_tag('val'), '000000')

      if is_first_row:
          b = rPr.find(w_tag('b'))
          if b is None:
              ET.SubElement(rPr, w_tag('b'))
  ```
- **Khi nào cần dùng:** Khi Quarto xuất bảng dữ liệu nhưng áp dụng font thân bài (ví dụ 12pt), khiến bảng bị phình to, tràn trang. Ép về 10pt chuẩn bảng học thuật.

---

### 2.3 Nhóm Bảng biểu & Lưới đáp án (Tables & Grids)

#### Recipe 7 — Căn giữa + đặt width 9600 dxa cho mọi bảng trong thân bài
- **Phạm vi:** `HW`
- **Nó làm gì:** Duyệt toàn bộ `<w:tbl>` trong body, thiết lập `<w:tblW w:w="9600" w:type="dxa"/>` và căn giữa `<w:jc w:val="center"/>`.
- **Địa chỉ:** `quarto-homework/polish_homework_docx.py:502-511`.
- **Snippet copy-paste được:**
  ```python
  for tbl in root.iter(w_tag('tbl')):
      tblPr = tbl.find(w_tag('tblPr'))
      if tblPr is None:
          tblPr = ET.Element(w_tag('tblPr'))
          tbl.insert(0, tblPr)
      tblW = tblPr.find(w_tag('tblW'))
      if tblW is None:
          tblW = ET.SubElement(tblPr, w_tag('tblW'))
      tblW.set(w_tag('w'), '9600')
      tblW.set(w_tag('type'), 'dxa')
      jc = tblPr.find(w_tag('jc'))
      if jc is None:
          jc = ET.SubElement(tblPr, w_tag('jc'))
      jc.set(w_tag('val'), 'center')
  ```
- **Khi nào cần dùng:** Đồng bộ độ rộng toàn bộ bảng trong phiếu bài tập vừa khít lề trang 2.0cm ($21.0 - 4.0 = 17.0\text{ cm} \approx 9600\text{ dxa}$).

#### Recipe 8 — Tái cấu trúc bảng đáp án trắc nghiệm thành lưới 10 cột có header xanh
- **Phạm vi:** `HW`
- **Nó làm gì:** Phát hiện bảng có ô chứa chữ "Câu" hoặc "Bài", trích xuất các cặp câu-đáp án (ví dụ `1: A, 2: B...`), sau đó thay thế hoàn toàn bảng cũ bằng bảng XML mới gồm 10 cột đều nhau (mỗi cột 960 dxa):
  - Hàng 1 (Tiêu đề số câu): Nền xanh `#0D87D3`, chữ trắng in đậm 12pt (`sz="24"`), căn giữa.
  - Hàng 2 (Đáp án A/B/C/D): Nền xanh nhạt `#E0F2FE`, chữ xanh `#0D87D3` in đậm 12pt, căn giữa.
  - Viền ngoài xanh `#0D87D3` 1pt (`sz="8"`), không có viền trong.
- **Địa chỉ:** `quarto-homework/polish_homework_docx.py:288-397` (hàm `make_answer_table_xml`), áp dụng tại `quarto-homework/polish_homework_docx.py:513-524`.
- **Snippet copy-paste được:**
  ```python
  def make_answer_table_xml(answers):
      num_cols = 10
      col_w = 960
      # Tạo bảng w:tbl với tblW=9600, jc=center, tblBorders viền xanh 0D87D3 sz=8
      # Hàng 1: cantSplit, tcPr/shd fill=0D87D3, text trắng FFFFFF bold 12pt
      # Hàng 2: cantSplit, tcPr/shd fill=E0F2FE, text xanh 0D87D3 bold 12pt
      # Trả về XML string hoàn chỉnh để parse thành Element thay thế bảng cũ
  ```
- **Khi nào cần dùng:** Khi phiếu bài tập trắc nghiệm cần bảng chấm đáp án chuyên nghiệp 10 cột nhỏ gọn cuối đề.

#### Recipe 16 — Bỏ qua bảng không phải dữ liệu (< 2 cột) trong báo cáo học thuật
- **Phạm vi:** `DEMO`
- **Nó làm gì:** Đếm số `<w:gridCol>` trong `<w:tblGrid>`. Nếu `num_cols < 2` (thường là bảng bọc callout hoặc bảng đơn ô), bỏ qua không áp dụng định dạng Booktabs.
- **Địa chỉ:** `quarto-demo/polish_docx.py:15-33`.
- **Snippet copy-paste được:**
  ```python
  tblGrid = tbl.find(w_tag('tblGrid'))
  if tblGrid is None:
      continue
  cols = list(tblGrid.findall(w_tag('gridCol')))
  num_cols = len(cols)
  if num_cols < 2:
      continue
  ```
- **Khi nào cần dùng:** Tránh làm hỏng các bảng bố cục 1 cột (callout, box ghi chú) khi áp dụng format cho bảng số liệu.

#### Recipe 17 — Căn giữa + width 9070 dxa (16.0 cm) cho bảng dữ liệu báo cáo
- **Phạm vi:** `DEMO`
- **Nó làm gì:** Thiết lập chiều rộng chuẩn cho trang A4 lề 2.5cm/3cm: `w:w="9070" w:type="dxa"` và `<w:jc w:val="center"/>`.
- **Địa chỉ:** `quarto-demo/polish_docx.py:35-45`.
- **Snippet copy-paste được:**
  ```python
  tblPr = tbl.find(w_tag('tblPr'))
  if tblPr is None:
      tblPr = ET.SubElement(tbl, w_tag('tblPr'))
  tblW = tblPr.find(w_tag('tblW'))
  if tblW is None:
      tblW = ET.SubElement(tblPr, w_tag('tblW'))
  tblW.set(w_tag('w'), '9070')
  tblW.set(w_tag('type'), 'dxa')
  jc = tblPr.find(w_tag('jc'))
  if jc is None:
      jc = ET.SubElement(tblPr, w_tag('jc'))
  jc.set(w_tag('val'), 'center')
  ```
- **Khi nào cần dùng:** Cố định chiều rộng bảng học thuật đạt 16.0 cm đồng nhất.

#### Recipe 18 — Cell margin chuẩn: trên/dưới 80 dxa, trái/phải 40 dxa
- **Phạm vi:** `DEMO`
- **Nó làm gì:** Khởi tạo `<w:tblCellMar>` trên `<w:tblPr>`, thiết lập đệm ô: top/bottom = 80 dxa (4 pt), left/right = 40 dxa (2 pt).
- **Địa chỉ:** `quarto-demo/polish_docx.py:47-61`.
- **Snippet copy-paste được:**
  ```python
  tblCellMar = tblPr.find(w_tag('tblCellMar'))
  if tblCellMar is None:
      tblCellMar = ET.SubElement(tblPr, w_tag('tblCellMar'))
  for side, w_val in [('top', '80'), ('bottom', '80'), ('left', '40'), ('right', '40')]:
      elem = tblCellMar.find(w_tag(side))
      if elem is None:
          elem = ET.SubElement(tblCellMar, w_tag(side))
      elem.set(w_tag('w'), w_val)
      elem.set(w_tag('type'), 'dxa')
  ```
- **Khi nào cần dùng:** Tạo khoảng đệm tiêu chuẩn cho các ô bảng, giúp chữ không dính sát viền kẻ.

#### Recipe 19 — Viền Booktabs: Top/Bottom đen 1.5pt, InsideH xám 0.5pt, các cạnh khác none
- **Phạm vi:** `DEMO`
- **Nó làm gì:** Tái cấu trúc `<w:tblBorders>` theo chuẩn bảng tạp chí quốc tế:
  - `top`, `bottom`: đường đơn (`val="single"`), dày 1.5pt (`sz="12"`), màu đen `#000000`.
  - `insideH`: đường đơn, dày 0.5pt (`sz="4"`), màu xám nhạt `#E5E7EB`.
  - `left`, `right`, `insideV`: `val="none"` (loại bỏ toàn bộ đường kẻ dọc).
- **Địa chỉ:** `quarto-demo/polish_docx.py:64-92`.
- **Snippet copy-paste được:**
  ```python
  tblBorders = tblPr.find(w_tag('tblBorders'))
  if tblBorders is None:
      tblBorders = ET.SubElement(tblPr, w_tag('tblBorders'))
  
  for edge, sz, color in [('top', '12', '000000'), ('bottom', '12', '000000'), ('insideH', '4', 'E5E7EB')]:
      b = tblBorders.find(w_tag(edge))
      if b is None:
          b = ET.SubElement(tblBorders, w_tag(edge))
      b.set(w_tag('val'), 'single')
      b.set(w_tag('sz'), sz)
      b.set(w_tag('space'), '0')
      b.set(w_tag('color'), color)

  for edge in ['left', 'right', 'insideV']:
      b = tblBorders.find(w_tag(edge))
      if b is None:
          b = ET.SubElement(tblBorders, w_tag(edge))
      b.set(w_tag('val'), 'none')
  ```
- **Khi nào cần dùng:** Khi cần chuyển bảng mặc định dạng lưới ô vuông thô kệch sang chuẩn xuất bản Booktabs thanh lịch.

#### Recipe 20 — Phân bổ width cột theo 3 kịch bản (5 cột, 4 cột, hoặc chia đều)
- **Phạm vi:** `DEMO`
- **Nó làm gì:** Cập nhật thuộc tính `w` trên từng `<w:gridCol>`:
  - Bảng 5 cột: `[3000, 1500, 1500, 1400, 1670]` dxa (cột tên mô hình rộng gấp đôi).
  - Bảng 4 cột: `[2900, 2150, 1850, 2170]` dxa.
  - Khác: Chia đều `int(9070 / num_cols)`.
- **Địa chỉ:** `quarto-demo/polish_docx.py:95-108`.
- **Snippet copy-paste được:**
  ```python
  if num_cols == 5:
      col_widths = ['3000', '1500', '1500', '1400', '1670']
  elif num_cols == 4:
      col_widths = ['2900', '2150', '1850', '2170']
  else:
      col_widths = [str(int(9070 / num_cols))] * num_cols

  for i, col in enumerate(cols):
      col.set(w_tag('w'), col_widths[i])
  ```
- **Khi nào cần dùng:** Điều chỉnh độ rộng cột theo ngữ cảnh dữ liệu (cột nhãn cần rộng, cột số liệu cần hẹp).

#### Recipe 21 — Mọi hàng `cantSplit`, hàng tiêu đề thêm `tblHeader`
- **Phạm vi:** `DEMO`
- **Nó làm gì:** Với mỗi `<w:tr>`, chèn `<w:cantSplit/>` vào `<w:trPr>` để chống gãy hàng. Nếu là hàng 0 (`is_first_row`), chèn thêm `<w:tblHeader/>` để Word tự lặp lại dòng tiêu đề khi bảng tràn sang trang mới.
- **Địa chỉ:** `quarto-demo/polish_docx.py:114-118`.
- **Snippet copy-paste được:**
  ```python
  trPr = tr.find(w_tag('trPr'))
  if trPr is None:
      trPr = ET.SubElement(tr, w_tag('trPr'))
  if trPr.find(w_tag('cantSplit')) is None:
      ET.SubElement(trPr, w_tag('cantSplit'))
  if is_first_row and trPr.find(w_tag('tblHeader')) is None:
      ET.SubElement(trPr, w_tag('tblHeader'))
  ```
- **Khi nào cần dùng:** Xử lý lỗi bảng dài bị cắt đôi dòng ngang qua 2 trang và mất tiêu đề cột ở trang 2.

#### Recipe 22 — Gán cell width khớp `col_widths`, hàng tiêu đề có nền xám `#F9FAFB`
- **Phạm vi:** `DEMO`
- **Nó làm gì:** Với mỗi ô `<w:tc>`, gán `<w:tcW w:w="..." w:type="dxa"/>` tương ứng với `col_widths`. Nếu là hàng 0, chèn `<w:shd w:val="clear" w:color="auto" w:fill="F9FAFB"/>`.
- **Địa chỉ:** `quarto-demo/polish_docx.py:120-142`.
- **Snippet copy-paste được:**
  ```python
  cells = tr.findall(w_tag('tc'))
  for col_idx, tc in enumerate(cells):
      tcPr = tc.find(w_tag('tcPr'))
      if tcPr is None:
          tcPr = ET.SubElement(tc, w_tag('tcPr'))
      tcW = tcPr.find(w_tag('tcW'))
      if tcW is None:
          tcW = ET.SubElement(tcPr, w_tag('tcW'))
      tcW.set(w_tag('w'), col_widths[col_idx])
      tcW.set(w_tag('type'), 'dxa')
      
      if is_first_row:
          shd = tcPr.find(w_tag('shd'))
          if shd is None:
              shd = ET.SubElement(tcPr, w_tag('shd'))
          shd.set(w_tag('val'), 'clear')
          shd.set(w_tag('color'), 'auto')
          shd.set(w_tag('fill'), 'F9FAFB')
  ```
- **Khi nào cần dùng:** Đồng bộ kích thước ô với gridCol và tạo nền phân biệt cho hàng tiêu đề.

#### Recipe 23 — Căn lề đoạn trong cell: Cột 0 căn trái, cột còn lại căn giữa; spacing 240/40/40; gỡ `ind`
- **Phạm vi:** `DEMO`
- **Nó làm gì:** Quét `<w:p>` trong ô:
  - Xóa bỏ thẻ `<w:ind>` (thụt đầu dòng gây lệch text).
  - Ép dãn dòng đơn `line="240"`, khoảng cách đoạn `before="40" after="40"`.
  - Thiết lập căn lề: Cột 0 căn trái (`val="left"`), các cột từ 1 trở đi căn giữa (`val="center"`).
- **Địa chỉ:** `quarto-demo/polish_docx.py:144-170`.
- **Snippet copy-paste được:**
  ```python
  for p in tc.findall(w_tag('p')):
      pPr = p.find(w_tag('pPr'))
      if pPr is None:
          pPr = ET.SubElement(p, w_tag('pPr'))
      sp = pPr.find(w_tag('spacing'))
      if sp is None:
          sp = ET.SubElement(pPr, w_tag('spacing'))
      sp.set(w_tag('line'), '240')
      sp.set(w_tag('lineRule'), 'auto')
      sp.set(w_tag('before'), '40')
      sp.set(w_tag('after'), '40')
      
      ind = pPr.find(w_tag('ind'))
      if ind is not None:
          pPr.remove(ind)
          
      jc = pPr.find(w_tag('jc'))
      if jc is None:
          jc = ET.SubElement(pPr, w_tag('jc'))
      jc.set(w_tag('val'), 'left' if col_idx == 0 else 'center')
  ```
- **Khi nào cần dùng:** Chuẩn hóa vị trí số liệu trong bảng dữ liệu khoa học.

---

### 2.4 Nhóm Khung hộp sư phạm & Viền màu (Pedagogical Callout Boxes)

#### Recipe 9 — Viền Cyan 1.5pt quanh khung lý thuyết + gỡ hàng rỗng đầu
- **Phạm vi:** `HW`
- **Nó làm gì:** Phát hiện bảng chứa các từ khóa lý thuyết (`"Lũy thừa bậc"`, `"thừa số x"`, `"Nhân hai lũy thừa"`), thiết lập viền bao quanh 4 cạnh màu Cyan `#00B0F0` dày 1.5pt (`sz="12"`), viền trong rỗng (`none`), đệm ô `top/bottom=100`, `left/right=140` dxa. Nếu hàng đầu rỗng, xóa bỏ hàng rỗng.
- **Địa chỉ:** `quarto-homework/polish_homework_docx.py:526-577`.
- **Snippet copy-paste được:**
  ```python
  # Gán viền Cyan bao quanh:
  for side in ['top', 'left', 'bottom', 'right']:
      b = tblBorders.find(w_tag(side))
      if b is None:
          b = ET.SubElement(tblBorders, w_tag(side))
      b.set(w_tag('val'), 'single')
      b.set(w_tag('sz'), '12') # 1.5 pt
      b.set(w_tag('space'), '0')
      b.set(w_tag('color'), '00B0F0') # Cyan
  for side in ['insideH', 'insideV']:
      b = tblBorders.find(w_tag(side))
      if b is None:
          b = ET.SubElement(tblBorders, w_tag(side))
      b.set(w_tag('val'), 'none')
  ```
- **Khi nào cần dùng:** Định dạng hộp tóm tắt lý thuyết trọng tâm nổi bật trong phiếu học tập.

#### Recipe 10 — Khung câu hỏi: Thanh tiêu đề xanh chữ vàng, viền 1pt xanh dương
- **Phạm vi:** `HW`
- **Nó làm gì:** Nhận diện bảng bài tập (chứa text `"Câu "`, `"Bài "`). Tái cấu trúc thành:
  - Viền bao quanh màu xanh `#0D87D3` 1pt (`sz="8"`), viền ngang giữa 0.5pt (`sz="4"`), viền dọc rỗng.
  - Hàng 0 (Tiêu đề câu hỏi): Nền xanh `#0D87D3`, chữ vàng `#FFFF00` hoặc trắng `#FFFFFF`, in đậm, cỡ 12.5pt (`sz="25"`), đệm ô `top/bottom=80, left/right=140`.
  - Các hàng sau (Nội dung câu hỏi & phương án): Nền trắng `#FFFFFF`, chữ đen, dãn dòng 1.3 lines.
- **Địa chỉ:** `quarto-homework/polish_homework_docx.py:579-688`.
- **Snippet copy-paste được:**
  ```python
  # Header câu hỏi: nền 0D87D3, chữ vàng FFFF00
  shd.set(w_tag('val'), 'clear')
  shd.set(w_tag('color'), 'auto')
  shd.set(w_tag('fill'), '0D87D3')
  # Text run:
  color.set(w_tag('val'), 'FFFF00') # Vàng nổi bật
  sz.set(w_tag('val'), '25') # 12.5 pt
  ```
- **Khi nào cần dùng:** Tạo khối bài tập trắc nghiệm/tự luận có tiêu đề nổi bật thu hút học sinh.

#### Recipe 11 — Bảng phụ: Gỡ toàn bộ viền, gỡ nền shading
- **Phạm vi:** `HW`
- **Nó làm gì:** Với các bảng phụ trợ (không phải lý thuyết, không phải câu hỏi, không phải bảng đáp án), gỡ bỏ toàn bộ viền (`val="none"`) và xóa bỏ màu nền (`<w:shd>`), biến bảng thành khung bố cục vô hình.
- **Địa chỉ:** `quarto-homework/polish_homework_docx.py:690-717`.
- **Snippet copy-paste được:**
  ```python
  for side in ['top', 'left', 'bottom', 'right', 'insideH', 'insideV']:
      b = tblBorders.find(w_tag(side))
      if b is None:
          b = ET.SubElement(tblBorders, w_tag(side))
      b.set(w_tag('val'), 'none')
  for tc in tbl.iter(w_tag('tc')):
      tcPr = tc.find(w_tag('tcPr'))
      if tcPr is not None:
          shd = tcPr.find(w_tag('shd'))
          if shd is not None:
              tcPr.remove(shd)
  ```
- **Khi nào cần dùng:** Xóa đường viền thừa của các bảng căn chỉnh vị trí do Quarto tự sinh.

---

### 2.5 Nhóm Hình ảnh, Header/Footer Package & Đóng gói Zip

#### Recipe 12 — Trích xuất ảnh từ file mẫu (`image12*`, `image1*`) vào `word/media/`
- **Phạm vi:** `HW`
- **Nó làm gì:** Đọc trực tiếp từ file mẫu `aaa.docx`, giải nén các file ảnh `image12*.png` (icon sách, hoa văn footer) và `image1*.png` vào thư mục tạm `word/media/` của file docx đích.
- **Địa chỉ:** `quarto-homework/polish_homework_docx.py:725-731`.
- **Snippet copy-paste được:**
  ```python
  with zipfile.ZipFile(sample_docx, 'r') as z:
      for name in z.namelist():
          if name.startswith('word/media/image12') or name.startswith('word/media/image1'):
              dest = os.path.join(temp_dir, name)
              os.makedirs(os.path.dirname(dest), exist_ok=True)
              with open(dest, 'wb') as f:
                  f.write(z.read(name))
  ```
- **Khi nào cần dùng:** Tái sử dụng các tài nguyên hình ảnh thương hiệu từ template gốc sang tài liệu Quarto mới sinh.

#### Recipe 13 — Ghi `header1.xml`, `footer1.xml` và `_rels` riêng cho từng Part
- **Phạm vi:** `HW`
- **Nó làm gì:** Ghi chuỗi XML header/footer ra đĩa tại `word/header1.xml` và `word/footer1.xml`. Đồng thời tạo thư mục `word/_rels/` và ghi 2 file quan hệ:
  - `word/_rels/header1.xml.rels`: Khai báo `rId1` trỏ đến `media/image126.png`, `rId2` trỏ đến `media/image127.png`.
  - `word/_rels/footer1.xml.rels`: Khai báo `rId1` trỏ đến `media/image129.png`.
- **Địa chỉ:** `quarto-homework/polish_homework_docx.py:734-760`.
- **Snippet copy-paste được:**
  ```python
  # Ghi header/footer
  with open(os.path.join(temp_dir, 'word', 'header1.xml'), 'w', encoding='utf-8') as f:
      f.write(build_pristine_header_xml())
  with open(os.path.join(temp_dir, 'word', 'footer1.xml'), 'w', encoding='utf-8') as f:
      f.write(build_pristine_footer_xml(sheet_title))

  # Ghi relationships riêng cho header/footer
  h_rels = '''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
  <Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
    <Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/image" Target="media/image126.png"/>
    <Relationship Id="rId2" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/image" Target="media/image127.png"/>
  </Relationships>'''
  with open(os.path.join(temp_dir, 'word', '_rels', 'header1.xml.rels'), 'w', encoding='utf-8') as f:
      f.write(h_rels)
  ```
- **Khi nào cần dùng:** Thiết lập đúng cấu trúc quan hệ nội bộ của Part Header/Footer theo đặc tả OpenXML Package.

#### Recipe 14 — Nối Relationship mới vào `word/_rels/document.xml.rels`
- **Phạm vi:** `HW`
- **Nó làm gì:** Đọc `word/_rels/document.xml.rels`. Kiểm tra cờ idempotent `'rIdHeader1' not in content`. Nếu chưa có, chèn thêm 2 thẻ `<Relationship>` cho header (`Target="header1.xml"`) và footer (`Target="footer1.xml"`) trước thẻ đóng `</Relationships>`.
- **Địa chỉ:** `quarto-homework/polish_homework_docx.py:762-771`.
- **Snippet copy-paste được:**
  ```python
  doc_rels_path = os.path.join(temp_dir, 'word', '_rels', 'document.xml.rels')
  with open(doc_rels_path, 'r', encoding='utf-8') as f:
      content = f.read()
  if 'rIdHeader1' not in content:
      content = content.replace('</Relationships>', 
          '<Relationship Id="rIdHeader1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/header" Target="header1.xml"/>'
          '<Relationship Id="rIdFooter1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/footer" Target="footer1.xml"/>'
          '</Relationships>')
      with open(doc_rels_path, 'w', encoding='utf-8') as f:
          f.write(content)
  ```
- **Khi nào cần dùng:** Liên kết `document.xml` với 2 part mới là `header1.xml` và `footer1.xml`.

#### Recipe 15 — Khai báo Content-Type Override cho `header1.xml` và `footer1.xml`
- **Phạm vi:** `HW`
- **Nó làm gì:** Đọc `[Content_Types].xml`. Kiểm tra cờ idempotent `'/word/header1.xml' not in content`. Nếu chưa có, chèn thêm 2 thẻ `<Override>` trước `</Types>` để báo cho Word biết loại MIME của 2 part này.
- **Địa chỉ:** `quarto-homework/polish_homework_docx.py:773-780`.
- **Snippet copy-paste được:**
  ```python
  ct_path = os.path.join(temp_dir, '[Content_Types].xml')
  with open(ct_path, 'r', encoding='utf-8') as f:
      content = f.read()
  if '/word/header1.xml' not in content:
      content = content.replace('</Types>', 
          '<Override PartName="/word/header1.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.header+xml"/>'
          '<Override PartName="/word/footer1.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.footer+xml"/>'
          '</Types>')
      with open(ct_path, 'w', encoding='utf-8') as f:
          f.write(content)
  ```
- **Khi nào cần dùng:** Bắt buộc phải có để Word không báo lỗi file bị hỏng (corrupted) khi mở tài liệu chứa header/footer mới.

#### Recipe 25 — Đóng gói lại file docx bằng `zipfile.ZIP_DEFLATED`
- **Phạm vi:** `CẢ HAI`
- **Nó làm gì:** Quét toàn bộ thư mục tạm bằng `os.walk`, tính toán đường dẫn tương đối bằng `os.path.relpath`, ghi vào file `.docx` mới với chế độ nén `zipfile.ZIP_DEFLATED`. Cuối cùng dọn dẹp thư mục tạm bằng `shutil.rmtree`.
- **Địa chỉ:** `quarto-demo/polish_docx.py:196-221` và `quarto-homework/polish_homework_docx.py:782-809`.
- **Snippet copy-paste được:**
  ```python
  with zipfile.ZipFile(docx_path, 'w', zipfile.ZIP_DEFLATED) as zf:
      for root_dir, dirs, files in os.walk(temp_dir):
          for file in files:
              full_path = os.path.join(root_dir, file)
              rel_path = os.path.relpath(full_path, temp_dir)
              zf.write(full_path, rel_path)
  shutil.rmtree(temp_dir)
  ```
- **Khi nào cần dùng:** Bước cuối cùng của mọi script hậu xử lý OpenXML.

---

### 2.6 Bảng tra cứu đơn vị đo & Hằng số OpenXML

Tài liệu OpenXML sử dụng nhiều hệ đơn vị khác nhau tùy thuộc vào đối tượng XML:

#### 1. Twips (dxa — twentieths of a point)
- **Quy tắc:** $1\text{ twip} = \frac{1}{20}\text{ pt} = \frac{1}{1440}\text{ inch}$. $1\text{ mm} \approx 56.6929\text{ twips}$. $1\text{ cm} = 567\text{ twips}$.
- **Phạm vi dùng:** Lề trang (`pgMar`), chiều rộng bảng (`tblW`), độ rộng cột (`gridCol`, `tcW`), đệm ô (`tblCellMar`, `tcMar`), dãn dòng/đoạn (`spacing`).
- **Hằng số thực tế trong repo:**
  - `1134` dxa = $2.0\text{ cm}$ (Lề trang 4 hướng: `polish_homework_docx.py:422-425`).
  - `403` dxa = $0.71\text{ cm}$ (Offset Header/Footer: `polish_homework_docx.py:426-427`).
  - `9600` dxa $\approx 16.93\text{ cm}$ (Độ rộng bảng phiếu bài tập HW: `polish_homework_docx.py:32, 101, 294, 509`).
  - `9070` dxa $= 16.0\text{ cm}$ (Độ rộng bảng báo cáo DEMO: `polish_docx.py:40, 103`).
  - `960` dxa (Độ rộng 1 cột trong lưới đáp án 10 cột: `polish_homework_docx.py:310, 323, 364`).
  - `6800` / `2800` dxa (Độ rộng cột trái/phải Header: `polish_homework_docx.py:39-40`).
  - `6000` / `3600` dxa (Độ rộng cột trái/phải Footer: `polish_homework_docx.py:108-109`).
  - `80` / `40` dxa (Cell margin top-bottom / left-right DEMO: `polish_docx.py:51, 57`).
  - `100` / `140` dxa (Cell margin lý thuyết HW: `polish_homework_docx.py:571`).
  - `260` twips ($1.3\text{ lines}$ với `lineRule="auto"`: `polish_homework_docx.py:439`).
  - `240` twips ($1.0\text{ line}$ đơn: `polish_docx.py:152`).

#### 2. EMU (English Metric Units)
- **Quy tắc:** $1\text{ EMU} = \frac{1}{914400}\text{ inch} = \frac{1}{360000}\text{ cm} = \frac{1}{360}\text{ mm}$. $1\text{ pt} = 12700\text{ EMU}$.
- **Phạm vi dùng:** Kích thước bản vẽ drawing (`wp:extent cx, cy`, `a:ext cx, cy`, `a:off x, y`).
- **Hằng số thực tế trong repo:**
  - $450.000 \times 225.000$ EMU $= 1.25 \times 0.625\text{ cm}$ (Icon sách Header: `polish_homework_docx.py:50, 61`).
  - $1.000.000 \times 200.000$ EMU $= 2.78 \times 0.56\text{ cm}$ (Họa tiết Header phải: `polish_homework_docx.py:127, 138`).
  - $1.000.000 \times 150.000$ EMU $= 2.78 \times 0.42\text{ cm}$ (Họa tiết Footer: `polish_homework_docx.py:131, 142`).

#### 3. Cỡ chữ Half-Point (`w:sz`, `w:szCs`)
- **Quy tắc:** Giá trị XML $= \text{Cỡ chữ (pt)} \times 2$.
- **Hằng số thực tế trong repo:**
  - `sz="20"` $= 10\text{ pt}$ (Số trang header HW: `polish_homework_docx.py:143`; Font ô bảng DEMO: `polish_docx.py:177`).
  - `sz="21"` $= 10.5\text{ pt}$ (Tiêu đề header HW: `polish_homework_docx.py:73`).
  - `sz="18"` $= 9\text{ pt}$ (Tiêu đề footer HW: `polish_homework_docx.py:119`).
  - `sz="24"` $= 12\text{ pt}$ (Heading con xanh lá HW: `polish_homework_docx.py:486`; Thân bài chuẩn).
  - `sz="25"` $= 12.5\text{ pt}$ (Heading đỏ HW: `polish_homework_docx.py:465`; Tiêu đề câu hỏi: `:683`).

#### 4. Độ dày viền Border (`w:sz` trong `<w:tblBorders>`)
- **Quy tắc:** Giá trị XML $= \text{Độ dày (pt)} \times 8$ (đo bằng $\frac{1}{8}\text{ pt}$).
- **Hằng số thực tế trong repo:**
  - `sz="4"` $= 0.5\text{ pt}$ (Viền ngang bên trong bảng Booktabs DEMO: `polish_docx.py:85`; Viền ngang câu hỏi HW: `polish_homework_docx.py:603`).
  - `sz="6"` $= 0.75\text{ pt}$ (Đường kẻ đáy Header / đỉnh Footer HW: `polish_homework_docx.py:35, 104`).
  - `sz="8"` $= 1.0\text{ pt}$ (Viền ngoài bảng đáp án HW: `polish_homework_docx.py:303`; Viền khung câu hỏi HW: `:594`).
  - `sz="12"` $= 1.5\text{ pt}$ (Viền Top/Bottom Booktabs DEMO: `polish_docx.py:69, 77`; Viền khung lý thuyết Cyan HW: `polish_homework_docx.py:548`).

#### 5. Bảng màu Hex RGB (`w:val` / `w:fill`)
- **Quy tắc:** Chuỗi Hex 6 ký tự viết HOA, **KHÔNG CÓ DẤU `#`** ở đầu.
- **Bảng màu xuất hiện trong repo:**
  - `0000CC`: Xanh dương đậm (Văn bản & đường kẻ Header/Footer HW).
  - `666666`: Xám trung (Văn bản Footer HW).
  - `00B0F0`: Xanh Cyan (Viền khung lý thuyết HW).
  - `0D87D3`: Xanh dương sáng (Thanh tiêu đề câu hỏi, viền bảng đáp án HW).
  - `E0F2FE`: Xanh nhạt (Màu nền hàng đáp án trắc nghiệm HW).
  - `FFFF00`: Vàng tươi (Chữ thanh tiêu đề câu hỏi HW).
  - `FFFFFF`: Trắng tinh (Chữ tiêu đề, nền ô).
  - `FF0000`: Đỏ cờ (Tiêu đề mục chính HW).
  - `008000`: Xanh lá cây (Tiêu đề phân mục con HW).
  - `000000`: Đen tuyệt đối (Viền Booktabs DEMO, chữ bảng DEMO).
  - `E5E7EB`: Xám nhạt (Viền insideH Booktabs DEMO).
  - `F9FAFB`: Xám rất nhạt (Màu nền hàng tiêu đề bảng DEMO).

#### 6. Bảng tổng hợp quy đổi đơn vị nhanh

| Đơn vị OpenXML | Thuộc tính áp dụng | Công thức sang mm | Công thức sang pt | Công thức sang inch |
|---|---|---|---|---|
| **Twips (dxa)** | `w:w`, `w:line`, `w:before`, `w:after` | $\text{dxa} \div 56.6929$ | $\text{dxa} \div 20$ | $\text{dxa} \div 1440$ |
| **EMU** | `cx`, `cy`, `x`, `y` trong drawing | $\text{EMU} \div 360000$ | $\text{EMU} \div 12700$ | $\text{EMU} \div 914400$ |
| **Half-point** | `w:sz`, `w:szCs` trong `<w:rPr>` | $\text{sz} \times 0.1764$ | $\text{sz} \div 2$ | $\text{sz} \div 144$ |
| **Border 1/8 pt** | `w:sz` trong `<w:tblBorders>` | $\text{sz} \times 0.0441$ | $\text{sz} \div 8$ | $\text{sz} \div 576$ |

---

## Phần 3 — Cạm bẫy thực tế trong can thiệp OpenXML

Tập hợp các lỗi, hành vi bất thường và cạm bẫy kỹ thuật gặp phải khi thao tác sửa đổi file OpenXML trực tiếp bằng Python, kèm nguyên nhân gốc rễ và giải pháp phòng tránh.

---

### 3.1 Thứ tự thẻ con bắt buộc theo OOXML Schema

- **Triệu chứng:** File Word sau khi chạy script có thể mở được trên Microsoft Word (do bộ parser của Word khá linh hoạt), nhưng bị từ chối bởi LibreOffice, Google Docs hoặc báo lỗi khi kiểm tra bằng bộ công cụ nghiêm ngặt OpenXML SDK Productivity Tool.
- **Nguyên nhân:** Chuẩn ISO/IEC 29500 (OOXML Schema) quy định thứ tự xuất hiện cố định của các thẻ con bên trong `<w:pPr>`, `<w:rPr>`, `<w:tblPr>`.
  - Trong `<w:pPr>`: Thứ tự bắt buộc là `pStyle` $\to$ `keepNext` $\to$ `keepLines` $\to$ `pageBreakBefore` $\to$ `spacing` $\to$ `ind` $\to$ `jc` $\to$ ...
  - Trong `<w:rPr>`: Thứ tự bắt buộc là `rStyle` $\to$ `rFonts` $\to$ `b` $\to$ `i` $\to$ `color` $\to$ `sz` $\to$ `szCs` $\to$ ...
  - Khi dùng `ET.SubElement(parent, tag)` tuần tự mà không chú ý, các thẻ được chèn ở cuối danh sách thẻ con, làm sai lệch trật tự schema.
- **Bằng chứng trong repo:**
  - `quarto-homework/polish_homework_docx.py:336-339`: Đặt `jc` trước `spacing` trong `make_answer_table_xml`.
  - `quarto-homework/polish_homework_docx.py:458-465`: Đặt `color` trước `sz` và `rFonts` khi tô màu đỏ tiêu đề.
  - `quarto-homework/polish_homework_docx.py:290, 307`: Đặt đúng trật tự `tblPr` trước `tblGrid` ở cấp `tbl`.
- **Cách tránh:**
  - Khi tạo mới từ đầu qua chuỗi template XML: Viết đúng thứ tự chuẩn theo đặc tả OOXML.
  - Khi chèn động vào ElementTree đã có sẵn: Dùng `element.insert(index, child)` tại vị trí chính xác thay vì mặc định `SubElement`.

---

### 3.2 Quản lý Namespace XML và bẫy mất tiền tố

- **Triệu chứng:** File Word bị hỏng hoàn toàn khi mở ("Word found unreadable content..."), các thẻ bị gán tiền tố lạ như `ns0:`, `ns1:` hoặc mất trắng tiền tố `w:`, `r:`.
- **Nguyên nhân:**
  - Python `xml.etree.ElementTree` tự động sinh tiền tố ngẫu nhiên (`ns0`, `ns1`...) nếu namespace chưa được đăng ký bằng `ET.register_namespace()`.
  - Nếu truyền chuỗi tag thô như `'tblPr'` thay vì `'{http://schemas.openxmlformats.org/wordprocessingml/2006/main}tblPr'`, thẻ sẽ nằm trong namespace rỗng và Word bỏ qua.
- **Bằng chứng trong repo:**
  - `quarto-homework/polish_homework_docx.py:8-21`: Khai báo 5 namespace chuẩn (`w`, `r`, `wp`, `a`, `pic`) cùng 2 namespace package (`REL_NS`, `CT_NS`) và đăng ký đầy đủ với `ET.register_namespace`.
  - `quarto-demo/polish_docx.py:6-7`: Chỉ đăng ký 1 namespace duy nhất `w` (vì script này không can thiệp drawing). Nếu sao chép code vẽ hình từ HW sang DEMO mà quên đăng ký các namespace còn lại sẽ gây lỗi gãy cấu trúc XML.
  - `quarto-homework/polish_homework_docx.py:23-27`: Xây dựng 2 hàm helper `w_tag(tag)` và `r_tag(tag)` để luôn bọc URI namespace chuẩn xác.
  - `quarto-homework/polish_homework_docx.py:32`: Khai báo tường minh `xmlns:r="..."` trên root node `<w:hdr>` để thuộc tính `r:embed="rId1"` có hiệu lực.
- **Cách tránh:**
  - Luôn đăng ký tất cả các namespace ở đầu script bằng `ET.register_namespace(prefix, uri)`.
  - Sử dụng hàm helper `w_tag()` cho mọi lời gọi `find`, `findall`, `iter`, `Element`, `SubElement`.

---

### 3.3 Khai báo Part mới trong `[Content_Types].xml`

- **Triệu chứng:** File Word báo lỗi nghiêm trọng khi mở, Header và Footer mới tạo không hiển thị hoặc Word tự động xóa bỏ khi phục hồi file.
- **Nguyên nhân:** OpenXML Package quy định mọi file (part) bên trong gói nén `.docx` đều phải có kiểu nội dung MIME xác định trong `/[Content_Types].xml`. Nếu tạo file mới `word/header1.xml` mà không khai báo `<Override>`, Word sẽ coi đây là part không hợp lệ.
- **Bằng chứng trong repo:**
  - `quarto-homework/polish_homework_docx.py:773-780`: Chèn thêm 2 dòng `<Override>` cho `/word/header1.xml` và `/word/footer1.xml` với MIME type `application/vnd.openxmlformats-officedocument.wordprocessingml.header+xml` (và `footer+xml`).
  - Kiểm tra idempotent `'/word/header1.xml' not in content` (`polish_homework_docx.py:777`) để tránh ghi trùng khi chạy script nhiều lần.
- **Cách tránh:**
  - Bất cứ khi nào tạo part mới (header, footer, comments, footnotes, numbering), bắt buộc phải thêm thẻ `<Override PartName="/word/ten_file.xml" ContentType="..."/>` vào `[Content_Types].xml`.

---

### 3.4 Phạm vi Relationship ID (`rId`) và nguy cơ xung đột

- **Triệu chứng:** Ảnh trong header hiển thị nhầm thành ảnh khác, hoặc liên kết header/footer trỏ vào nội dung sai lệch.
- **Nguyên nhân:**
  - `Relationship Id` (ví dụ `rId1`, `rId2`, `rIdHeader1`) có **phạm vi giới hạn bên trong từng file `.rels` riêng biệt**.
  - `word/_rels/document.xml.rels` quản lý quan hệ của thân bài (`word/document.xml`).
  - `word/_rels/header1.xml.rels` quản lý quan hệ của riêng header (`word/header1.xml`).
  - Nếu chèn quan hệ của ảnh trong header vào `document.xml.rels`, header sẽ không tìm thấy ảnh (hoặc ngược lại).
- **Bằng chứng trong repo:**
  - `quarto-homework/polish_homework_docx.py:411, 416, 767`: Dùng ID cố định `rIdHeader1` và `rIdFooter1` trong `document.xml.rels` và neo trực tiếp vào `sectPr` (`polish_homework_docx.py:411, 416`).
  - `quarto-homework/polish_homework_docx.py:749-750, 757`: Dùng `rId1`, `rId2` bên trong `header1.xml.rels` và `footer1.xml.rels`. Trùng tên `rId1` giữa 2 part này là hoàn toàn hợp lệ vì phạm vi rels độc lập.
- **Cách tránh:**
  - Đặt tên ID có tiền tố phân biệt rõ ràng cho cấp tài liệu (như `rIdHeader1`, `rIdFooter1`).
  - Đặt file `.rels` đúng thư mục: Part `word/xyz.xml` phải có file quan hệ tương ứng tại `word/_rels/xyz.xml.rels`.

---

### 3.5 Trích xuất và nhúng Media vào `word/media/`

- **Triệu chứng:** Icon hoặc ảnh trang trí không hiển thị, xuất hiện khung chữ nhật có dấu chéo đỏ "The image part with relationship ID rId1 was not found".
- **Nguyên nhân:**
  - Trích xuất thiếu file ảnh hoặc tên file ảnh trích xuất không khớp với thuộc tính `Target` trong file `.rels`.
  - Bộ lọc tên file ảnh quá hẹp hoặc phụ thuộc vào cách đặt tên tự động của công cụ tiền xử lý.
- **Bằng chứng trong repo:**
  - `quarto-homework/polish_homework_docx.py:725-731`: Chỉ trích xuất các file bắt đầu bằng `word/media/image12` hoặc `word/media/image1`. Các file ảnh như `image2*.png`, `image3*.png` sẽ bị bỏ sót nếu file mẫu thay đổi cách sắp xếp.
  - `quarto-homework/polish_homework_docx.py:749-750, 757`: Header/Footer gắn cứng đường dẫn tương đối `Target="media/image126.png"`, `Target="media/image127.png"`, `Target="media/image129.png"`. Nếu file mẫu không có chính xác 3 file này, ảnh sẽ biến mất.
- **Cách tránh:**
  - Ghi thẳng dữ liệu binary của ảnh nội bộ cần thiết hoặc copy đầy đủ toàn bộ thư mục `word/media/` từ template sang đích.

---

### 3.6 Cơ chế nén Zip và đường dẫn POSIX

- **Triệu chứng:** Mở file docx trên hệ điều hành khác (Windows/macOS) bị báo lỗi file hỏng; hoặc file docx phình to dung lượng bất thường.
- **Nguyên nhân:**
  - Nén file zip không chỉ định `zipfile.ZIP_DEFLATED` khiến mọi file XML được lưu ở dạng không nén (`ZIP_STORED`), làm file có dung lượng lớn gấp 10-20 lần.
  - Sử dụng dấu gạch chéo ngược `\` của Windows trong đường dẫn entry của zip khiến Word trên Linux/macOS không giải nén được.
  - Quên xóa thư mục tạm `/tmp/...` dẫn đến rò rỉ dung lượng đĩa khi script gặp exception giữa chừng.
- **Bằng chứng trong repo:**
  - `quarto-demo/polish_docx.py:213-218` và `quarto-homework/polish_homework_docx.py:801-806`: Đều sử dụng `zipfile.ZIP_DEFLATED` cho toàn bộ entry và dùng `os.walk` kết hợp `os.path.relpath`.
  - `quarto-demo/polish_docx.py:197`: Hardcode tên thư mục tạm `/tmp/polish_docx_tmp6`. Nếu chạy song song nhiều tiến trình sẽ bị xung đột ghi đè.
  - `quarto-homework/polish_homework_docx.py:783`: Đặt tên thư mục tạm theo tên file đầu vào `/tmp/polish_{filename}`, an toàn hơn khi chạy đồng thời.
- **Cách tránh:**
  - Luôn chỉ định `compression=zipfile.ZIP_DEFLATED`.
  - Đảm bảo đường dẫn trong Zip luôn dùng dấu `/` chuẩn POSIX (`full_path.replace('\\', '/')`).
  - Dùng `tempfile.TemporaryDirectory()` với ngữ cảnh `with` để đảm bảo thư mục tạm tự động được dọn dẹp sạch sẽ kể cả khi phát sinh ngoại lệ.

---

### 3.7 Sự phụ thuộc chuỗi văn bản thô (String Literals)

- **Triệu chứng:** Script chạy xong nhưng tài liệu không được định dạng (tiêu đề vẫn màu đen, bảng lý thuyết không có viền Cyan, bảng đáp án không biến đổi).
- **Nguyên nhân:** Các logic nhận diện phần tử dựa vào việc so khớp chuỗi cứng (`p_text.startswith("...")` hoặc `"Câu "` in text). Khi nội dung bài học thay đổi (ví dụ sang chủ đề Hình học hoặc cấu trúc đề thi mới), các chuỗi so khớp không còn khớp và script bỏ qua toàn bộ.
- **Bằng chứng trong repo:**
  - `quarto-homework/polish_homework_docx.py:445-447, 468`: Danh sách tiền tố cứng (`"1. Nhân, chia"`, `"2. Tính chất"`...) chỉ phù hợp với bài tập Số học tuần 3.
  - `quarto-homework/polish_homework_docx.py:527-529`: Nhận diện khung lý thuyết bằng chuỗi `"Lũy thừa bậc"`, `"thừa số x"`.
  - `quarto-demo/polish_docx.py:97-101`: Chia chiều rộng cột theo số lượng cột 5 hoặc 4, các bảng số lượng cột khác rơi vào chia đều.
- **Cách tránh:**
  - Khi thiết kế pipeline tổng quát: Sử dụng Quarto Div Attributes / Custom Classes trong `.qmd` (ví dụ `::: {.theory-box}`, `::: {.question-box}`) kết hợp với Lua Filter để gán thuộc tính hoặc style name rõ ràng thay vì quét regex/chuỗi thô trong Python.

---

## Phần 4 — Quarto xử lý `reference-doc` & Giới hạn thực tế của pipeline

---

### 4.1 Bản chất của file template trong repo

Cần phân biệt rõ ràng giữa hai khái niệm file mẫu để tránh nhầm lẫn nghiêm trọng trong việc đo lường độ trung thực của tài liệu:

1. **`quarto-homework/homework_template.docx` (Template kỹ thuật / Reference Doc):**
   - **Bản chất:** Đây là một **reference-doc thuần style**, không phải file tài liệu mẫu gốc chứa nội dung bài học.
   - **Cấu trúc thực tế:** File `word/document.xml` của nó chỉ có dung lượng **649 byte**, chứa đúng **1** thẻ đoạn văn rỗng `<w:p>` và **1** thẻ phân vùng `<w:sectPr>`, đi kèm **83 định nghĩa styleId** trong `word/styles.xml`.
   - **Mục đích:** Cung cấp bảng định nghĩa kiểu dáng (styles, màu sắc, font chữ) cho Pandoc nạp vào khi biên dịch Markdown sang Word.

2. **`aaa.docx` (File mẫu bài giảng gốc thật):**
   - **Bản chất:** Tài liệu Word bài tập gốc đầy đủ do giáo viên biên soạn (dung lượng 701.085 byte, nằm ngoài repo tại `/home/minhdn3/Downloads/aaa.docx`, được tham chiếu trong `quarto-homework/README.md:3`).
   - **Mục đích:** Là thước đo chuẩn xác duy nhất để đối chiếu hình ảnh thị giác và cấu trúc OpenXML nhằm đánh giá năng lực của pipeline Quarto.

---

### 4.2 Bảng style Pandoc 3.1.3 phát ra vs Template định nghĩa

Khi biên dịch từ file `.qmd` sang `.docx`, Pandoc 3.1.3 phát ra chính xác 5 style paragraph vào `word/document.xml`.

Template `homework_template.docx/word/styles.xml` định nghĩa tổng cộng **83 styleId**. Bảng đối chiếu số lần xuất hiện thực tế và khả năng kế thừa style:

| Style Pandoc phát ra | Số lần dùng trong `homework.docx` | Có trong `homework_template.docx`? | Cơ chế áp dụng và kế thừa |
|---|---:|:---:|---|
| `BodyText` | 85 | **Có** | Áp dụng đầy đủ định nghĩa từ template: font Palatino Linotype, cỡ 12pt (`sz="24"`), dãn dòng 1.15 (`line="276"`), căn lề trái. |
| `FirstParagraph` | 4 | **Có** | Kế thừa từ `BodyText` trong template, giữ nguyên font Palatino Linotype 12pt, căn trái. |
| `Normal` | 3 | **Có** | Style gốc trong template (có cả `Normal1`, `NormalWeb`), font Palatino Linotype 12pt. |
| `Title` | 2 | **Có** | Áp dụng từ template: font Palatino Linotype, cỡ 15pt (`sz="30"`), căn giữa (`jc="center"`), khoảng cách đoạn `before="60" after="100"`. |
| `Compact` | 1 | **Không** | **Đây là style duy nhất** Pandoc phát ra mà template không định nghĩa. Pandoc tự động sinh định nghĩa dự phòng dựa trên `BodyText` trong `homework.docx/word/styles.xml` với `line="264"` và `after="0"`. |

> **Kết luận đã xác minh:** Trong 5 style mà Pandoc 3.1.3 sử dụng cho tài liệu phiếu bài tập, **chỉ có duy nhất style `Compact` là không có trong template**. Cả 4 style còn lại (`BodyText`, `FirstParagraph`, `Normal`, `Title`) đều được template điều khiển chính xác, không bị rơi vào cơ chế fallback mặc định của Microsoft Word.

---

### 4.3 Các yếu tố trong template bị Pandoc bỏ qua

Khi nhận file `reference-doc`, Pandoc 3.1.3 chỉ trích xuất phần định nghĩa Style (`styles.xml`) và một số thuộc tính trang cơ bản, đồng thời **hoàn toàn bỏ qua** các thành phần cấu trúc sau của template:

1. **Header và Footer (`word/header*.xml`, `word/footer*.xml`):**
   - Pandoc không sao chép header/footer từ template vào file xuất ra trừ khi tài liệu markdown có thiết lập tương thích. Kết quả là file docx sinh ra có phần đầu và chân trang trống trơn.
2. **Khung hình vẽ neo tự do (`<wp:anchor>`):**
   - Pandoc chỉ hỗ trợ chèn ảnh inline (`<wp:inline>`). Mọi hình vẽ dạng floating box hoặc watermark trong template đều bị lược bỏ.
3. **Hiện trạng tài nguyên Media:**
   - Các ảnh thương hiệu và họa tiết ở file gốc (`image24.png`, `image54.png`, `image62.png`, `image109.png`, `hdphoto2.wdp`, `hdphoto3.wdp`) **không bị xóa khỏi gói docx**.
   - Trạng thái thực tế: **Mất reference trong body (`document.xml`), nhưng file binary vẫn nằm nguyên vẹn trong thư mục `word/media/`** và vẫn được khai báo quan hệ trong `word/_rels/document.xml.rels`.

---

### 4.4 Giới hạn thực tế của pipeline hiện tại (`aaa.docx` vs `homework.docx`)

Đối chiếu đo đạc định lượng trực tiếp giữa **file mẫu gốc thật** `aaa.docx` (701.085 byte) và **thành phẩm pipeline** `homework.docx` (652.088 byte sau khi chạy `polish_homework_docx.py`):

#### 1. Bảng 6 chỉ số mốc OpenXML

| Chỉ số phần tử OpenXML | Mẫu gốc `aaa.docx` | Thành phẩm `homework.docx` | Ý nghĩa kỹ thuật và sự chuyển dịch |
|---|---:|---:|---|
| `<w:tbl>` (Bảng biểu) | 2 | **23** | Pipeline chuyển đổi các khối câu hỏi, bài tập, khung lý thuyết và đáp án thành 23 bảng có cấu trúc viền màu sư phạm. |
| `<w:drawing>` (Bản vẽ & Hình ảnh) | 44 | **10** | Giảm từ 44 xuống 10 do loại bỏ các shape vector dư thừa và các ảnh mất reference trong body. |
| `<m:oMath>` / `<ns5:oMath>` (Công thức toán) | 58 | **258** | Tăng mạnh từ 58 lên 258 thẻ OMML (129 cặp) do toàn bộ công thức OLE/MathType cũ được hiện đại hóa sang OMML native. |
| `<w:shd>` (Màu nền ô bảng / đoạn) | 10 | **62** | Tăng lên 62 do áp dụng màu nền xanh `#0D87D3`, xanh nhạt `#E0F2FE` và xám `#F9FAFB` cho các tiêu đề và hàng bảng. |
| `<w:keepNext>` (Chống ngắt trang tiêu đề) | 10 | **20** | Tăng lên 20 thẻ để giữ tiêu đề mục luôn dính liền với nội dung bài tập phía sau. |
| `<w:cantSplit>` (Chống gãy hàng bảng qua trang) | 0 | **44** | File gốc không có; script hậu xử lý đã bổ sung 44 thẻ vào mọi hàng bảng để chống rách bảng khi in ấn. |

#### 2. Định vị Hình ảnh (Drawing Positioning)

| Kiểu hiển thị hình ảnh | Mẫu gốc `aaa.docx` | Thành phẩm `homework.docx` |
|---|---:|---:|
| Neo trôi nổi (`<wp:anchor>`) | 42 | **0** |
| Thẳng hàng với văn bản (`<wp:inline>`) | 2 | **10** |
| **Tổng số drawing** | **44** | **10** |

- *Hạn chế pipeline:* Pandoc và Quarto hiện tại chuyển toàn bộ ảnh sang dạng `inline`, triệt tiêu hoàn toàn khả năng bọc chữ quanh ảnh (text wrap) dạng `anchor`.

#### 3. Thống kê file Media trong `word/media/`

| Định dạng file media | Mẫu gốc `aaa.docx` | Thành phẩm `homework.docx` | Chênh lệch (Delta) |
|---|---:|---:|---:|
| `.wmf` (Vector metafile cũ) | 107 | 107 | 0 |
| `.png` (Ảnh raster) | 20 | 30 | **+10** |
| `.jpeg` (Ảnh chụp) | 2 | 2 | 0 |
| **Tổng số file media** | **132** | **143** | **+11** |

- 10 file `.png` tăng thêm xuất phát từ các icon, họa tiết header/footer trích xuất và ảnh bổ sung trong nội dung Markdown.

#### 4. Các cấu trúc cũ bị triệt tiêu hoàn toàn

| Cấu trúc OpenXML | `aaa.docx` | `homework.docx` | Ghi chú chuyển đổi |
|---|---:|---:|---|
| Hộp văn bản Word (`<w:txbxContent>`) | 52 | **0** | Đã được thay thế hoàn toàn bằng bảng viền màu `<w:tbl>` |
| Hình vẽ DrawingML VML (`<v:shape>`) | 137 | **0** | Bị loại bỏ hoặc thay thế bằng ảnh raster/vector chuẩn |
| Shape Wordprocessing (`<wps:wsp>`) | 26 | **0** | Bị loại bỏ |
| Nhúng OLE MathType (`<w:object>`, `<o:OLEObject>`) | 123 | **0** | Chuyển đổi sạch sẽ 100% sang chuẩn toán học OMML native |

---

## Phần 5 — Module Lõi Chuẩn Hóa `tools/openxml_core.py`

Nhằm loại bỏ sự trùng lặp mã nguồn giữa các script hậu xử lý (`polish_homework_docx.py`, `polish_docx.py`), tránh các cạm bẫy XML namespace (như lỗi mất tiền tố `ns0:`, lỗi prefix reserved namespace `xml:`), và đảm bảo an toàn quan hệ `_rels`, toàn bộ các thao tác OpenXML nền tảng đã được trừu tượng hóa và đóng gói thành module lõi dùng chung `tools/openxml_core.py`.

---

### 5.1 Động lực & Nguyên lý thiết kế

1. **Chuẩn thư viện chuẩn (Zero External Dependencies):** Chỉ sử dụng `xml.etree.ElementTree`, `zipfile`, `os`, `shutil`, `re`, `tempfile` của Python standard library, hoàn toàn không phụ thuộc vào `lxml` hay `python-docx`.
2. **Quản lý Namespace theo đích (Target-based Namespace Management):**
   - Tự động xóa sạch và nạp lại bảng namespace tương ứng với từng tệp mục tiêu trước khi serialize (`register_namespaces_for_target`).
   - Luôn duy trì namespace `xml -> http://www.w3.org/XML/1998/namespace` để giữ thuộc tính `xml:space="preserve"` hợp lệ theo chuẩn XML 1.0.
   - Xuất khẩu tệp `[Content_Types].xml` và `.rels` với thẻ gốc default namespace `<Types xmlns="...">` và `<Relationships xmlns="...">` không mang tiền tố rác (`ns0:`).
3. **Cấp phát Quan hệ Tự Động An Toàn (`allocate_safe_rel_id`):** Quét toàn bộ `Relationship` hiện hữu trong file `.rels`, tìm chỉ số $M = \max(\text{ID})$ và cấp phát an toàn `rId{M+1}`, triệt tiêu nguy cơ ghi đè hoặc xung đột ID khi can thiệp Header/Footer/Media.
4. **Context Manager Đóng Gói Tự Động (`docx_context`):** Tự động giải nén file `.docx` vào workspace tạm thời an toàn, cung cấp wrapper `DocxPackage` với các phương thức đọc/ghi XML tiện lợi, và tự động nén lại bằng `zipfile.ZIP_DEFLATED` với chuẩn đường dẫn POSIX `/` rồi dọn dẹp sạch sẽ thư mục tạm khi kết thúc.

---

### 5.2 Bảng tra cứu API của `tools/openxml_core.py`

| Tên Hàm / Lớp | Nhóm chức năng | Mô tả tóm tắt |
|---|---|---|
| `w_tag(tag)`, `r_tag(tag)`, `rel_tag(tag)`, `ct_tag(tag)` | Namespace | Trả về chuỗi tag kèm URI qualified namespace chuẩn OpenXML (`{URI}tag`). |
| `allocate_safe_rel_id(rels_source, prefix="rId")` | Package Rel | Cấp phát tự động ID quan hệ tiếp theo không trùng lặp (`rId<N>`). |
| `add_or_update_relationship(rels_source, rel_type, target, ...)` | Package Rel | Thêm hoặc cập nhật thẻ `<Relationship>` trong file `.rels`, hỗ trợ kiểm tra idempotent. |
| `add_content_type_override(ct_source, part_name, content_type)` | Content Types | Đăng ký thẻ `<Override>` trong `[Content_Types].xml` cho part mới. |
| `extract_media_from_docx(src_docx, dest_dir, pattern_prefixes)` | Media | Trích xuất an toàn các file ảnh từ file mẫu sang thư mục tạm của tài liệu đích. |
| `docx_context(docx_path, output_docx_path=None)` | Zip Package | Context manager mở gói `.docx`, chỉnh sửa và tự động đóng gói lại chuẩn nén. |
| `pack_docx(src_dir, output_docx_path)` / `unpack_docx` | Zip Package | Hàm nén / giải nén toàn bộ thư mục `.docx` theo chuẩn POSIX. |
| `set_table_width(tbl, width_dxa=9070, jc="center")` | Bảng biểu | Căn giữa và cố định độ rộng bảng theo đơn vị twips (dxa). |
| `set_booktabs_borders(tbl, top_sz, bottom_sz, inside_h_sz, ...)` | Bảng biểu | Ép viền bảng chuẩn Booktabs học thuật (1.5pt top/bottom, 0.5pt insideH, viền dọc rỗng). |
| `clear_table_borders(tbl)` | Bảng biểu | Xóa toàn bộ viền của bảng (gán tất cả cạnh về `none`). |
| `set_table_margins(tbl, top, bottom, left, right)` | Bảng biểu | Đặt đệm mặc định cho bảng (`tblCellMar`). |
| `set_column_widths(tbl, col_widths)` | Bảng biểu | Khởi tạo lại danh sách `<w:gridCol>` trong `<w:tblGrid>`. |
| `set_row_cant_split(tr)` / `set_row_header(tr)` | Hàng bảng | Chống ngắt hàng qua trang (`<w:cantSplit/>`) và lặp tiêu đề bảng (`<w:tblHeader/>`). |
| `set_cell_width(tc, width_dxa)` | Ô bảng | Cố định độ rộng ô (`<w:tcW>`). |
| `set_cell_shading(tc, fill_hex)` / `remove_cell_shading(tc)` | Ô bảng | Tô màu nền ô hoặc xóa màu nền ô (`<w:shd>`). |
| `set_cell_margins(tc, top, bottom, left, right)` | Ô bảng | Đặt đệm riêng biệt cho từng ô (`<w:tcMar>`). |
| `set_paragraph_spacing(p, before, after, line, line_rule)` | Đoạn văn | Đặt khoảng cách dãn trước/sau và dãn dòng (`line="260" lineRule="auto"`). |
| `set_paragraph_alignment(p, jc)` | Đoạn văn | Căn lề đoạn văn (`left`, `center`, `right`, `both`). |
| `remove_paragraph_indent(p)` | Đoạn văn | Xóa bỏ thẻ thụt đầu dòng `<w:ind>` làm lệch text trong bảng. |
| `set_run_font_and_size(r, font_name, sz, sz_cs, color, bold, italic)` | Run & Chữ | Thiết lập đồng bộ phông chữ, cỡ chữ (half-pts), màu sắc và in đậm/nghiêng cho run. |
| `set_section_margins(sectPr, top, bottom, left, right, header, footer)` | Section | Cố định lề trang 4 hướng và khoảng cách Header/Footer trong `<w:pgMar>`. |
| `attach_header_footer_to_section(sectPr, header_rid, footer_rid)` | Section | Gắn liên kết `headerReference` và `footerReference` vào thẻ `<w:sectPr>`. |
| `inject_header_footer_parts(temp_dir, header_xml, footer_xml, ...)` | Header/Footer | Ghi part Header/Footer, tạo rels riêng, cấp phát an toàn `rId` và đăng ký Content-Types. |

---

### 5.3 Cấu trúc tái cấu trúc các script Polish mẫu

Sau khi chuẩn hóa, các script polish được tinh gọn vượt bậc:
- `quarto-demo/polish_docx.py`: Giảm từ 227 dòng code thủ công xuống 90 dòng khai báo rõ ràng, sử dụng trực tiếp `openxml_core.docx_context`, `set_booktabs_borders`, `set_row_cant_split`.
- `quarto-homework/polish_homework_docx.py`: Thay thế toàn bộ logic hardcode ID quan hệ (`rIdHeader1`) bằng `allocate_safe_rel_id` và `inject_header_footer_parts`, bảo toàn 100% độ nguyên vẹn cấu trúc file DOCX.

---

---

## Phần 6 — Pandoc Lua Filter Chuẩn Hóa AST sang OpenXML `tools/filters/custom_styles.lua`

Bộ lọc Lua Filter `tools/filters/custom_styles.lua` đóng vai trò chốt chặn tại **Tầng 3 (Pandoc AST Layer)**, can thiệp vào cây cú pháp trừu tượng (AST) ngay trước khi Pandoc chuyển giao cấu trúc cho bộ sinh OpenXML (DOCX Writer).

---

### 6.1 Vai trò & Nguyên lý can thiệp ở Tầng 3

1. **Triệt tiêu phụ thuộc regex/chuỗi thô ở Tầng 4:**
   - Thay vì để Python quét các chuỗi thô dễ vỡ (`"1. Nhân, chia"`, `"Câu 1"`, `"Lũy thừa bậc"`), Lua Filter tự động nhận diện các Div callout (`.callout-note`, `.callout-tip`), custom classes (`.question-card`, `.box-theory`, `.booktabs-table`) và Span inline CSS (`style="color: #FF0000;"`) để gán thuộc tính `custom-style` trực tiếp trong AST.
   - Khi xuất sang DOCX, Pandoc sẽ sinh ra các thẻ phong cách chuẩn mực `<w:pStyle w:val="TheoryBox"/>`, `<w:rStyle w:val="RedText"/>`. Python Tầng 4 chỉ cần truy vấn theo styleId thay vì so khớp nội dung văn bản thô.

2. **Tự động gắn thuộc tính bảng OpenXML:**
   - Pandoc mặc định không phát sinh `<w:cantSplit/>` cho hàng bảng. Lua Filter tự động can thiệp vào nút `Table` AST, phát ra cấu trúc `<w:tbl>` chuẩn hóa với:
     - Mọi hàng (`<w:tr>`) đều có `<w:cantSplit/>` chống rách trang.
     - Hàng tiêu đề có `<w:tblHeader/>` để Word tự động lặp lại header khi tràn trang, kèm nền xám nhẹ `#F9FAFB`.
     - Độ rộng chuẩn 9070 dxa (hoặc 9600 dxa với bảng bài tập) và viền Booktabs chuẩn xuất bản (Top/Bottom 1.5pt `#000000`, InsideH 0.5pt `#E5E7EB`, viền dọc rỗng).

---

### 6.2 Bảng quy tắc ánh xạ Div, Span và Table

#### 1. Ánh xạ Khối Div (Paragraph Styles)

| Cú pháp / Lớp Markdown (Div) | Thuộc tính AST `custom-style` | Thẻ OpenXML sinh ra | Mô tả ngữ cảnh sử dụng |
|---|---|---|---|
| `::: {.callout-note}` / `::: {.box-theory}` | `TheoryBox` | `<w:pStyle w:val="TheoryBox"/>` | Hộp tóm tắt lý thuyết, ghi nhớ trọng tâm |
| `::: {.callout-tip}` / `::: {.box-tip}` | `TipBox` | `<w:pStyle w:val="TipBox"/>` | Mẹo giải bài, lưu ý phương pháp |
| `::: {.callout-warning}` / `::: {.box-warning}` | `WarningBox` | `<w:pStyle w:val="WarningBox"/>` | Cảnh báo lỗi sai phổ biến |
| `::: {.callout-important}` / `::: {.box-important}` | `ImportantBox` | `<w:pStyle w:val="ImportantBox"/>` | Nội dung quan trọng đặc biệt |
| `::: {.callout-caution}` / `::: {.box-caution}` | `CautionBox` | `<w:pStyle w:val="CautionBox"/>` | Chú ý cẩn trọng khi thực hiện |
| `::: {.question-card}` / `::: {.box-question}` | `QuestionCard` | `<w:pStyle w:val="QuestionCard"/>` | Khung thẻ câu hỏi bài tập |
| `::: {.lead}` | `Lead` | `<w:pStyle w:val="Lead"/>` | Đoạn văn mở đầu nổi bật |
| `::: {.compact}` | `Compact` | `<w:pStyle w:val="Compact"/>` | Đoạn văn dãn dòng cô đọng |
| `::: {.custom-style-TenStyle}` | `TenStyle` | `<w:pStyle w:val="TenStyle"/>` | Cú pháp gán style trực tiếp qua tên class |

#### 2. Ánh xạ Đoạn Span & Inline CSS (Character Styles)

| Cú pháp / Lớp Markdown (Span) | Inline CSS tương thích | `custom-style` | Thẻ OpenXML sinh ra |
|---|---|---|---|
| `[text]{.red-text}` / `{.red}` | `style="color: #FF0000;"` | `RedText` | `<w:rStyle w:val="RedText"/>` |
| `[text]{.green-text}` / `{.green}` | `style="color: #008000;"` | `GreenText` | `<w:rStyle w:val="GreenText"/>` |
| `[text]{.blue-text}` / `{.blue}` | `style="color: #0070C0;"` / `#0D87D3` | `BlueText` | `<w:rStyle w:val="BlueText"/>` |
| `[text]{.yellow-text}` / `{.yellow}` | `style="color: #FFFF00;"` | `YellowText` | `<w:rStyle w:val="YellowText"/>` |
| `[text]{.orange-text}` / `{.orange}` | `style="color: #FF6600;"` | `OrangeText` | `<w:rStyle w:val="OrangeText"/>` |
| `[text]{.muted}` / `{.gray-text}` | `style="color: #666666;"` | `MutedText` | `<w:rStyle w:val="MutedText"/>` |
| `[text]{.highlight}` / `{.mark}` | `style="background-color: ..."` | `Highlight` | `<w:rStyle w:val="Highlight"/>` |
| `[text]{.custom-style-TenStyle}` | - | `TenStyle` | `<w:rStyle w:val="TenStyle"/>` |

#### 3. Bảng biểu (Table Elements)

- **Mọi bảng (Mặc định):** Tự động thêm `<w:cantSplit/>` cho mọi hàng, `<w:tblHeader/>` cho hàng tiêu đề, căn giữa (`jc="center"`), đệm ô chuẩn (80 dxa top/bottom, 40 dxa left/right), viền Booktabs 1.5pt đen / 0.5pt xám nhạt.
- **Lớp `.homework-table` / `.sheet-table`:** Đặt chiều rộng tuyệt đối 9600 dxa (chuẩn phiếu bài tập lề 2.0 cm).
- **Lớp `.table-bordered` / `.grid-borders`:** Chuyển sang viền ô lưới đầy đủ 1.0pt đen ngoài, 0.5pt xám trong.

---

### 6.3 Hướng dẫn tích hợp vào Quarto / Pandoc Pipeline

#### 1. Cấu hình trực tiếp trong YAML Front-Matter của file `.qmd`:

```yaml
---
title: "Tên Tài Liệu"
format:
  docx:
    reference-doc: custom_template.docx
    filters:
      - ../tools/filters/custom_styles.lua
---
```

#### 2. Sử dụng qua dòng lệnh Pandoc / Quarto CLI:

```bash
# Quarto CLI:
quarto render document.qmd --to docx --lua-filter tools/filters/custom_styles.lua

# Pandoc CLI:
pandoc document.md -o document.docx --reference-doc=template.docx --lua-filter=tools/filters/custom_styles.lua
```

#### 3. Sử dụng tự động qua Pipeline One-Shot `tools/render_and_compare.sh`:

Script `tools/render_and_compare.sh` đã được tích hợp tự động phát hiện và áp dụng `tools/filters/custom_styles.lua` khi biên dịch:

```bash
./tools/render_and_compare.sh quarto-demo/document.qmd quarto-demo/custom_vn_template.docx --mode template
```

---

## Phần 7 — Chưa kiểm chứng được

Các hạng mục và phạm vi chưa thể xác minh tuyệt đối trong môi trường hiện tại do giới hạn dữ liệu khảo sát:

1. **Hành vi của Pandoc với các phiên bản khác:**
   - Chưa kiểm chứng hành vi nạp `reference-doc` trên các phiên bản Pandoc cũ hơn (Pandoc 2.x) hoặc mới hơn Pandoc 3.1.3.
2. **Khả năng sinh Section Break từ Lua Filter phức tạp:**
   - Trong repo hiện tại, phân vùng section break chỉ được thực nghiệm ở cấp tài liệu (`body > sectPr`). Chưa kiểm chứng tính ổn định khi chèn nhiều continuous section breaks xen kẽ giữa các trang dọc và ngang trong cùng một file qua Lua filter.
3. **Các định dạng media vector hiện đại (SVG/EMZ):**
   - Chưa kiểm chứng khả năng tự động phân giải và đăng ký ContentType cho ảnh `.svg` hoặc `.webp` khi nhúng trực tiếp qua Quarto Markdown sang Word trên môi trường Linux không có Word bản quyền.
4. **Vấn đề tương thích hiển thị trên Microsoft Word macOS / iOS:**
   - Các kiểm chứng visual regression trong repo đều thực hiện thông qua `libreoffice --headless --convert-to pdf` kết hợp `pdftoppm`. Độ khớp visual rendering trên Microsoft Word native (đặc biệt là engine CoreText trên macOS/iOS) đối với các bảng có độ dày viền 1/8-pt chưa được kiểm tra trực tiếp trên máy Mac thật.

---
