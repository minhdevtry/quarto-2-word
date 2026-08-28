# original-vs-output-raw

Đối chiếu **file mẫu gốc thật** `aaa.docx` với thành phẩm pipeline `homework.docx`.
Chỉ đo và ghi. Không sửa code, không sửa file docx, không viết cookbook.

## Nguồn file

| Nhãn | Đường dẫn | Kích thước |
|---|---|---:|
| aaa (mẫu gốc) | `/home/minhdn3/Downloads/aaa.docx` | 701 085 byte |
| homework (thành phẩm) | `/home/minhdn3/Documents/quarto-2-word/quarto-homework/homework.docx` | 652 088 byte |

Lưu ý: mẫu gốc nằm ngoài repo theo yêu cầu task — sao chép vào `/tmp/recon-aaa/aaa.docx` để unzip, không đưa vào repo.

## Thư mục tạm

| Mục đích | Đường dẫn |
|---|---|
| Bản sao + unzip aaa | `/tmp/recon-aaa/unzipped/` |
| Bản sao + unzip homework | `/tmp/recon-homework/unzipped/` |
| PDF render (phục vụ đếm trang, so sánh PNG) | `/home/minhdn3/Documents/quarto-2-word/docs/_recon/pdf/` (tận dụng thư mục sẵn) |
| PNG trang 1 | `/home/minhdn3/Documents/quarto-2-word/docs/_recon/png/` |

Đơn vị quy đổi: 1 mm = 56.6929 twips, 1 mm = 36 000 EMU.

## Ký hiệu sử dụng

- `aaa` = mẫu gốc `aaa.docx`
- `hw` = thành phẩm `homework.docx`

---

## Phần 0 — Đối chiếu số liệu mốc (kiểm tra độc lập)

Đếm lại bằng regex, bất kể namespace prefix. `<m:oMath>` ở `aaa`, `<ns5:oMath>` ở `homework`. Đếm theo `open + close` cho ra số liệu khớp với bảng mốc trong task.

| chỉ số | aaa mô tả | aaa tôi đếm | hw mô tả | hw tôi đếm | khớp? |
|---|---:|---:|---:|---:|:---:|
| `<...:tbl>` mở | 2 | 2 | 23 | 23 | ✓ |
| `<w:drawing>` | 44 | 44 | 10 | 10 | ✓ |
| `<...:oMath>` open+close | 58 | 58 (29+29) | 258 | 258 (129+129) | ✓ |
| `<w:shd` | 10 | 10 | 62 | 62 | ✓ |
| `<w:keepNext` | 10 | 10 | 20 | 20 | ✓ |
| `<w:cantSplit` | 0 | 0 | 44 | 44 | ✓ |

Cách đếm:

- `aaa` dùng namespace prefix `m:` cho OMML (`<m:oMath>`, `<m:oMathPara>`).
- `homework` dùng namespace prefix `ns5:` (LibreOffice/Pandoc đổi tên prefix) — đếm `<[A-Za-z][A-Za-z0-9_]*:oMath[\s>]`.
- `<w:tbl>` cả hai bên dùng cùng prefix `w:`. `<w:shd>`, `<w:keepNext>`, `<w:cantSplit>`, `<w:drawing>` đều là `w:`.

Số liệu mốc trong task khớp hoàn toàn với đếm độc lập. Chênh lệch thật: aaa có thêm `<w:txbxContent>` 52 cái, `<mc:AlternateContent>` 26, `<v:shape>` 137, `<wps:wsp>` 26, `<w:object>` 123, `<o:OLEObject>` 123, `<v:imagedata>` 137 — tất cả bằng 0 ở `homework`.

---

## Hạng mục 1 — `sectPr`

### 1.1 Số section

| | aaa | hw |
|---|---:|---:|
| số `<w:sectPr>` | 4 | 1 |

### 1.2 `pgSz`

Cả hai bên giống: A4.

```xml
<w:pgSz w:w="11907" w:h="16840" w:code="9"/>
```

| | aaa | hw |
|---|---:|---:|
| `w` (twips) | 11907 | 11907 |
| `h` (twips) | 16840 | 16840 |
| `code` | 9 | 9 |
| `w` (mm) | 210.0 | 210.0 |
| `h` (mm) | 297.0 | 297.0 |

### 1.3 `pgMar`

Cả hai bên giống hệt về số, chỉ khác thứ tự attribute.

aaa:

```xml
<w:pgMar w:top="1134" w:right="1134" w:bottom="1134" w:left="1134" w:header="403" w:footer="403" w:gutter="0"/>
```

hw:

```xml
<w:pgMar w:bottom="1134" w:footer="403" w:gutter="0" w:header="403" w:left="1134" w:right="1134" w:top="1134" />
```

| | aaa (twips / mm) | hw (twips / mm) |
|---|---:|---:|
| top | 1134 / 20.00 | 1134 / 20.00 |
| right | 1134 / 20.00 | 1134 / 20.00 |
| bottom | 1134 / 20.00 | 1134 / 20.00 |
| left | 1134 / 20.00 | 1134 / 20.00 |
| header | 403 / 7.11 | 403 / 7.11 |
| footer | 403 / 7.11 | 403 / 7.11 |
| gutter | 0 | 0 |

### 1.4 `titlePg`, `pgNumType`, `cols`, `docGrid`

| | aaa | hw |
|---|---|---|
| `titlePg` | không có | không có |
| `pgNumType` | không có | không có |
| `cols` | `<w:cols w:space="708"/>` | `<w:cols w:space="708" />` |
| `docGrid` | `<w:docGrid w:linePitch="360"/>` | `<w:docGrid w:linePitch="360" />` |

`cols` và `docGrid` giống. Cả hai bên không bật chế độ "trang đầu khác" (titlePg) và không đánh số trang tùy biến (`pgNumType`).

### 1.5 `headerReference` / `footerReference`

aaa (4 sectPr): chỉ `sectPr` thứ nhất có reference; ba sectPr còn lại không có (header/footer kế thừa).

```xml
<w:headerReference w:type="default" r:id="rId252"/>
<w:footerReference w:type="default" r:id="rId253"/>
```

hw (1 sectPr):

```xml
<w:headerReference w:type="default" r:id="rIdHeader1" />
<w:footerReference w:type="default" r:id="rIdFooter1" />
```

Cùng số lượng reference (1 header, 1 footer) nhưng id khác nhau. Xem chi tiết nội dung ở hạng mục 8.

### 1.6 Tóm tắt hạng mục 1

`pgSz`, `pgMar`, `cols`, `docGrid` giống hệt. Khác biệt duy nhất:
- aaa có 4 sectPr (4 section break), hw có 1.
- aaa chỉ gắn header/footer reference ở section 1; 3 section sau kế thừa. hw chỉ có 1 section, gắn reference ngay tại đó.
- id của header/footer khác nhau (rId252/253 vs rIdHeader1/rIdFooter1).


---

## Hạng mục 2 — Text box vs bảng

### 2.1 Số đếm

| cấu trúc | aaa | hw |
|---|---:|---:|
| `<w:txbxContent>` | 52 | 0 |
| `<mc:AlternateContent>` | 26 | 0 |
| `<v:shape>` | 0 | 0 |
| `<v:rect>` (vml fallback) | 26 | 0 |
| `<wps:wsp>` | 26 | 0 |
| `<w:drawing>` (mọi loại) | 44 | 10 |
| `<w:tbl>` | 2 | 23 |

Trong `aaa`, mỗi `<mc:AlternateContent>` chứa 2 `<w:txbxContent>`: một bên trong `<mc:Choice Requires="wpg">` (DrawingML `<wps:wsp>`) và một bên trong `<mc:Fallback>` (VML `<v:textbox>`). Tổng 52 là đúng: 26 × 2. VML `<v:shape>` đếm được 0 vì `aaa` dùng `<v:rect>` (thuộc tính v:shape vẫn 0) — đếm riêng `<v:rect>` mới ra 26.

`homework` không có bất kỳ text box, mc:AlternateContent, v:shape, wps:wsp nào. Toàn bộ 10 `<w:drawing>` còn lại là `<pic:pic>` (hình ảnh), xem hạng mục 4.

### 2.2 Ánh xạ nội dung: mỗi text box trong `aaa` được dựng lại bằng gì trong `homework`

26 text box trong `aaa` (mỗi cái đếm 1 lần — bỏ qua bản VML fallback trùng nội dung):

| # | posH (EMU) | posV (EMU) | extent (cx×cy EMU) | nội dung đầu tiên | cấu trúc tương đương trong `homework` |
|---:|---:|---:|---|---|---|
| 1 | 5 182 870 | -759 460 | 1267 460 × 999 490 | "Chúc các em học tốt!" | **không có** trong `homework` |
| 2 | 89 535 | 57 785 | 1 609 090 × 309 245 | "KIẾN THỨC CƠ BẢN" | thay bằng tiêu đề đoạn `<w:p>` đỏ đậm, không phải text box; "KIẾN THỨC CƠ BẢN" không tồn tại dưới dạng text |
| 3 | -102 869 | 238 760 | 6 323 330 × 1 744 980 | "Ta có thể nhân, chia hai số hữu tỉ…" | thành `<w:p>` thường trong `<w:body>`, nội dung "Ta có thể nhân, chia hai số hữu tỉ…" xuất hiện 1 lần |
| 4 | -102 870 | 45 720 | 6 423 660 × 1 851 660 | "Phép nhân số hữu tỉ có các tính chất…" | thành `<w:p>` thường; "Phép nhân số hữu tỉ" xuất hiện 1 lần |
| 5 | 156 210 | 5 715 | 1 935 480 × 307 975 | "CÁC DẠNG BÀI TẬP" | thay bằng các mục `<w:p>` xanh lá "#008000" đậm: "Phần cơ bản:" / "Phần nâng cao:" (in thường, không phải text box) |
| 6 | -3 810 | 233 045 | 888 365 × 227 965 | "Câu 1" | **ô `<w:tc>`** trong bảng câu hỏi: chữ vàng FFFF00, bold, sz=25 half-point (12.5pt) |
| 7 | -148 235 | 270 760 | 1 303 655 × 235 585 | "Câu 2" | ô `<w:tc>`, cùng style vàng-đậm |
| 8 | -152 400 | -25 400 | 889 000 × 228 600 | "Câu 3" | ô `<w:tc>` |
| 9 | -152 400 | -25 400 | 889 000 × 228 600 | "Câu 4" | ô `<w:tc>` |
| 10 | -152 400 | -25 400 | 889 000 × 228 600 | "Câu 5" | ô `<w:tc>` |
| 11 | -152 400 | -25 400 | 889 000 × 228 600 | "Câu 6" | ô `<w:tc>` |
| 12 | -152 400 | -25 400 | 889 000 × 228 600 | "Câu 7" | ô `<w:tc>` |
| 13 | -177 165 | 71 755 | 1 327 150 × 238 125 | "Câu 8" | ô `<w:tc>` |
| 14 | -152 400 | -25 400 | 889 000 × 228 600 | "Câu 9" | ô `<w:tc>` |
| 15 | -152 400 | -25 400 | 889 000 × 228 600 | "Câu 10" | ô `<w:tc>` |
| 16 | -65 405 | 230 720 | 1 231 900 × 228 600 | "Bài 1" | ô `<w:tc>` style vàng-đậm |
| 17 | -85 186 | 475 567 | 1 231 900 × 228 600 | "Bài 2" | ô `<w:tc>` |
| 18 | -85 038 | 441 960 | 1 231 900 × 228 600 | "Bài 3" | ô `<w:tc>` |
| 19 | -128 905 | 3 189 | 1 231 900 × 228 600 | "Bài 4" | ô `<w:tc>` |
| 20 | -128 905 | 15 240 | 1 237 564 × 228 600 | "Bài 5" | ô `<w:tc>` |
| 21 | -332 105 | 241 300 | 1 440 622 × 228 600 | "Bài 6" | ô `<w:tc>` |
| 22 | -252 730 | 223 520 | 1 400 866 × 235 778 | "Bài 1" | ô `<w:tc>` |
| 23 | -272 415 | 527 602 | 1 420 744 × 228 600 | "Bài 2" | ô `<w:tc>` |
| 24 | -274 669 | 160 990 | 1 440 180 × 245 110 | "Bài 3" | ô `<w:tc>` |
| 25 | -315 630 | 57 150 | 1 460 500 × 245 717 | "Bài 4" | ô `<w:tc>` |
| 26 | -272 415 | 527 602 | 1 420 744 × 228 600 | "Bài 2" | ô `<w:tc>` |

Đếm chuỗi xác minh trong `homework/document.xml`:

| chuỗi | số lần xuất hiện trong `homework` |
|---|---:|
| "Chúc các em học tốt" | 0 |
| "KIẾN THỨC CƠ BẢN" | 0 |
| "CÁC DẠNG BÀI TẬP" | 0 |
| "Câu 1" | 2 |
| "Câu 2" đến "Câu 10" | 1 mỗi cái |
| "Bài 1" | 4 |
| "Bài 2" | 4 |
| "Bài 3" | 4 |
| "Bài 4" | 4 |
| "Bài 5" | 2 |
| "Bài 6" | 2 |
| "Ta có thể nhân" | 1 |
| "Phép nhân số hữu tỉ" | 1 |
| "giao hoán" | 1 |

Cấu trúc cụ thể của "Câu 1" trong `homework` (lần xuất hiện đầu tiên, trích 200 byte trước + 100 byte sau):

```xml
<w:r><w:rPr><w:color w:val="FFFF00" /><w:b /><w:sz w:val="25" />
<w:rFonts w:ascii="Palatino Linotype" w:hAnsi="Palatino Linotype" />
</w:rPr><w:t xml:space="preserve">Câu 1</w:t></w:r></w:p>
</w:tc>
</w:tr>
<w:tr><w:trPr><w:cantSplit /></w:trPr>
<w:tc>...
```

"Câu 1" nằm cuối `<w:tc>` (ô bảng), đứng trước `</w:tr>` mới, tức thuộc hàng có `<w:cantSplit/>`. Định dạng: chữ vàng `#FFFF00`, bold, 12.5pt, font Palatino Linotype.

### 2.3 Tóm tắt hạng mục 2

- aaa dùng text box cho mọi tiêu đề phân mục, mọi nhãn câu hỏi, mọi khối lý thuyết. 26 hộp, mỗi cái neo (`<wp:anchor>`) tuyệt đối theo paragraph/column.
- homework không có text box nào. Tiêu đề phân mục chuyển thành `<w:p>` thường với style đỏ/đậm. Khối lý thuyết chuyển thành `<w:p>` thường. Mọi nhãn "Câu N" / "Bài N" chuyển thành ô `<w:tc>` trong bảng. Mất hoàn toàn 1 text box ("Chúc các em học tốt!").
- Tổng số bảng tăng từ 2 (aaa) lên 23 (hw) là vì nhãn + nội dung câu hỏi dạng text box được thay bằng ô bảng.


---

## Hạng mục 3 — Bảng

### 3.1 Số bảng

| | aaa | hw |
|---|---:|---:|
| tổng `<w:tbl>` | 2 | 23 |
| `<w:tr>` (tổng) | 4 | 45 (xấp xỉ) |
| `<w:gridCol>` (tổng) | 20 | 30 |
| bảng có `<w:cantSplit>` | 0 | 22 |
| bảng có `<w:shd>` | 0 | 23 |
| bảng có `<w:tblBorders>` | 0 | 23 |
| bảng có `<w:tblGrid>` (10 cột) | 2 | 1 (Tbl 23) |

### 3.2 Từng bảng — aaa

| # | rows | gridCol | tblW | tblBorders | nội dung ô |
|---:|---:|---:|---|---|---|
| 1 | 2 | 10 | `<w:tblW w:w="0" w:type="auto"/>` | không có | hàng 1: "1A","2D","3B","4C","5A","6D","7B","8C","9B","10D" — bảng đáp án trắc nghiệm; hàng 2: 10 ô trống (chỗ học sinh tô) |
| 2 | 2 | 10 | `<w:tblW w:w="0" w:type="auto"/>` | không có | cả 4 hàng × 10 cột đều trống (bảng lưới trống) |

Cả hai bảng aaa dùng `tblStyle="TableGrid"`, `tblInd w="-5" type="dxa"`, không khai báo `tblBorders` (style TableGrid tự cấp border mảnh). Không có `<w:cantSplit>`. Không có `<w:shd>`.

Bảng 1 có `tblLook val="04A0" firstRow=1 firstColumn=1` — dùng style TableGrid, cột đầu nổi bật. Đáp án highlight màu đỏ `FF0000`, bold, font Palatino Linotype, 12pt (sz=24 half-point).

### 3.3 Từng bảng — hw

| # | rows | gridCol | tblW | tblBorders (màu) | nội dung đầu tiên | vai trò |
|---:|---:|---:|---|---|---|---|
| 1 | 1 | 0 | 9600 dxa | 00B0F0 sz=12 (cyan, 1.5pt) | "Ta có thể nhân, chia hai số hữu tỉ…" | khung lý thuyết 1 |
| 2 | 1 | 0 | 9600 dxa | 00B0F0 sz=12 (cyan, 1.5pt) | "Phép nhân số hữu tỉ có các tính chất…" | khung lý thuyết 2 |
| 3 | 2 | 0 | 9600 dxa | 0D87D3 sz=8 (xanh dương đậm) | "Câu 1" | hộp trắc nghiệm 1 |
| 4 | 2 | 0 | 9600 dxa | 0D87D3 sz=8 | "Câu 2" | hộp trắc nghiệm 2 |
| 5 | 2 | 0 | 9600 dxa | 0D87D3 sz=8 | "Câu 3" | hộp trắc nghiệm 3 |
| 6 | 2 | 0 | 9600 dxa | 0D87D3 sz=8 | "Câu 4" | hộp trắc nghiệm 4 |
| 7 | 2 | 0 | 9600 dxa | 0D87D3 sz=8 | "Câu 5" | hộp trắc nghiệm 5 |
| 8 | 2 | 0 | 9600 dxa | 0D87D3 sz=8 | "Câu 6" | hộp trắc nghiệm 6 |
| 9 | 2 | 0 | 9600 dxa | 0D87D3 sz=8 | "Câu 7" | hộp trắc nghiệm 7 |
| 10 | 2 | 0 | 9600 dxa | 0D87D3 sz=8 | "Câu 8" | hộp trắc nghiệm 8 |
| 11 | 2 | 0 | 9600 dxa | 0D87D3 sz=8 | "Câu 9" | hộp trắc nghiệm 9 |
| 12 | 2 | 0 | 9600 dxa | 0D87D3 sz=8 | "Câu 10" | hộp trắc nghiệm 10 |
| 13 | 2 | 0 | 9600 dxa | 0D87D3 sz=8 | "Bài 1" | hộp tự luận 1 |
| 14 | 2 | 0 | 9600 dxa | 0D87D3 sz=8 | "Bài 2" | hộp tự luận 2 |
| 15 | 2 | 0 | 9600 dxa | 0D87D3 sz=8 | "Bài 3" | hộp tự luận 3 |
| 16 | 2 | 0 | 9600 dxa | 0D87D3 sz=8 | "Bài 4" | hộp tự luận 4 |
| 17 | 2 | 0 | 9600 dxa | 0D87D3 sz=8 | "Bài 5" | hộp tự luận 5 |
| 18 | 2 | 0 | 9600 dxa | 0D87D3 sz=8 | "Bài 6" | hộp tự luận 6 |
| 19 | 2 | 0 | 9600 dxa | 0D87D3 sz=8 | "Bài 1" | hộp BTVN 1 |
| 20 | 2 | 0 | 9600 dxa | 0D87D3 sz=8 | "Bài 2" | hộp BTVN 2 |
| 21 | 2 | 0 | 9600 dxa | 0D87D3 sz=8 | "Bài 3" | hộp BTVN 3 |
| 22 | 2 | 0 | 9600 dxa | 0D87D3 sz=8 | "Bài 4" | hộp BTVN 4 |
| 23 | 2 | 10 | 9600 dxa | 0D87D3 sz=8 | "1" | bảng đáp án: hàng 1 là "1"–"10" (header nền xanh 0D87D3 chữ trắng), hàng 2 là "A","D","B","C","A","D","B","C","B","D" |

Tổng cộng: 23 bảng = 2 khung lý thuyết (1 hàng, viền cyan 1.5pt) + 10 hộp Câu + 10 hộp Bài + 1 bảng đáp án.

Bảng Tbl 23 tương đương chức năng với bảng 1 của aaa (đáp án trắc nghiệm). So sánh:

- aaa Tbl 1 hàng 1: 1A, 2D, 3B, 4C, 5A, 6D, 7B, 8C, 9B, 10D (10 cặp gộp).
- hw Tbl 23 hàng 1: 1, 2, 3, 4, 5, 6, 7, 8, 9, 10 (số câu); hàng 2: A, D, B, C, A, D, B, C, B, D (đáp án). Tách thành 2 hàng.
- Cùng bộ đáp án: 1A, 2D, 3B, 4C, 5A, 6D, 7B, 8C, 9B, 10D.

### 3.4 Đặc tính `tblW`, `cantSplit`, `shd`, `gridCol`

| | aaa (cả 2 bảng) | hw (Tbl 1–22) | hw (Tbl 23) |
|---|---|---|---|
| `tblW` | `w:w="0" w:type="auto"` (auto-fit) | `w:w="9600" w:type="dxa"` (cố định, 16.94 cm) | `w:w="9600" w:type="dxa"` |
| `tblInd` | `w="-5" type="dxa"` | không đặt (indent mặc định) | không đặt |
| `tblStyle` | `TableGrid` (khai báo border mảnh ngầm) | `Table` (không có border ngầm; border khai báo tường minh) | `Table` |
| `tblBorders` | không khai báo tường minh | `00B0F0 sz=12` (Tbl 1–2) hoặc `0D87D3 sz=8` (Tbl 3–23) | `0D87D3 sz=8` |
| `gridCol` | 10 cột, w lần lượt 787 + 9×963 dxa | 0 (LibreOffice/Pandoc không sinh `tblGrid` cho bảng không có cột định trước — kiểu dùng `<w:tcW>` để xác định) | 10 cột, mỗi cột 960 dxa |
| `cantSplit` | 0 | 1 (Tbl 1–2) hoặc 2 (Tbl 3–22) | 2 |
| `shd` (ô tô nền) | 0 | 1–2 ô mỗi bảng (Tbl 1–22: nền 0D87D3 cho header; Tbl 23: nền 0D87D3 cho cả hàng đầu) | 20 |

### 3.5 Tóm tắt hạng mục 3

- aaa có 2 bảng: 1 bảng đáp án 10 cột kiểu TableGrid mảnh, 1 bảng trống. Không viền đậm, không nền, không `cantSplit`, không `tblBorders` tường minh.
- hw có 23 bảng: 2 khung lý thuyết (1 hàng, viền cyan 1.5pt, nền trắng), 20 hộp câu hỏi (2 hàng, viền xanh 0D87D3 sz=8, header xanh chữ trắng/vàng), 1 bảng đáp án (10 cột 960 dxa, cùng style hộp câu hỏi).
- Pipeline chuyển mọi nhãn/khung nội dung từ text box thành bảng. Tăng 21 bảng, mất hoàn toàn 2 bảng lưới cũ của aaa (Tbl 1 giữ chức năng nhưng đổi cấu trúc; Tbl 2 bảng lưới trống biến mất).
- Bộ đáp án trắc nghiệm giống nhau (1A, 2D, 3B, 4C, 5A, 6D, 7B, 8C, 9B, 10D) — chỉ thay đổi cách trình bày: aaa gộp 1 hàng "1A"–"10D", hw tách thành 2 hàng.


---

## Hạng mục 4 — Hình ảnh (quan trọng nhất)

### 4.1 Số đếm

| chỉ số | aaa | hw |
|---|---:|---:|
| `<w:drawing>` | 44 | 10 |
| `<pic:pic>` | 32 | 10 |
| `<v:imagedata>` (VML fallback) | 137 | 0 |
| `<v:imagedata r:id=…>` | 137 | 0 |
| `r:embed="…"` trong `document.xml` (tổng) | 35 | 10 |
| `r:embed` duy nhất trong `document.xml` | 17 | 10 |
| image Relationship trong `word/_rels/document.xml.rels` | 125 | 136 |
| Relationship `oleObject` (file `.bin` nhúng OLE) | 123 | 0 |
| file trong `word/media/` | 132 | 143 |
| file dùng trong header/footer (theo header1.xml.rels) | 3 (image126–128) | 2 (image126, 127) |
| file dùng trong footer (theo footer1.xml.rels) | 1 (image129) | 1 (image129) |

Pipeline giữ 132 file `word/media/` của aaa và thêm 11 file mới (rId262.jpg + 10 png), tổng cộng 143. Trong số 143 file, 6 file không tham chiếu từ bất cứ đâu trong docx (orphan — kiểm tra bằng cách đối chiếu `r:embed` trong document/header/footer với danh sách rels).

### 4.2 17 ảnh mà `aaa` nhúng trong body, đối chiếu với `homework`

`aaa` nhúng 17 rId duy nhất trong `document.xml`. Đối chiếu byte size + kích thước pixel (đọc bằng PIL):

| aaa rId | aaa file | byte | kích thước | số lần xuất hiện trong aaa body | trạng thái trong hw | hw rId | hw file | byte | kích thước |
|---|---|---:|---|---:|---|---|---|---:|---|
| rId8 | image1.jpeg | 25 311 | 269×185 | 1 | **giữ nguyên** (đổi tên) | rId262 | rId262.jpg | 25 311 | 269×185 |
| rId10 | image3.png | 1 907 | 307×61 | 1 | **giữ nguyên** | rId265 | rId265.png | 1 907 | 307×61 |
| rId23 | image8.png | 9 403 | 105×93 | 1 | **giữ nguyên** | rId268 | rId268.png | 9 403 | 105×93 |
| rId39 | image14.png | 10 033 | 108×95 | 1 | **giữ nguyên** | rId271 | rId271.png | 10 033 | 108×95 |
| rId40 | image15.png | 5 867 | 64×64 | 1 | **giữ nguyên** | rId274 | rId274.png | 5 867 | 64×64 |
| rId53 | image22.png | 2 050 | 282×59 | 1 | **giữ nguyên** | rId277 | rId277.png | 2 050 | 282×59 |
| rId54 | image23.png | 6 832 | 108×108 | 1 | **giữ nguyên** | rId280 | rId280.png | 6 832 | 108×108 |
| rId55 | hdphoto1.wdp | 5 944 | (WDP, PIL không đọc) | 1 | **thay thế** bằng PNG | rId283 | rId283.png | 1 093 | 32×32 |
| rId56 | image24.png | 3 693 | 296×52 | **18** | **MẤT** | — | — | — | — |
| rId114 | image54.png | 3 895 | 302×55 | 1 | **MẤT** | — | — | — | — |
| rId128 | image62.png | 3 764 | 308×52 | 1 | **MẤT** | — | — | — | — |
| rId145 | image71.png | 67 566 | 268×268 | 1 | **giữ nguyên** | rId304 | rId304.png | 67 566 | 268×268 |
| rId204 | image101.png | 72 928 | 312×312 | 1 | **giữ nguyên** | rId319 | rId319.png | 72 928 | 312×312 |
| rId205 | hdphoto2.wdp | 21 531 | (WDP) | 1 | **MẤT** | — | — | — | — |
| rId220 | image109.png | 3 659 | 296×52 | **2** | **MẤT** | — | — | — | — |
| rId250 | image125.png | 15 188 | 138×138 | 1 | **giữ nguyên** | rId330 | rId330.png | 15 188 | 138×138 |
| rId251 | hdphoto3.wdp | 8 011 | (WDP) | 1 | **MẤT** | — | — | — | — |

**Tóm gọn 17 → 10 trong `homework`:**

- **Giữ nguyên 10** (đổi tên rel): rId8, rId10, rId23, rId39, rId40, rId53, rId54, rId145, rId204, rId250 — tất cả byte-khớp.
- **Thay thế 1**: rId55 (hdphoto1.wdp 5 944B) → rId283 (rId283.png 1 093B, 32×32). Định dạng đổi từ JPEG-XR (WDP) sang PNG, kích thước thay đổi.
- **Mất 6**: rId56, rId114, rId128, rId220 (4 PNG banner trang trí "Câu N" / "Bài N") + rId205, rId251 (2 file WDP).

### 4.3 Hình nào trong `aaa` bị thiếu ở `homework` body — cụ thể

Hai bằng chứng nhận dạng cho mỗi ảnh thiếu: tên file `word/media/`, byte size, kích thước pixel, vị trí xuất hiện trong file XML gốc.

| thiếu | tên file | byte | kích thước | bằng chứng vị trí trong aaa |
|---|---|---:|---|---|
| 1 | `word/media/image24.png` (rId56) | 3 693 | 296×52 PNG | xuất hiện **18 lần** trong `document.xml` ở các `<w:drawing>` số 12, 15, 17, 19, 21, 23, 26, 29, 32, 33, 34, 35, 36, 37, 38, 40, 44 (đếm trong vòng lặp); là banner trang trí đặt cạnh mỗi nhãn "Câu N" / "Bài N" trong text box |
| 2 | `word/media/image54.png` (rId114) | 3 895 | 302×55 PNG | 1 lần ở `<w:drawing>` số 25 (cặp với nhãn "Câu 8") |
| 3 | `word/media/image62.png` (rId128) | 3 764 | 308×52 PNG | 1 lần ở `<w:drawing>` số 27 |
| 4 | `word/media/image109.png` (rId220) | 3 659 | 296×52 PNG | **2 lần** ở `<w:drawing>` số 41, 42 (cặp với "Bài 3" và "Bài 4" của phần nâng cao) |
| 5 | `word/media/hdphoto2.wdp` (rId205) | 21 531 | WDP, JPEG-XR | 1 lần ở `<w:drawing>` số 39, fallback cho ảnh trong suốt |
| 6 | `word/media/hdphoto3.wdp` (rId251) | 8 011 | WDP, JPEG-XR | 1 lần ở `<w:drawing>` số 43, fallback cho ảnh trong suốt |

Tổng số **lượt xuất hiện bị mất** trong body: 18 + 1 + 1 + 2 + 1 + 1 = **24 lượt** (từ 35 trong aaa xuống 10 trong hw, mất 25; chênh 1 do rId55 vẫn còn nhưng ở dạng thay thế).

### 4.4 Đặc tính `wp:extent` và kiểu neo

**aaa**: 44 `<w:drawing>`, 43 là `<wp:anchor>` (neo tuyệt đối, positionH/positionV theo paragraph/column), 1 là `<wp:inline>` (rId53). 21/44 thuộc nhóm `<wpg:wgp>` (group shape — bản gốc hay nhóm ảnh + shape để tạo khung). Kích thước `wp:extent` dao động rất rộng: nhỏ nhất `266700 × 266700` EMU (~ 7.4×7.4 mm), lớn nhất `6423660 × 1851660` EMU (~ 178.5×51.4 mm — gần bằng chiều rộng trang).

**hw**: 10 `<w:drawing>`, **tất cả** đều là `<wp:inline>` (chảy theo dòng chữ). Không có `<wpg:wgp>`, không có group. Kích thước `wp:extent` nhỏ hơn nhiều: nhỏ nhất `228600 × 228600` (≈ 6.4×6.4 mm), lớn nhất `1691640 × 754634` (≈ 47.0×21.0 mm).

EMU → mm: `1 mm = 36 000 EMU`.

### 4.5 File trong `word/media/`

| | aaa | hw |
|---|---:|---:|
| `.wmf` | 116 | 116 |
| `.png` | 13 | 23 |
| `.jpeg` | 1 | 1 |
| `.jpg` | 0 | 1 (rId262.jpg) |
| `.wdp` | 3 | 3 |
| tổng | 132 | 143 |
| byte tổng (xấp xỉ) | 644 KB | ~700 KB |

11 file mới ở hw (chỉ có ở hw, không có ở aaa): `rId262.jpg`, `rId265.png`, `rId268.png`, `rId271.png`, `rId274.png`, `rId277.png`, `rId280.png`, `rId283.png`, `rId304.png`, `rId319.png`, `rId330.png`. Tất cả 11 file này có byte size bằng chính xác với file tương ứng trong aaa (trừ rId55 hdphoto1.wdp đổi thành rId283.png 1093B) — pipeline **copy-paste** ảnh từ aaa và đổi tên, không tự sinh ảnh mới.

### 4.6 OLE objects (nhúng công thức / ảnh OLE)

| | aaa | hw |
|---|---:|---:|
| Relationship `oleObject` trong `document.xml.rels` | 123 | 0 |
| File trong `word/embeddings/` | (có) | (rỗng/không có) |
| `<w:object>` trong `document.xml` | 123 | 0 |
| `<o:OLEObject>` | 123 | 0 |

`aaa` nhúng 123 đối tượng OLE (gần như chắc chắn là ảnh bitmap của công thức toán — xem hạng mục 5). Pipeline bỏ hết, dùng OMML vector thay thế (xem hạng mục 5).

### 4.7 Tóm tắt hạng mục 4

- **Mức độ thay thế ảnh trong body rất cao**: 17 ảnh duy nhất trong aaa body → 10 ảnh duy nhất trong hw body. **6 ảnh bị mất hoàn toàn khỏi body** (1 banner lặp 18 lần + 2 banner lặp 1 lần + 1 banner lặp 2 lần + 2 WDP fallback).
- **6 ảnh mất** cùng có chung đặc điểm: là các dải banner ngang tỉ lệ ~296×52 hoặc ~302×55 (dùng làm nền/dải trang trí cho nhãn "Câu N" / "Bài N" đặt trong text box). Pipeline chuyển các nhãn này thành ô bảng (xem hạng mục 2/3) nên không cần banner nữa.
- **Không có ảnh mới nào được tạo**; các file mới trong `word/media/` của hw chỉ là bản copy đổi tên của ảnh có sẵn trong aaa.
- **123 OLE objects** (gần như chắc chắn là ảnh raster công thức) bị loại bỏ hoàn toàn.
- **Kiểu neo đảo ngược**: 43/44 aaa là anchor tuyệt đối, 10/10 hw là inline.


---

## Hạng mục 5 — Công thức toán

### 5.1 Số đếm hai bên

| | aaa | hw | ghi chú |
|---|---:|---:|---|
| `<m:oMath>` (mở + đóng) | 58 (29+29) | **0** | hw dùng prefix `ns5:` |
| `<ns5:oMath>` (mở + đóng) | 0 | 258 (129+129) | chỉ có ở hw |
| `<m:oMathPara>` (mở + đóng) | 18 (9+9) | **0** | |
| `<m:f>` (phân số) | 68 | 0 | |
| `<m:num>` | 68 | 0 | |
| `<m:den>` | 68 | 0 | |
| `<m:sSup>` (lũy thừa trên) | 4 | 0 | |
| `<m:sup>` | 4 | 0 | |
| `<m:e>` (cơ số lũy thừa) | 9 | 0 | |
| `<m:r>` (math run) | 229 | 0 | |
| `<ns5:f>` | 0 | 220 | |
| `<ns5:num>` | 0 | 220 | |
| `<ns5:den>` | 0 | 220 | |
| `<ns5:sSup>` | 0 | 3 | |
| `<ns5:sup>` | 0 | 3 | |
| `<ns5:e>` | 0 | 26 | |
| `<ns5:r>` (math run) | 0 | 978 | |
| `<w:object>` | 123 | 0 | |
| `<o:OLEObject>` | 123 | 0 | |
| Relationship `oleObject` | 123 | 0 | |
| `<o:OLEObject ProgID>` | `Equation.DSMT4` × 123 | — | Equation Editor 3.0 cũ |

### 5.2 Bản gốc là OMML thật, ảnh, hay OLE?

`aaa` dùng **ba** dạng song song:

1. **OMML thật** (vector Office MathML): 38 khối — 29 `<m:oMath>` đứng độc lập + 9 `<m:oMathPara>` (mỗi cái bọc 1 `<m:oMath>`). Tổng cộng 38 phương trình vector. Cấu trúc chứa `<m:f>` (phân số), `<m:num>`, `<m:den>`, `<m:sSup>`, `<m:sup>`, `<m:e>`, `<m:r>`.
2. **OLE Equation Editor 3.0**: 123 đối tượng OLE với `<o:OLEObject Type="Embed" ProgID="Equation.DSMT4" ShapeID="_x0000_i1026" DrawAspect="Content" r:id="…">`. Khi mở bằng Word, mỗi đối tượng sẽ render bằng Equation Editor (công cụ cũ của Microsoft). Trỏ đến `embeddings/oleObject*.bin`. Đây là ảnh OLE — nhúng nguyên khối Equation Editor, KHÔNG phải OMML vector.
3. **Ảnh bitmap trong math**: 0 (không có `<v:imagedata>` nào nằm trong `<m:oMath>`/`<m:oMathPara>`).

Cấu trúc điển hình của một OLE math trong `aaa` (mẫu đầu tiên):

```xml
<w:object w:dxaOrig="2592" w:dyaOrig="648" w14:anchorId="7C76A22A">
  <v:shape id="_x0000_i1026" type="#_x0000_t75"
           style="width:129.8pt;height:32.45pt" o:ole="">
    <v:imagedata r:id="rId11" o:title=""/>
  </v:shape>
  <o:OLEObject Type="Embed" ProgID="Equation.DSMT4"
               ShapeID="_x0000_i1026" DrawAspect="Content"
               ObjectID="_1845654316" r:id="rId12"/>
</w:object>
```

`r:id="rId11"` ở `<v:imagedata>` trỏ đến ảnh preview WMF (`media/image4.wmf`); `r:id="rId12"` ở `<o:OLEObject>` trỏ đến file OLE binary `embeddings/oleObject4.bin`. Tổng số 123 cặp (rId) như vậy.

### 5.3 Tổng số biểu thức toán hai bên

| | aaa | hw |
|---|---:|---:|
| OMML (mỗi phương trình là 1 `<m:oMath>` hoặc 1 `<m:oMathPara>`) | 38 | 0 |
| OLE Equation.DSMT4 (cũ) | 123 | 0 |
| OMML thuần vector (prefix `ns5:`) | 0 | 129 |
| **Tổng biểu thức toán** | **161** | **129** |

Chênh 32 biểu thức: `aaa` có 161 cách biểu diễn toán (38 OMML + 123 OLE); `hw` có 129 OMML. Pipeline **không** chuyển 1-1 từng biểu thức OLE/OMML của aaa thành 1 biểu thức OMML mới. Có thể: (a) nhiều OLE trong aaa cùng biểu diễn một biểu thức (preview image + OLE binary) và pipeline gộp lại, hoặc (b) một số biểu thức aaa là nhãn trang trí bị bỏ.

### 5.4 Cấu trúc chi tiết `<m:oMath>` trong aaa

Tất cả 38 khối OMML trong aaa dùng:

- `<m:f>` (68 phân số, cân bằng 68 `<m:num>` và 68 `<m:den>`) — đa số là phân số.
- `<m:sSup>` (4) + `<m:sup>` (4) + `<m:e>` (9) — một số biểu thức có lũy thừa trên.
- `<m:r>` (229) — math run, mang ký tự toán (`<m:t>`) và style.

Không có `<m:rad>`, `<m:bar>`, `<m:deg>`, `<m:sum>`, `<m:integral>`, `<m:matrix>`, `<m:eqArr>` — không có căn bậc hai, tích phân, ma trận, sắp xếp phương trình.

### 5.5 Cấu trúc chi tiết `<ns5:oMath>` trong homework

- 129 `<ns5:oMath>`.
- 78/129 (60%) có chứa primitive OMML (ít nhất một trong: f, num, den, rad, sup, sub, e, frac, bar, sSup, sSub). 51 còn lại chỉ có `<ns5:r>` thuần.
- 220 `<ns5:f>` + 220 `<ns5:num>` + 220 `<ns5:den>`: cân bằng hoàn toàn.
- 3 `<ns5:sSup>` + 3 `<ns5:sup>` + 26 `<ns5:e>`: lũy thừa.
- 978 `<ns5:r>` (math run): nhiều hơn 229 ở aaa (~4.3×) — phù hợp vì pipeline sinh nhiều phương trình con bên trong phân số.

### 5.6 Tóm tắt hạng mục 5

- `aaa` dùng kết hợp hai dạng: OMML vector (38 biểu thức) + OLE Equation.DSMT4 cũ (123 đối tượng). Không có ảnh bitmap cho math.
- `hw` thuần OMML vector (129 biểu thức, namespace prefix `ns5:`), 0 OLE, 0 ảnh.
- Pipeline **chuyển hoàn toàn** toán OLE cũ sang OMML vector. Nhưng không 1-1: tổng biểu thức giảm từ 161 xuống 129.
- Tỉ lệ dạng toán cũng lệch: aaa chủ yếu phân số (68/38 ≈ 1.8 phân số/biểu thức), hw cũng chủ yếu phân số (220/129 ≈ 1.7 phân số/biểu thức) — tỉ lệ gần nhau, nghĩa là pipeline bảo tồn đặc tính toán học, chỉ đổi định dạng biểu diễn.


---

## Hạng mục 6 — Màu & viền

### 6.1 `<w:shd>` (shading — tô nền)

| | aaa | hw |
|---|---:|---:|
| tổng `<w:shd>` | 10 | 62 |
| `w:val` (clear / solid / etc) | 10×`clear` | 62×`clear` |
| `w:fill` (màu nền) | `FFFFFF` ×10 | `FFFFFF` ×22, `0D87D3` ×30, `E0F2FE` ×10 |

aaa: mỗi `<w:shd>` đều tô nền trắng (FFFFFF). Không có tô nền màu.

hw: 30 ô tô nền xanh dương `0D87D3` (header bảng câu hỏi + bảng đáp án), 10 ô tô nền xanh nhạt `E0F2FE` (hàng đáp án), 22 ô tô nền trắng (chủ yếu khung lý thuyết).

### 6.2 `<w:color>` (màu chữ) — tập giá trị `w:val`

aaa (16 mã hex khác nhau):

| mã | số lần | |
|---|---:|---|
| `000000` | 205 | đen mặc định |
| `0000FF` | 154 | xanh dương |
| `0F4761` | 127 | xanh dương đậm (mã theme) |
| `FFFF00` | 84 | vàng |
| `FF0000` | 46 | đỏ |
| `EE0000` | 31 | đỏ đậm |
| `0000CC` | 3 | xanh dương |
| `0066FF` | 4 | xanh dương sáng |
| `0099FF` | 4 | xanh dương nhạt |
| `FF6600` | 2 | cam |
| `3333FF` | 1 | xanh dương tím |
| `0090D6` | 4 | xanh cyan |
| `F7F7F7` | 9 | xám rất nhạt |
| `002060` | 6 | xanh navy |
| `009900` | 8 | xanh lá |
| `FFFFFF` | 18 | trắng |

hw (5 mã hex khác nhau):

| mã | số lần | |
|---|---:|---|
| `FFFF00` | 60 | vàng (chữ "Câu N", "Bài N") |
| `0000CC` | 10 | xanh dương (tiêu đề chính) |
| `FFFFFF` | 10 | trắng (chữ số trong header bảng) |
| `FF0000` | 8 | đỏ (tiêu đề phân mục) |
| `008000` | 2 | xanh lá ("Phần cơ bản:", "Phần nâng cao:") |

### 6.3 Màu chỉ có ở một bên

**Chỉ có ở `aaa`** (không xuất hiện trong `<w:color w:val>` của hw): `0066FF`, `0099FF`, `0000FF`, `FF6600`, `3333FF`, `0090D6`, `EE0000`, `F7F7F7`, `002060`, `009900`, `0F4761`.

**Chỉ có ở `hw`** (không xuất hiện trong `<w:color w:val>` của aaa): `008000`, `E0F2FE` (chỉ trong `<w:shd w:fill>`), `00B0F0` (chỉ trong `<w:tblBorders w:color>`).

### 6.4 `<w:pBdr>` (viền đoạn)

| | aaa | hw |
|---|---:|---:|
| tổng `<w:pBdr>` | 80 | 0 |
| màu dùng | `0D87D3` | — |

aaa có 80 đoạn có viền (thường là 1px màu `0D87D3` quanh đoạn "KIẾN THỨC CƠ BẢN", "CÁC DẠNG BÀI TẬP", v.v.). hw không dùng `<w:pBdr>` nào — chuyển sang `<w:tblBorders>` của bảng.

### 6.5 `<w:tblBorders>` (viền bảng)

| | aaa | hw |
|---|---:|---:|
| tổng `<w:tblBorders>` | 0 | 23 |
| màu dùng | — | `0D87D3` (Tbl 3–23) + `00B0F0` (Tbl 1–2) |

aaa dùng `tblStyle="TableGrid"` (border ngầm), không khai báo `tblBorders` tường minh. hw dùng `tblStyle="Table"` (không có border ngầm) + khai báo `tblBorders` tường minh với 2 màu:

- `00B0F0` (cyan, sz=12) — Tbl 1 và 2 (khung lý thuyết).
- `0D87D3` (xanh dương đậm, sz=8) — Tbl 3–23 (hộp câu hỏi và bảng đáp án).

### 6.6 `<w:tcBorders>` (viền ô)

Cả hai bên = 0. Tất cả border đều dùng `<w:tblBorders>` (viền bảng) chứ không ghi đè từng ô.

### 6.7 `<w:highlight>` (highlight text)

Cả hai bên = 0.

### 6.8 Tóm tắt hạng mục 6

- Tập màu `aaa` rất rộng (16 mã hex) do nội dung dùng nhiều sắc độ cho văn bản lý thuyết + câu hỏi. Tập màu `hw` thu gọn còn 5 mã hex cho văn bản, thêm 2 mã hex cho viền/tô nền.
- Mất 11 mã màu aaa: `0066FF`, `0099FF`, `0000FF`, `FF6600`, `3333FF`, `0090D6`, `EE0000`, `F7F7F7`, `002060`, `009900`, `0F4761`.
- Có 3 mã mới chỉ ở hw: `008000` (xanh lá cây cho tiêu đề phần), `E0F2FE` (xanh nhạt cho hàng đáp án), `00B0F0` (cyan cho viền khung lý thuyết).
- Cơ chế viền đổi: aaa dùng `<w:pBdr>` quanh 80 đoạn văn (viền đoạn); hw dùng `<w:tblBorders>` quanh 23 bảng (viền bảng).


---

## Hạng mục 7 — Font & cỡ chữ

### 7.1 `docDefaults` trong `word/styles.xml`

**aaa**:

```xml
<w:docDefaults>
  <w:rPrDefault>
    <w:rPr>
      <w:rFonts w:asciiTheme="minorHAnsi" w:eastAsiaTheme="minorHAnsi" w:hAnsiTheme="minorHAnsi" w:cstheme="minorBidi"/>
      <w:sz w:val="22"/><w:szCs w:val="22"/>
      <w:lang w:val="en-US" w:eastAsia="en-US" w:bidi="ar-SA"/>
    </w:rPr>
  </w:rPrDefault>
  <w:pPrDefault>
    <w:pPr><w:spacing w:after="160" w:line="259" w:lineRule="auto"/></w:pPr>
  </w:pPrDefault>
</w:docDefaults>
```

- Cỡ chữ mặc định: 11pt (sz=22 half-point).
- Font mặc định: theo theme `minorHAnsi` (cần xem theme1.xml để biết theme map sang font nào).
- Khoảng cách đoạn: after=160 twips (≈ 2.82 mm), line=259 (1.08×).

**hw**:

```xml
<w:docDefaults>
  <w:rPrDefault>
    <w:rPr>
      <w:rFonts w:ascii="Palatino Linotype" w:asciiTheme="minorHAnsi" w:cs="Times New Roman" w:cstheme="minorBidi" w:eastAsiaTheme="minorHAnsi" w:hAnsi="Palatino Linotype" w:hAnsiTheme="minorHAnsi" />
      <w:sz w:val="24" /><w:szCs w:val="24" />
      <w:lang w:bidi="ar-SA" w:eastAsia="en-US" w:val="en-US" />
      <w:color w:val="000000" />
    </w:rPr>
  </w:rPrDefault>
  <w:pPrDefault>
    <w:pPr><w:spacing w:after="40" w:before="0" w:line="276" w:lineRule="auto" /><w:jc w:val="left" /></w:pPr>
  </w:pPrDefault>
</w:docDefaults>
```

- Cỡ chữ mặc định: 12pt (sz=24 half-point).
- Font mặc định: `Palatino Linotype` ép cứng (cả `w:ascii` lẫn `w:hAnsi`).
- Màu chữ mặc định: đen 000000.
- Khoảng cách đoạn: after=40 twips (≈ 0.71 mm), line=276 (1.15×), jc=left.

**So sánh**: hw đổi font mặc định từ theme sang Palatino Linotype, cỡ từ 11pt lên 12pt, màu đen mặc định được khai báo tường minh.

### 7.2 Font khai báo trong `styles.xml` (`w:rFonts/@w:ascii`)

| | aaa | hw |
|---|---|---|
| tập font | Calibri, Cambria, Palatino Linotype, Tahoma, Times New Roman | **Palatino Linotype** (1) |

`hw` chỉ dùng **một** font trong styles. aaa khai báo 5.

### 7.3 Font xuất hiện trong `document.xml` (`w:rFonts/@w:ascii`), kèm số lần

| font | aaa | hw |
|---|---:|---:|
| Palatino Linotype | 643 | **80** |
| Cambria Math | 306 | 0 |
| LM Roman 12 | 90 | 0 |
| Times New Roman | 42 | 0 |
| MS Gothic | 40 | 0 |
| Calibri | 33 | 0 |
| Segoe UI Emoji | 11 | 0 |
| UTM Avo | 8 | 0 |
| Aptos | 6 | 0 |
| **Tổng** | **1179** | **80** |

Trong `aaa`, ngoài Palatino Linotype còn có: Cambria Math (font cho toán OMML), LM Roman 12 (font LaTeX/Latin Modern cho math từ Equation Editor), Times New Roman (font dự phòng), MS Gothic (font Đông Á), Calibri (font theme Office), Segoe UI Emoji, UTM Avo (font tiếng Việt), Aptos (font Office 2024). Phong phú vì file gốc tổng hợp nhiều nguồn (Word + Equation Editor + LaTeX chuyển qua).

`hw` chỉ dùng Palatino Linotype trong body. Không có math font riêng (vì OMML dùng font mặc định).

### 7.4 Font trong `header1.xml` / `footer1.xml`

| | aaa | hw |
|---|---|---|
| header1.xml | không khai báo font (dùng default) | Palatino Linotype ×3 |
| footer1.xml | Nunito SemiBold ×1 | Palatino Linotype ×1 |

`hw` ép cứng font header/footer là Palatino Linotype. `aaa` header không khai báo font (dùng default theme), footer dùng `Nunito SemiBold` (1 lần).

### 7.5 Cỡ chữ `<w:sz>` xuất hiện trong `document.xml`

| sz (half-point) | pt | aaa | hw |
|---:|---:|---:|---:|
| 18 | 9 | 4 | 0 |
| 24 | 12 | 983 | 22 |
| 25 | 12.5 | 0 | 68 |
| 26 | 13 | 1 | 0 |
| 28 | 14 | 28 | 0 |

aaa chủ yếu 12pt (sz=24) cho văn bản, 14pt cho tiêu đề/số trang. hw phần lớn 12.5pt (sz=25) — dùng cho nhãn "Câu N" / "Bài N" trong ô bảng, 12pt cho phần còn lại.

### 7.6 Tóm tắt hạng mục 7

- aaa: 9 font trong document.xml + 5 font khai báo trong styles.xml. Cỡ chữ đa dạng 9–14pt, mặc định 11pt.
- hw: 1 font duy nhất (Palatino Linotype) trong toàn bộ body. Cỡ chữ chỉ 2 mức: 12pt và 12.5pt, mặc định 12pt.
- Pipeline **đơn giản hóa hệ font** về một font duy nhất và chuẩn hóa cỡ chữ về 12pt ± nửa cỡ. Không còn Cambria Math / LM Roman 12 (toán giờ dùng font mặc định) và không còn MS Gothic (Đông Á giờ dùng font mặc định).


---

## Hạng mục 8 — Header/Footer

### 8.1 File có trong `word/`

| | aaa | hw |
|---|---|---|
| `word/header1.xml` | có (26 883 byte) | có (5 693 byte) |
| `word/footer1.xml` | có (4 497 byte) | có (3 665 byte) |
| `word/header2.xml` … `headerN.xml` | không | không |
| `word/footer2.xml` … `footerN.xml` | không | không |

Cả hai bên đều chỉ có đúng 1 header + 1 footer. Khác biệt kích thước: aaa header nặng gấp ~4.7× hw header (do dùng nhiều text run riêng + 2 trang-đánh-số).

### 8.2 Nội dung text

**aaa `header1.xml`** (7 text run):

| # | text | ghi chú |
|---:|---|---|
| 1 | `"1"` | số trang, nằm trong field code |
| 2 | `"1"` | số trang (lần 2 — 2 instance của field) |
| 3 | `"P"` | một phần chữ "PHIẾU" (tách nhỏ) |
| 4 | `"HIẾU BÀI TẬP "` | phần còn lại "PHIẾU BÀI TẬP " |
| 5 | `"TOÁN"` | |
| 6 | `" 7"` | |
| 7 | `" CÔ LINH ORI"` | |

**aaa `footer1.xml`** (1 text run):

| # | text | ghi chú |
|---:|---|---|
| 1 | `"                      "` | khoảng trắng dài |

**hw `header1.xml`** (4 text run):

| # | text | ghi chú |
|---:|---|---|
| 1 | `"  PHIẾU BÀI TẬP TOÁN 7 CÔ LINH ORI"` | gộp 1 dòng |
| 2 | `"Trang "` | chữ "Trang " |
| 3 | `"1"` | số trang (cached value của `<w:fldSimple w:instr="PAGE">`) |
| 4 | `" "` | khoảng trắng |

**hw `footer1.xml`** (1 text run):

| # | text | ghi chú |
|---:|---|---|
| 1 | `"Toán 7 - Phiếu bài tập số 2"` | |

### 8.3 Field số trang

| | aaa | hw |
|---|---|---|
| kiểu field | complex (`<w:instrText>`) | simple (`<w:fldSimple w:instr="PAGE">`) |
| nội dung field | ` PAGE   \* MERGEFORMAT ` | `PAGE` |
| số lần xuất hiện trong header | 2 | 1 |

Cả hai bên đều dùng field `PAGE` cho số trang; chỉ khác cú pháp. aaa dùng cú pháp phức tạp (instrText) với 2 instance; hw dùng cú pháp đơn giản với 1 instance.

### 8.4 Hình ảnh nhúng trong header/footer

| | aaa | hw |
|---|---:|---:|
| `header1.xml`: `<a:blip r:embed>` | 2 | 2 |
| `footer1.xml`: `<a:blip r:embed>` | 1 | 1 |
| `header1.xml`: `<w:drawing>` | 2 | 2 |
| `footer1.xml`: `<w:drawing>` | 1 | 1 |
| header image refs (theo `header1.xml.rels`) | rId1=image126.png, rId2=image127.png, rId3=image128.png | rId1=image126.png, rId2=image127.png |
| footer image ref (theo `footer1.xml.rels`) | rId1=image129.png | rId1=image129.png |

Cùng file ảnh header/footer dùng chung:
- `image126.png` (11 876 byte) — icon cuốn sách header.
- `image127.png` (6 554 byte) — dải sọc xéo góc phải header.
- `image128.png` (6 554 byte) — chỉ ở aaa; hw bỏ file này và rel tương ứng.
- `image129.png` (3 353 byte) — icon footer.

`image128.png` ở aaa có byte size giống image127.png (6 554B) — hai file gần như trùng nhau (có thể là 2 bản sao).

### 8.5 Bố cục header

**aaa header**: dùng 2 text box (mc:AlternateContent) + 2 PAGE field, nhiều `<w:r>` riêng biệt. Có 1 paragraph phức tạp chứa cả ảnh lẫn text.

**hw header**: dùng 1 bảng 2 cột (`<w:tbl>` 9600dxa, 2 cột 6800+2800) với `<w:tblBorders>` chỉ có viền dưới màu `0000CC` sz=6. Cột trái chứa icon sách + dòng chữ "PHIẾU BÀI TẬP TOÁN 7 CÔ LINH ORI". Cột phải chứa "Trang X" + dải sọc xéo. Có `<w:trPr><w:cantSplit/></w:trPr>`. Tổng `<w:drawing>` = 2 (icon sách + dải sọc xéo).

### 8.6 Bố cục footer

**aaa footer**: 1 ảnh duy nhất (dải màu sọc), không có text ngoài khoảng trắng.

**hw footer**: 1 ảnh (dải màu sọc) + 1 dòng text "Toán 7 - Phiếu bài tập số 2". Text dùng font Palatino Linotype.

### 8.7 Tóm tắt hạng mục 8

- aaa header phức tạp: 26 KB, 7 text run rời, 2 field số trang, 2 ảnh. hw header gọn: 5.7 KB, 1 bảng 2 cột, 4 text run, 1 field số trang, 2 ảnh.
- aaa footer rỗng text; hw footer có tiêu đề "Toán 7 - Phiếu bài tập số 2".
- Cùng 3 file ảnh dùng chung (image126/127/129); aaa có thêm 1 ảnh image128 mà hw bỏ.
- Cú pháp field đổi: complex → simple.


---

## Hạng mục 9 — Số trang thực tế (render PDF)

### 9.1 Lệnh render

```bash
soffice --headless --convert-to pdf --outdir /tmp/render-aaa /tmp/recon-aaa/aaa.docx
soffice --headless --convert-to pdf --outdir /tmp/render-hw /tmp/recon-homework/homework.docx
```

LibreOffice 24.2.7.2 dùng để render. Đầu ra: `aaa.pdf` (676 239 byte), `homework.pdf` (340 915 byte).

### 9.2 Số trang (`pdfinfo`)

| | aaa | hw |
|---|---:|---:|
| số trang | **10** | **8** |
| kích thước trang | 595.304 × 841.890 pt (A4) | 595.304 × 841.890 pt (A4) |

`aaa` dài hơn `homework` 2 trang. Cùng khổ A4.


---

## Hạng mục 10 — So sánh trang 1 render PNG

### 10.1 File

| | aaa | hw |
|---|---|---|
| PDF nguồn | `/tmp/render-aaa/aaa.pdf` (676 239 B) | `/tmp/render-hw/homework.pdf` (340 915 B) |
| PNG trang 1 | `docs/_recon/png/aaa_p1-1.png` (209 397 B) | `docs/_recon/png/homework-original-p1-1.png` (130 728 B) |
| kích thước ảnh | 827 × 1170 px (A4 @ 100 dpi) | 827 × 1170 px |

### 10.2 Khác biệt nhìn thấy được

**Header (đầu trang)**:

- aaa: chữ "PHIẾU BÀI TẬP TOÁN 7 CÔ LINH ORI" ở vị trí giữa-trái, đè bởi 3 ảnh chibi học sinh ở góc phải (ảnh nhóm học sinh), icon cuốn sách nhỏ ở góc trái trên cùng. Có thêm text box "Chúc các em học" (bị cắt ngoài lề phải trang) — kết quả của text box neo tuyệt đối ở vị trí posH = 5 182 870 EMU (~143.97 mm từ lề trái, vượt chiều rộng vùng text).
- hw: chữ "PHIẾU BÀI TẬP TOÁN 7 CÔ LINH ORI" căn trái trong bảng 2 cột ở header, "Trang 1" ở cột phải. Icon cuốn sách ở góc trái. 3 ảnh chibi học sinh **chuyển xuống dưới header** (trong body, ngay dưới tiêu đề chính). Không còn text box "Chúc các em học" tràn lề.

**Tiêu đề chính**:

- aaa và hw: cùng dòng "NHÂN, CHIA SỐ HỮU TỈ" màu xanh dương đậm, căn giữa. Cỡ chữ tương đương.

**Khu vực "KIẾN THỨC CƠ BẢN"** (phần A):

- aaa: chữ "A" trong ô vuông cyan + chữ "KIẾN THỨC CƠ" (bị cắt — chỉ hiện "KIẾN THỨC CƠ" thay vì "KIẾN THỨC CƠ BẢN"; nguyên nhân là text box có width 1 609 090 EMU không đủ chứa toàn bộ text, và khi render bằng LibreOffice ký tự "BẢN" bị ẩn).
- hw: chỉ có chữ "A" trong ô xanh dương nhỏ, không có dòng "KIẾN THỨC CƠ BẢN" — phần text "KIẾN THỨC CƠ BẢN" hoàn toàn bị bỏ.

**Tiêu đề phụ "1. Nhân, chia hai số hữu tỉ" và "2. Tính chất"**:

- aaa: chữ đỏ đậm có gạch chân bên dưới.
- hw: chữ đỏ đậm **không gạch chân**, kích thước hơi nhỏ hơn.

**Khung lý thuyết (hộp cyan chứa nội dung lý thuyết)**:

- aaa: viền cyan, có icon bóng đèn ở góc trái, có 2 khung (mỗi khung là 1 text box anchored lớn). Nội dung chứa cả công thức OMML vector.
- hw: viền cyan (cùng), có icon bóng đèn ở góc trái (cùng), 2 khung lý thuyết (cùng), nội dung text + math vector giống aaa nhưng bố trí gọn hơn, dòng "Với x = a/b; y = c/d" và "ta có" nằm trên cùng 1 hàng (cải thiện từ aaa).

**Phần "*Chú ý:"**:

- aaa: có icon dấu chấm than tròn màu cam ở đầu dòng.
- hw: không có icon dấu chấm than — chỉ có dòng text "*Chú ý:" đơn thuần.

**Khu vực "CÁC DẠNG BÀI TẬP" (phần B)**:

- aaa: chữ "B" trong ô vuông cyan + chữ "CÁC DẠNG BÀI TẬP" (text box) + icon "?" tròn ở góc trái.
- hw: chỉ có chữ "B" trong ô xanh dương nhỏ + icon "?" tròn (cùng), không có dòng "CÁC DẠNG BÀI TẬP" — bỏ text.

**Câu hỏi trắc nghiệm trên trang 1**:

- aaa: trang 1 đã chứa "Câu 1" và "Câu 2" (trắc nghiệm 4 phương án A/B/C/D), mỗi câu có banner xanh dương ngang chứa nhãn "Câu N" vàng ở góc trên-trái.
- hw: trang 1 **không có** câu hỏi nào. Phần "I. Bài tập trắc nghiệm" chỉ xuất hiện dưới dạng tiêu đề đỏ đậm, các câu hỏi sẽ nằm ở trang sau. Đây là lý do chính khiến hw ngắn hơn aaa 2 trang.

**Footer (cuối trang)**:

- aaa: chỉ có 1 ảnh dải sọc ngang (gần như trống text).
- hw: có dòng text "Toán 7 - Phiếu bài tập số 2" ở góc trái dưới + ảnh dải sọc ngang.

**Bố cục tổng thể**:

- aaa: header chen chúc, 3 ảnh chibi đè lên header, 1 text box tràn lề phải. Một số text box "KIẾN THỨC CƠ" và "CÁC DẠNG BÀI TẬP" bị cắt ký tự.
- hw: header thoáng, ảnh chibi chuyển xuống body, không có text box tràn lề. Tất cả tiêu đề phân mục nằm gọn trong dòng.

**Màu sắc**:

- Cả hai đều dùng tông xanh dương đậm `0000CC` cho tiêu đề, đỏ cho tiêu đề phân mục, cyan cho viền khung lý thuyết. Khác biệt lớn: aaa có nhiều sắc độ xanh/đỏ rải rác; hw thu gọn còn 5 màu chính cho văn bản.


---

## Tóm tắt cuối

Bảng số liệu tổng hợp hai bên (đếm lại độc lập, không suy diễn):

| chỉ số | aaa | hw | chênh |
|---|---:|---:|---:|
| kích thước file `.docx` (byte) | 701 085 | 652 088 | -49 000 |
| kích thước `word/document.xml` (byte) | 743 064 | 193 391 | -549 673 |
| số `<w:sectPr>` | 4 | 1 | -3 |
| số `<w:tbl>` | 2 | 23 | +21 |
| số `<w:drawing>` | 44 | 10 | -34 |
| số `<w:txbxContent>` | 52 | 0 | -52 |
| số `<mc:AlternateContent>` | 26 | 0 | -26 |
| số `<v:shape>` | 0 | 0 | 0 |
| số `<wps:wsp>` | 26 | 0 | -26 |
| số `<v:imagedata>` | 137 | 0 | -137 |
| số `<w:object>` (OLE) | 123 | 0 | -123 |
| số `<w:object>` ProgID | Equation.DSMT4 ×123 | — | — |
| số `<m:oMath>` (open+close) | 58 | 0 | -58 (chuyển sang `ns5:`) |
| số `<ns5:oMath>` (open+close) | 0 | 258 | +258 |
| số `<m:oMathPara>` (open+close) | 18 | 0 | -18 |
| số `<w:shd>` | 10 | 62 | +52 |
| số `<w:keepNext>` | 10 | 20 | +10 |
| số `<w:cantSplit>` | 0 | 44 | +44 |
| số `<w:pBdr>` | 80 | 0 | -80 |
| số `<w:tblBorders>` | 0 | 23 | +23 |
| `r:embed` (image) trong `document.xml` | 35 (17 unique) | 10 (10 unique) | -25 (tổng) / -7 (unique) |
| Relationship `oleObject` | 123 | 0 | -123 |
| Relationship `image` (trong document.xml.rels) | 125 | 136 | +11 |
| file `word/media/` | 132 | 143 | +11 |
| file dùng trong body (theo r:embed) | 17 unique | 10 unique | -7 |
| font duy nhất trong `document.xml` | 9 | 1 | -8 |
| màu `<w:color w:val>` duy nhất | 16 | 5 | -11 |
| màu `<w:shd w:fill>` duy nhất | 1 (FFFFFF) | 3 (FFFFFF, 0D87D3, E0F2FE) | +2 |
| số trang (PDF qua LibreOffice) | 10 | 8 | -2 |

