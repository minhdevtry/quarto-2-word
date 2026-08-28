# docx-anatomy-raw

Số đo OpenXML thô, đọc từ file, không suy luận. Mỗi bảng dưới đây lấy trực tiếp từ `word/document.xml`, `word/styles.xml`, `word/header*.xml`, `word/footer*.xml`, `word/_rels/document.xml.rels`, `[Content_Types].xml`. Đơn vị: twips → mm dùng `1 mm = 56.6929 twips`; EMU → mm dùng `1 mm = 36000 EMU`.

Nguồn file:

| Nhãn | Đường dẫn |
|---|---|
| homework_template | `quarto-homework/homework_template.docx` (526 556 bytes) |
| homework | `quarto-homework/homework.docx` (652 089 bytes) |
| homework-luy-thua | `quarto-homework/homework-luy-thua.docx` (593 619 bytes) |
| custom_vn_template | `quarto-demo/custom_vn_template.docx` (11 276 bytes) |
| template_vn | `quarto-demo/template_vn.docx` (10 954 bytes) |
| document | `quarto-demo/document.docx` (21 667 bytes) |

Tất cả thư mục tạm đã unzip nằm trong `docs/_recon/unzipped/<tên>/` (giữ lại vì còn tham chiếu chéo từ evidence dưới). PDF render phục vụ đếm trang nằm trong `docs/_recon/pdf/`. Ảnh PNG trang 1 ở `docs/_recon/png/`.

---

## Phần 1 — Style name pandoc thực sự dùng

### 1.1 `homework.docx` (thành phẩm) vs `homework_template.docx` (template)

Đếm tất cả giá trị `w:val` của `w:pStyle` / `w:rStyle` xuất hiện trong `word/document.xml`. Cột "có trong template?" đối chiếu với `w:styleId` định nghĩa trong `word/styles.xml` của `homework_template.docx` (file `homework_template/word/styles.xml`).

Template `homework_template.docx/styles.xml` định nghĩa **35 styleId**:

```
character: BookTitle, CommentReference, Emphasis, IntenseEmphasis, IntenseReference,
           Strong, SubtleEmphasis, SubtleReference
paragraph: BalloonText, BodyText, Caption, CommentSubject, CommentText, Footer, Header,
           Heading1..Heading9, IntenseQuote, ListParagraph, NormalWeb, NoSpacing,
           Quote, Revision, Subtitle, Title, TOCHeading
table:     TableGrid
```

| style name | loại | số lần dùng trong `homework.docx` | có trong `homework_template/styles.xml`? |
|---|---|---:|---|
| BodyText | paragraph | 85 | có |
| FirstParagraph | paragraph | 4 | **không** |
| Normal | paragraph | 3 | **không** (chỉ có NormalWeb, không có Normal) |
| Title | paragraph | 2 | có |
| Compact | paragraph | 1 | **không** |

Trích thuộc tính từ `homework_template/word/styles.xml` cho từng style pandoc dùng (nếu có):

| style | font (`w:rFonts`) | sz half-pt | spacing (`w:spacing`) | ind (`w:ind`) | jc | basedOn |
|---|---|---:|---|---|---|---|
| BodyText | `ascii="Palatino Linotype" hAnsi="Palatino Linotype" cs="Times New Roman"` | 24 | `before=0 after=40 line=276 lineRule=auto` | `firstLine=0` | left | Normal |
| FirstParagraph | (không định nghĩa trong template) | — | — | — | — | — |
| Normal | (không định nghĩa — chỉ có `NormalWeb` ở template) | — | — | — | — | — |
| Title | `asciiTheme="majorHAnsi" eastAsiaTheme="majorEastAsia" hAnsiTheme="majorHAnsi" cstheme="majorBidi" ascii="Palatino Linotype" hAnsi="Palatino Linotype" cs="Times New Roman"` | 30 | `after=100 line=240 lineRule=auto before=60` | (không) | center | Normal |
| Compact | (không định nghĩa) | — | — | — | — | — |

Nguyên văn block `<w:style ...>` của `BodyText` và `Title` trong template:

```xml
<!-- homework_template/word/styles.xml — BodyText -->
<w:style w:type="paragraph" w:styleId="BodyText">
  <w:name w:val="Body Text"/>
  <w:basedOn w:val="Normal"/>
  <w:link w:val="BodyTextChar"/>
  <w:uiPriority w:val="1"/>
  <w:qFormat/>
  <w:pPr>
    <w:spacing w:before="0" w:after="40" w:line="276" w:lineRule="auto"/>
    <w:ind w:firstLine="0"/>
    <w:jc w:val="left"/>
  </w:pPr>
  <w:rPr>
    <w:rFonts w:ascii="Palatino Linotype" w:hAnsi="Palatino Linotype" w:cs="Times New Roman"/>
    <w:sz w:val="24"/>
    <w:szCs w:val="24"/>
  </w:rPr>
</w:style>

<!-- homework_template/word/styles.xml — Title -->
<w:style w:type="paragraph" w:styleId="Title">
  <w:name w:val="Title"/>
  <w:basedOn w:val="Normal"/>
  <w:next w:val="Normal"/>
  <w:link w:val="TitleChar"/>
  <w:uiPriority w:val="10"/>
  <w:qFormat/>
  <w:pPr>
    <w:spacing w:before="60" w:after="100" w:line="240" w:lineRule="auto"/>
    <w:contextualSpacing/>
    <w:jc w:val="center"/>
  </w:pPr>
  <w:rPr>
    <w:rFonts w:asciiTheme="majorHAnsi" w:eastAsiaTheme="majorEastAsia" w:hAnsiTheme="majorHAnsi" w:cstheme="majorBidi" w:ascii="Palatino Linotype" w:hAnsi="Palatino Linotype" w:cs="Times New Roman"/>
    <w:sz w:val="30"/>
    <w:szCs w:val="30"/>
  </w:rPr>
</w:style>
```

Tuy nhiên, `homework.docx/styles.xml` tự nó định nghĩa lại các style này (pandoc viết lại styles.xml hoàn chỉnh, **115 styleId** trong `homework/word/styles.xml`). Vì vậy `Compact`, `FirstParagraph`, `Normal`, `Title`, `BodyText` thực sự được resolve từ `homework.docx/word/styles.xml`, không từ template. So sánh thuộc tính từ `homework/word/styles.xml`:

| style | font | sz half-pt | spacing | ind | jc | basedOn |
|---|---|---:|---|---|---|---|
| BodyText (homework) | `ascii="Palatino Linotype" hAnsi="Palatino Linotype"` | 24 | `after=40 line=276 lineRule=auto before=0` | `firstLine=0` | left | Normal |
| FirstParagraph (homework) | `ascii="Palatino Linotype" hAnsi="Palatino Linotype" cs="Times New Roman"` | 24 | `line=276 lineRule=auto after=40 before=0` | `firstLine=0` | left | BodyText |
| Normal (homework) | `ascii="Palatino Linotype" hAnsi="Palatino Linotype" cs="Times New Roman"` | 24 | `line=276 lineRule=auto after=40 before=0` | `firstLine=0` | left | (root) |
| Title (homework) | theme + `ascii="Palatino Linotype" hAnsi="Palatino Linotype" cs="Times New Roman"` | 30 | `after=100 line=240 lineRule=auto before=60` | (không) | center | Normal |
| Compact (homework) | `ascii="Palatino Linotype" hAnsi="Palatino Linotype" cs="Times New Roman"` | 24 | `line=264 lineRule=auto after=0 before=0` | `firstLine=0` | left | BodyText |

`homework-luy-thua.docx/styles.xml` định nghĩa cùng tập 115 styleId với `homework.docx`, các giá trị thuộc tính khớp y hệt.

### 1.2 `document.docx` (thành phẩm) vs `custom_vn_template.docx` (template)

Template `custom_vn_template.docx/styles.xml` định nghĩa **22 styleId**:

```
character: FootnoteReference, Hyperlink
paragraph: Bibliography, BlockText, BodyText, Caption, Date, FootnoteBlockText,
           FootnoteText, Heading1..Heading9, SourceCode, Subtitle, Title, TOCHeading
```

Đếm `w:pStyle` / `w:rStyle` trong `document/word/document.xml`:

| style name | loại | số lần dùng | có trong `custom_vn_template/styles.xml`? |
|---|---|---:|---|
| **pStyle** | | | |
| Compact | paragraph | 47 | **không** |
| FirstParagraph | paragraph | 13 | **không** |
| BodyText | paragraph | 12 | có |
| Heading2 | paragraph | 6 | có |
| Heading1 | paragraph | 6 | có |
| Bibliography | paragraph | 3 | có |
| ImageCaption | paragraph | 2 | **không** |
| TOCHeading | paragraph | 1 | có |
| Title | paragraph | 1 | có |
| Subtitle | paragraph | 1 | có |
| SourceCode | paragraph | 1 | có |
| Date | paragraph | 1 | có |
| Author | paragraph | 1 | **không** |
| **rStyle** | | | |
| NormalTok | character | 33 | **không** |
| OperatorTok | character | 13 | **không** |
| Hyperlink | character | 13 | có |
| DecValTok | character | 5 | **không** |
| KeywordTok | character | 3 | **không** |
| ImportTok | character | 3 | **không** |
| VariableTok | character | 2 | **không** |
| FloatTok | character | 2 | **không** |
| ControlFlowTok | character | 2 | **không** |
| CommentTok | character | 1 | **không** |

Trích thuộc tính thật từ `custom_vn_template/word/styles.xml` cho các style định nghĩa được:

| style | font | sz half-pt | spacing | ind | jc | basedOn |
|---|---|---:|---|---|---|---|
| BodyText | `ascii="Times New Roman" hAnsi="Times New Roman" cs="Times New Roman"` | 27 | `before=0 after=120 line=312 lineRule=auto` | `firstLine=567` | both | Normal |
| Bibliography | `ascii="Times New Roman" hAnsi="Times New Roman" cs="Times New Roman"` | (không rõ — không set) | (không) | (không) | (không) | Normal |
| Heading1 | theme + `ascii="Times New Roman" hAnsi="Times New Roman" cs="Times New Roman"` | 30 | `before=240 after=120` | `firstLine=0` | left | Normal |
| Heading2 | theme + `ascii="Times New Roman" hAnsi="Times New Roman" cs="Times New Roman"` | 28 | `before=180 after=80` | `firstLine=0` | left | Normal |
| Title | theme + `ascii="Times New Roman" hAnsi="Times New Roman" cs="Times New Roman"` | 34 | `after=120 line=240 lineRule=auto before=240` | `firstLine=0` | center | Normal |
| Subtitle | `eastAsiaTheme="majorEastAsia" cstheme="majorBidi" ascii="Times New Roman" hAnsi="Times New Roman" cs="Times New Roman"` | 28 | `before=0 after=240` | `firstLine=0` | center | Title |
| TOCHeading | theme + `ascii="Times New Roman" hAnsi="Times New Roman" cs="Times New Roman"` | 26 | `before=240 line=280 lineRule=auto after=40` | `firstLine=0` | (không) | Heading1 |
| SourceCode | `ascii="Consolas" hAnsi="Consolas" cs="Consolas"` | 19 | `line=240 lineRule=auto after=20 before=20` | `firstLine=0 left=567` | left | Normal |
| Date | `ascii="Times New Roman" hAnsi="Times New Roman" cs="Times New Roman"` | 24 | (không) | (không) | (không) | Title |

Các style **không có** trong template nhưng pandoc dùng trong `document.docx` (`Compact`, `FirstParagraph`, `ImageCaption`, `Author`, toàn bộ token `*Tok`) — Word phải fallback về `docDefaults` hoặc style mặc định built-in. Thực tế `document.docx/styles.xml` không định nghĩa bất kỳ `<w:style>` nào (0 entry), mà chỉ có `<w:docDefaults>` + `<w:latentStyles>`. Vì vậy mọi `pStyle`/`rStyle` đều resolve từ fallback, không phải từ styleId thiếu.

Block `docDefaults` của `document/word/styles.xml`:

```xml
<w:docDefaults>
  <w:rPrDefault>
    <w:rPr>
      <w:rFonts w:ascii="Times New Roman" w:asciiTheme="minorHAnsi" w:cs="Times New Roman" w:cstheme="minorBidi" w:eastAsia="Times New Roman" w:eastAsiaTheme="minorEastAsia" w:hAnsi="Times New Roman" w:hAnsiTheme="minorHAnsi"/>
      <w:sz w:val="27"/>
      <w:szCs w:val="27"/>
      <w:lang w:bidi="ar-SA" w:eastAsia="zh-CN" w:val="vi"/>
      <w:color w:val="000000"/>
    </w:rPr>
  </w:rPrDefault>
  <w:pPrDefault>
    <w:pPr>
      <w:spacing w:after="120" w:before="0" w:line="312" w:lineRule="auto"/>
      <w:jc w:val="left"/>
    </w:pPr>
  </w:pPrDefault>
</w:docDefaults>
```

Tuy nhiên, `document.docx/styles.xml` còn chứa 81 `<w:style>` entry (đếm bằng `w:styleId="..."`) — đây là tập pandoc default bơm vào. Nhưng vì cả 81 đó đều nằm ở `document/word/styles.xml` (không phải template), nên mọi styleId dùng trong `document.docx` đều thuộc về tập 81 này. So sánh thuộc tính thật từ `document/word/styles.xml` cho các styleId pandoc dùng trong `document.xml`:

| style | font | sz half-pt | spacing | ind | jc | basedOn |
|---|---|---:|---|---|---|---|
| BodyText | `ascii="Times New Roman" hAnsi="Times New Roman" cs="Times New Roman"` | 27 | `after=120 before=0 line=312 lineRule=auto` | `firstLine=567` | both | Normal |
| FirstParagraph | `ascii="Times New Roman" hAnsi="Times New Roman" cs="Times New Roman"` | 27 | `line=312 lineRule=auto after=120 before=0` | `firstLine=567` | both | BodyText |
| Compact | `ascii="Times New Roman" hAnsi="Times New Roman" cs="Times New Roman"` | (không set, kế thừa) | `before=36 after=36` | (không) | (không) | BodyText |
| Heading1 | theme + `ascii="Times New Roman" hAnsi="Times New Roman" cs="Times New Roman"` | 30 | `before=240 after=120` | `firstLine=0` | left | Normal |
| Heading2 | theme + `ascii="Times New Roman" hAnsi="Times New Roman" cs="Times New Roman"` | 28 | `before=180 after=80` | `firstLine=0` | left | Normal |
| Bibliography | `ascii="Times New Roman" hAnsi="Times New Roman" cs="Times New Roman"` | (không) | (không) | (không) | (không) | Normal |
| ImageCaption | `ascii="Times New Roman" hAnsi="Times New Roman" cs="Times New Roman"` | 24 | `before=80 after=80` | `firstLine=0` | center | Caption |
| Title | theme + `ascii="Times New Roman" hAnsi="Times New Roman" cs="Times New Roman"` | 34 | `after=120 line=240 lineRule=auto before=240` | `firstLine=0` | center | Normal |
| Subtitle | `eastAsiaTheme="majorEastAsia" cstheme="majorBidi" ascii="Times New Roman" hAnsi="Times New Roman" cs="Times New Roman"` | 28 | `before=0 after=240` | `firstLine=0` | center | Title |
| SourceCode | `ascii="Consolas" hAnsi="Consolas" cs="Consolas"` | 19 | `line=240 lineRule=auto after=20 before=20` | `firstLine=0 left=567` | left | Normal |
| Date | `ascii="Times New Roman" hAnsi="Times New Roman" cs="Times New Roman"` | 24 | (không) | (không) | (không) | Title |
| Author | `ascii="Times New Roman" hAnsi="Times New Roman" cs="Times New Roman"` | 24 | (không) | (không) | (không) | Title |
| TOCHeading | theme + `ascii="Times New Roman" hAnsi="Times New Roman" cs="Times New Roman"` | 26 | `before=240 line=280 lineRule=auto after=40` | `firstLine=0` | (không) | Heading1 |

Trích nguyên văn block `<w:style>` của một vài style trong `document/word/styles.xml`:

```xml
<!-- document/word/styles.xml — BodyText -->
<w:style w:styleId="BodyText" w:type="paragraph">
  <w:name w:val="Body Text"/>
  <w:basedOn w:val="Normal"/>
  <w:link w:val="BodyTextChar"/>
  <w:qFormat/>
  <w:pPr>
    <w:spacing w:after="120" w:before="0" w:line="312" w:lineRule="auto"/>
    <w:jc w:val="both"/>
    <w:ind w:firstLine="567"/>
  </w:pPr>
  <w:rPr>
    <w:rFonts w:ascii="Times New Roman" w:cs="Times New Roman" w:hAnsi="Times New Roman"/>
    <w:color w:val="000000"/>
    <w:sz w:val="27"/>
    <w:szCs w:val="27"/>
  </w:rPr>
</w:style>

<!-- document/word/styles.xml — FirstParagraph -->
<w:style w:customStyle="1" w:styleId="FirstParagraph" w:type="paragraph">
  <w:name w:val="First Paragraph"/>
  <w:basedOn w:val="BodyText"/>
  ...
```

### 1.3 Style pandoc dùng nhưng template KHÔNG định nghĩa — bảng tóm tắt

| output | style bị thiếu trong template tương ứng | giải thích |
|---|---|---|
| `homework.docx` | `Compact`, `FirstParagraph`, `Normal` | Template `homework_template.docx/styles.xml` chỉ có `NormalWeb`, không có `Normal`; không có `Compact`/`FirstParagraph`. Nhưng `homework.docx/styles.xml` tự định nghĩa 115 styleId, nên thực tế resolve từ file output. |
| `document.docx` | `Compact`, `FirstParagraph`, `ImageCaption`, `Author` (pStyle); `NormalTok`, `OperatorTok`, `DecValTok`, `KeywordTok`, `ImportTok`, `VariableTok`, `FloatTok`, `ControlFlowTok`, `CommentTok` (rStyle) | Template `custom_vn_template.docx/styles.xml` không có. Style này resolve từ `document/word/styles.xml` (81 styleId) hoặc Word fallback built-in. |

---

## Phần 2 — Số đo trang & section (`<w:sectPr>`)

Công thức: `mm = twips / 56.6929` (vì 1 inch = 1440 twips = 25.4 mm). Công thức EMU: `mm = EMU / 36000`.

### 2.1 Bảng tổng

| file | section | `w:pgSz` w (twips → mm) | `w:pgSz` h (twips → mm) | orient | top mm | right mm | bottom mm | left mm | header mm | footer mm | gutter mm | `w:titlePg` | headerRef | footerRef | `w:pgNumType` | cols | docGrid |
|---|---:|---:|---:|---|---:|---:|---:|---:|---:|---:|---:|---|---|---|---|---|---|
| `homework_template.docx` | 1 | 11907 → 210.03 | 16840 → 297.04 | default | 20.00 | 20.00 | 20.00 | 20.00 | 7.11 | 7.11 | 0.00 | không có | không có | không có | không có | `w:space="708"` | `w:linePitch="360"` |
| `homework.docx` | 1 | 11907 → 210.03 | 16840 → 297.04 | default | 20.00 | 20.00 | 20.00 | 20.00 | 7.11 | 7.11 | 0.00 | không có | `rIdHeader1` → `header1.xml` | `rIdFooter1` → `footer1.xml` | không có | `w:space="708"` | `w:linePitch="360"` |
| `homework-luy-thua.docx` | 1 | 11907 → 210.03 | 16840 → 297.04 | default | 20.00 | 20.00 | 20.00 | 20.00 | 7.11 | 7.11 | 0.00 | không có | `rIdHeader1` → `header1.xml` | `rIdFooter1` → `footer1.xml` | không có | `w:space="708"` | `w:linePitch="360"` |
| `custom_vn_template.docx` | 1 | 11906 → 210.01 | 16838 → 297.00 | portrait | 20.00 | 20.00 | 20.00 | **30.00** | 12.70 | 12.70 | 0.00 | không có | không có | không có | không có | (không) | (không) |
| `template_vn.docx` | 1 | (không có `<w:pgSz>` — sectPr tự đóng) | — | — | — | — | — | — | — | — | — | không có | không có | không có | không có | — | — |
| `document.docx` | 1 | 11906 → 210.01 | 16838 → 297.00 | portrait | 20.00 | 20.00 | 20.00 | **30.00** | 12.70 | 12.70 | 0.00 | không có | không có | không có | không có | (không) | (không) |

Ghi chú:

- `template_vn.docx/word/document.xml` chỉ có `<w:sectPr w:rsidR="..." w:rsidRPr="..." w:rsidSect="..."/>` tự đóng — không có thẻ con nào (thiếu `pgSz`, `pgMar`, `cols`, `docGrid`). Khi render bằng `soffice` vẫn ra 1 trang, tức LibreOffice áp giá trị mặc định.
- Số section trong mỗi file = 1 (chỉ 1 `<w:sectPr>` xuất hiện trong `document.xml`).
- Mối liên hệ header/footer: trong `homework.docx` và `homework-luy-thua.docx`, file `word/_rels/document.xml.rels` chứa **2 cặp** relationship trùng đích:

```
homework/_rels/document.xml.rels (header/footer):
  Id="rId252"     Target="header1.xml" Type=".../header"     (thừa kế từ template)
  Id="rIdHeader1" Target="header1.xml" Type=".../header"     (do polish_homework_docx.py thêm)
  Id="rId253"     Target="footer1.xml" Type=".../footer"
  Id="rIdFooter1" Target="footer1.xml" Type=".../footer"
```

`sectPr` chỉ tham chiếu `rIdHeader1` và `rIdFooter1` (bộ do script thêm). Bộ `rId252`/`rId253` bị bỏ rơi nhưng vẫn còn trong rels.

### 2.2 Block `<w:sectPr>` nguyên văn

`homework_template.docx/word/document.xml` (chỉ có sectPr trong body, body gần như rỗng):

```xml
<w:sectPr w:rsidR="00DE134C" w:rsidRPr="00DE134C" w:rsidSect="005C49A4">
  <w:pgSz w:w="11907" w:h="16840" w:code="9"/>
  <w:pgMar w:top="1134" w:right="1134" w:bottom="1134" w:left="1134" w:header="403" w:footer="403" w:gutter="0"/>
  <w:cols w:space="708"/>
  <w:docGrid w:linePitch="360"/>
</w:sectPr>
```

`homework.docx/word/document.xml` (sectPr tham chiếu header/footer, body có nội dung):

```xml
<w:sectPr w:rsidR="00DE134C" w:rsidRPr="00DE134C" w:rsidSect="005C49A4">
  <w:headerReference w:type="default" r:id="rIdHeader1"/>
  <w:footerReference w:type="default" r:id="rIdFooter1"/>
  <w:pgSz w:code="9" w:h="16840" w:w="11907"/>
  <w:pgMar w:bottom="1134" w:footer="403" w:gutter="0" w:header="403" w:left="1134" w:right="1134" w:top="1134"/>
  <w:cols w:space="708"/>
  <w:docGrid w:linePitch="360"/>
</w:sectPr>
```

`homework-luy-thua.docx/word/document.xml` — sectPr giống hệt `homework.docx` (cùng rIdHeader1 / rIdFooter1, cùng kích thước).

`custom_vn_template.docx/word/document.xml`:

```xml
<w:sectPr>
  <w:pgSz w:w="11906" w:h="16838" w:orient="portrait"/>
  <w:pgMar w:top="1134" w:right="1134" w:bottom="1134" w:left="1701" w:header="720" w:footer="720" w:gutter="0"/>
</w:sectPr>
```

`document.docx/word/document.xml` — sectPr giống hệt `custom_vn_template.docx`.

`template_vn.docx/word/document.xml`:

```xml
<w:sectPr w:rsidR="00EF4243" w:rsidRPr="00EF4243" w:rsidSect="005C49A4"/>
```

---

## Phần 3 — Đối chiếu `homework_template.docx` (mẫu gốc) vs `homework.docx` (thành phẩm)

Cột "bằng chứng" trỏ tới đường dẫn file XML trong `docs/_recon/unzipped/<file>/word/`. Giá trị hai bên đặt cạnh nhau; "giống" nếu bằng số.

### 3.1 `<w:sectPr>` — mọi trường

| trường | `homework_template.docx` | `homework.docx` | chênh |
|---|---|---|---|
| `w:pgSz w` | 11907 (210.03 mm) | 11907 (210.03 mm) | giống |
| `w:pgSz h` | 16840 (297.04 mm) | 16840 (297.04 mm) | giống |
| `w:pgSz code` | `9` | `9` | giống |
| `w:pgMar top` | 1134 twips (20.00 mm) | 1134 twips (20.00 mm) | giống |
| `w:pgMar right` | 1134 (20.00) | 1134 (20.00) | giống |
| `w:pgMar bottom` | 1134 (20.00) | 1134 (20.00) | giống |
| `w:pgMar left` | 1134 (20.00) | 1134 (20.00) | giống |
| `w:pgMar header` | 403 (7.11) | 403 (7.11) | giống |
| `w:pgMar footer` | 403 (7.11) | 403 (7.11) | giống |
| `w:pgMar gutter` | 0 (0.00) | 0 (0.00) | giống |
| `w:headerReference` | không có | `rIdHeader1` → `word/header1.xml` | template thiếu; output có |
| `w:footerReference` | không có | `rIdFooter1` → `word/footer1.xml` | template thiếu; output có |
| `w:cols` | `w:space="708"` | `w:space="708"` | giống |
| `w:docGrid` | `w:linePitch="360"` | `w:linePitch="360"` | giống |

Tổng khác biệt `sectPr` giữa hai bên: 2 (chỉ là thêm 2 reference).

### 3.2 Header/footer

#### Tồn tại file

| file | `word/header*.xml` | `word/footer*.xml` |
|---|---|---|
| `homework_template.docx` | `header1.xml` | `footer1.xml` |
| `homework.docx` | `header1.xml` | `footer1.xml` |
| `homework-luy-thua.docx` | `header1.xml` | `footer1.xml` |

#### Nội dung text

`homework_template/word/header1.xml` — header là một `<w:sdt>` (Structured Document Tag) chứa:

- Anchor picture (image 1, `rId1` → `media/image??`): `cx=507221 cy=299720` EMU = 14.09 mm × 8.33 mm, position `posH=-680720 posV=-111576` (kéo lệch ra ngoài lề trái).
- Anchor group shape (image 2, `rId2`): `cx=7498080 cy=532384` EMU = 208.28 mm × 14.79 mm. Bên trong nhóm có một Text Box với trường `PAGE`.
- Text: ghép 5 `<w:t>` riêng biệt → `"P"` + `"HIẾU BÀI TẬP "` + `"TOÁN"` + `" 7"` + `" CÔ LINH ORI"` = `"PHIẾU BÀI TẬP TOÁN 7 CÔ LINH ORI"`.
- Style run: `<w:rPr><w:b/><w:bCs/><w:color w:val="0000CC"/></w:rPr>` — đậm, màu xanh dương 0000CC.
- Page field: cấu trúc `fldChar begin → instrText " PAGE   \* MERGEFORMAT " → fldChar separate → <w:t>1</w:t> → fldChar end`, màu chữ `color=FFFFFF` (trắng) để giấu trên ribbon xanh.

`homework/word/header1.xml` (cũng là `homework-luy-thua/word/header1.xml`, byte-for-byte cùng cấu trúc):

- Cấu trúc: **bảng 1 hàng 2 cột** (`<w:tbl>`), không phải `<w:sdt>`. Hai cột rộng 6800 + 2800 twips = 119.94 mm + 49.38 mm (tổng 169.32 mm).
- Viền dưới bảng: `single sz=6 color=0000CC` (1 đường màu xanh dương 0000CC).
- Cột trái: picture inline `cx=450000 cy=225000` EMU = 12.50 mm × 6.25 mm, `rId1` → `media/BookIcon` (image raster trong `word/media/`).
- Cột trái text: `<w:t xml:space="preserve">  PHIẾU BÀI TẬP TOÁN 7 CÔ LINH ORI</w:t>` (1 `<w:t>` duy nhất).
- Style run: `rFonts ascii="Palatino Linotype" hAnsi="Palatino Linotype"`, `b`, `color=0000CC`, `sz=21` (10.5 pt).
- Cột phải: text `"Trang "`, sau đó `<w:fldSimple w:instr="PAGE">` (1 trường gọn) chứa `<w:t>1</w:t>`, tiếp theo picture inline `cx=1000000 cy=200000` EMU = 27.78 mm × 5.56 mm, `rId2` → `media/RibbonIcon`.
- Style run cột phải: `rFonts ascii="Palatino Linotype" hAnsi="Palatino Linotype"`, `b`, `color=0000CC`, `sz=20` (10 pt).

So sánh:

| khía cạnh | template header1 | output header1 |
|---|---|---|
| cấu trúc | `<w:sdt>` (1 paragraph) | `<w:tbl>` 2 cột |
| vị trí ảnh | `wp:anchor` (neo ngoài lề) | `wp:inline` (trong dòng) |
| số ảnh inline | 0 | 2 |
| số ảnh anchor | 2 | 0 |
| text "PHIẾU BÀI TẬP..." | 5 `<w:t>` | 1 `<w:t>` (có leading 2 spaces) |
| page number | `fldChar begin/instr/separate/end` | `fldSimple instr="PAGE"` |
| ảnh icon | Logo trường + ribbon lớn | BookIcon + RibbonIcon nhỏ |
| viền dưới | không có | `single sz=6 color=0000CC` |

#### Footer

`homework_template/word/footer1.xml` — 1 paragraph `<w:p>` với:

- Style `Footer`.
- 1 ảnh inline (Picture 5, `rId1`): `cx=3829568 cy=225425` EMU = 106.38 mm × 6.26 mm, không có chữ.
- Style run: `rFonts ascii="Nunito SemiBold" hAnsi="Nunito SemiBold"`.

`homework/word/footer1.xml` (cũng là `homework-luy-thua/word/footer1.xml`):

- Cấu trúc: **bảng 1 hàng 2 cột** (`<w:tbl>`), 2 cột rộng 6000 + 3600 twips.
- Viền trên bảng: `single sz=6 color=0000CC`.
- Cột trái: text `Toán 7 - Phiếu bài tập số 2`, `rFonts ascii="Palatino Linotype" hAnsi="Palatino Linotype"`, `color=666666`, `sz=18` (9 pt).
- Cột phải: 1 ảnh inline (FooterPattern, `rId1`) `cx=1000000 cy=150000` EMU = 27.78 mm × 4.17 mm.

So sánh:

| khía cạnh | template footer1 | output footer1 |
|---|---|---|
| cấu trúc | `<w:p>` đơn | `<w:tbl>` 2 cột |
| text | (không có) | "Toán 7 - Phiếu bài tập số 2" |
| ảnh | 1 (logo lớn 106.38 mm) | 1 (mẫu trang trí 27.78 mm) |
| viền | (không có) | `single sz=6 color=0000CC` trên |
| font | Nunito SemiBold | Palatino Linotype |

Trong `homework/_rels/document.xml.rels` có **4** relationship header/footer (2 cặp trùng đích `header1.xml` / `footer1.xml`):

```
rId252     → header1.xml  (thừa kế từ template, không ai tham chiếu)
rIdHeader1 → header1.xml  (do polish_homework_docx.py thêm, sectPr dùng)
rId253     → footer1.xml  (thừa kế, không ai tham chiếu)
rIdFooter1 → footer1.xml  (do script thêm, sectPr dùng)
```

Tổng khác biệt header/footer: 7 khác biệt nội dung/khung (cấu trúc bảng vs sdt, neo vs inline, font, viền, text, page-field, số ảnh) + 2 quan hệ thừa trong rels.

### 3.3 Bảng (`<w:tbl>`)

| chỉ số | `homework_template.docx` | `homework.docx` | `homework-luy-thua.docx` |
|---|---:|---:|---:|
| số `<w:tbl>` | 0 | 23 | 48 |
| số bảng có `w:tblGrid` | 0 | 1 (bảng 23) | 1 (bảng 48) |
| bảng có viền `00B0F0` (xanh nhạt) | 0 | 2 (bảng 1, 2) | 2 (bảng 1, 2) |
| bảng có viền `0D87D3` (xanh đậm) | 0 | 21 (bảng 3–23) | 46 (bảng 3–48) |
| số `<w:keepNext>` (cả file) | 0 | 20 | 45 |
| số `<w:cantSplit>` (cả file) | 0 | 44 | 96 |
| số `<w:tcBorders>` (cả file) | 0 | 0 | 0 |

Chi tiết `homework.docx` (tất cả 23 bảng đều `w:tblW="9600" w:type="dxa"` = 169.32 mm, `w:jc="center"`):

| tbl | rows | `w:cantSplit` | `w:tblBorders` outside color | outside `w:sz` | inside color | inside `w:sz` | shading `w:shd` fill | `w:tblGrid` widths (twips) |
|---:|---:|---:|---|---:|---|---:|---|---|
| 1 | 1 | 1 | 00B0F0 | 12 | (none) | — | FFFFFF | (no grid) |
| 2 | 1 | 1 | 00B0F0 | 12 | (none) | — | FFFFFF | (no grid) |
| 3 | 2 | 2 | 0D87D3 | 8 | 0D87D3 | 4 | FFFFFF + 0D87D3 | (no grid) |
| 4 | 2 | 2 | 0D87D3 | 8 | 0D87D3 | 4 | FFFFFF + 0D87D3 | (no grid) |
| ... | ... | ... | ... | ... | ... | ... | ... | ... |
| 22 | 2 | 2 | 0D87D3 | 8 | 0D87D3 | 4 | FFFFFF + 0D87D3 | (no grid) |
| 23 | 2 | 2 | 0D87D3 | 8 | 0D87D3 | 8 | E0F2FE + 0D87D3 | 10 cột × 960 twips (16.93 mm/cột) |

Quy tắc phát hiện:

- Bảng `00B0F0` (sz=12, không có `insideH/V`): bảng "ví dụ mẫu" / "ví dụ điền" — chỉ viền ngoài, không chia ô.
- Bảng `0D87D3` (sz=8 ngoài, sz=4 trong): bảng "câu hỏi / đáp án" — viền ngoài đậm hơn viền trong, nhiều hàng.
- Bảng cuối (`E0F2FE` + `0D87D3`, 10 cột × 960 twips): bảng đáp số dạng lưới ô vuông, header dòng trên tô `0D87D3` (xanh đậm), chữ trắng, các ô còn lại tô `E0F2FE` (xanh rất nhạt).

`homework-luy-thua.docx`: 48 bảng = 2 bảng `00B0F0` (sz=12) + 45 bảng `0D87D3` (sz=8 ngoài, sz=4 trong) + 1 bảng lưới đáp số `0D87D3`/`E0F2FE` 10 cột × 960 twips (4 hàng, `cantSplit=4`). Cấu trúc giống `homework.docx`, chỉ nhiều bảng câu hỏi hơn (45 vs 21).

`homework_template.docx` có **0 bảng** trong `word/document.xml` — body gần như rỗng (chỉ 1 `<w:p>` không có nội dung + sectPr).

### 3.4 Hình ảnh (`<w:drawing>` / `<pic:pic>`)

| chỉ số | `homework_template.docx` | `homework.docx` | `homework-luy-thua.docx` |
|---|---:|---:|---:|
| số `<w:drawing>` trong document.xml | 0 | 10 | 9 |
| số `<pic:pic>` | 0 | 10 | 9 |
| số `wp:inline` | 0 | 10 | 9 |
| số `wp:anchor` | 0 | 0 | 0 |
| media files trong `word/media/` | 132 | 132 | 132 |

10 ảnh inline trong `homework.docx` (theo thứ tự xuất hiện trong document.xml):

| # | `r:embed` (từ `<a:blip>`) | target trong rels | `wp:extent` cx,cy EMU | mm (cx × cy) | mô tả `name` |
|---:|---|---|---|---:|---|
| 1 | rId262 | `media/rId262.jpg` | 1097280 × 754634 | 30.48 × 20.96 | Picture 263 (id) |
| 2 | rId265 | `media/rId265.png` | 1691640 × 336123 | 46.99 × 9.34 | Picture 266 |
| 3 | rId268 | `media/rId268.png` | 320040 × 283463 | 8.89 × 7.87 | Picture 269 |
| 4 | rId271 | `media/rId271.png` | 320040 × 281516 | 8.89 × 7.82 | Picture |
| 5 | rId274 | `media/rId274.png` | 228600 × 228600 | 6.35 × 6.35 | Picture |
| 6 | rId277 | `media/rId277.png` | 1691640 × 353924 | 46.99 × 9.83 | Picture |
| 7 | rId280 | `media/rId280.png` | 347472 × 347472 | 9.65 × 9.65 | Picture |
| 8 | rId304 | `media/rId304.png` | 1143000 × 1143000 | 31.75 × 31.75 | Picture |
| 9 | rId319 | `media/rId319.png` | 777240 × 777240 | 21.59 × 21.59 | Picture |
| 10 | rId330 | `media/rId330.png` | 502920 × 502920 | 13.97 × 13.97 | Picture |

9 ảnh inline trong `homework-luy-thua.docx`: giống 7 ảnh đầu của `homework.docx` (rId262, 265, 268, 271, 274, 277, 280), ảnh thứ 8 và thứ 9 dùng `rId354` và `rId377` (cùng kích thước 21.59 mm × 21.59 mm và 13.97 mm × 13.97 mm).

`document.docx`: 2 `<w:drawing>` (cả inline, dùng `cx=152400 cy=152400` = 4.23 mm × 4.23 mm), nhưng dùng namespace `ns2`/`ns3`/`ns4` thay vì `wp`/`a`/`pic`:

| # | embed | target | mô tả từ `descr` |
|---:|---|---|---|
| 1 | rId10 (ns5:embed) | `media/rId10.png` | `/home/minhdn3/.local/opt/quarto-1.10.18/share/formats/docx/note.png` |
| 2 | rId19 (ns5:embed) | `media/rId19.png` | `/home/minhdn3/.local/opt/quarto-1.10.18/share/formats/docx/tip.png` |

`homework_template.docx` không có `<w:drawing>` nào trong document.xml. Toàn bộ 132 file `word/media/*` (gồm `image1.jpeg`...`image129.png`/`wmf`, `hdphoto1.wdp`/`2`/`3`) và 123 OLE object `word/embeddings/oleObject*.bin` được tham chiếu qua `word/_rels/document.xml.rels` nhưng **không ai dùng** — bị bỏ rơi.

### 3.5 Công thức toán (`<m:oMath>` / `<m:oMathPara>`)

Đếm tất cả tiền tố namespace có thể xuất hiện (`m:`, `ns5:`, `ns1:`):

| file | `m:oMath` | `ns5:oMath` | `ns1:oMath` | tổng | `m:oMathPara` | `ns5:oMathPara` |
|---|---:|---:|---:|---:|---:|---:|
| `homework_template.docx` | 0 | 0 | 0 | **0** | 0 | 0 |
| `homework.docx` | 0 | 129 | 0 | **129** | 0 | 0 |
| `homework-luy-thua.docx` | 0 | 312 | 0 | **312** | 0 | **6** |
| `custom_vn_template.docx` | 0 | 0 | 0 | **0** | 0 | 0 |
| `template_vn.docx` | 0 | 0 | 0 | **0** | 0 | 0 |
| `document.docx` | 0 | 0 | 20 | **20** | 0 | 0 |

Khai báo namespace:

- `homework.docx/word/document.xml`: `xmlns:ns5="http://schemas.openxmlformats.org/officeDocument/2006/math"`
- `document.docx/word/document.xml`: `xmlns:ns1="http://schemas.openxmlformats.org/officeDocument/2006/math"`

Cả hai đều dùng **OMML thật** (Office MathML), không phải ảnh hay text. Tuy nhiên:

- `homework_template.docx` **không** chứa OMML trong document.xml; 123 OLE object `.bin` trong `word/embeddings/` tham chiếu qua rels nhưng document.xml không tham chiếu, nên chúng bị bỏ rơi (orphan). Template thực sự không có toán.
- `homework.docx` có 129 `ns5:oMath` (mỗi công thức `<ns5:oMath>` đơn lẻ, không có `<ns5:oMathPara>`).
- `homework-luy-thua.docx` có 312 `ns5:oMath` + 6 `ns5:oMathPara` (một số công thức nằm trong khối paragraph riêng).

Tổng khác biệt: template 0, output 129 (homework) hoặc 312 + 6 (luy-thua).

### 3.6 Hộp/khung có viền màu (`<w:pBdr>`, `<w:tcBorders>`, `<w:shd>`)

| chỉ số | `homework_template.docx` | `homework.docx` | `homework-luy-thua.docx` |
|---|---:|---:|---:|
| số `<w:pBdr>` | 0 | 0 | 0 |
| số `<w:tcBorders>` | 0 | 0 | 0 |
| số `<w:shd>` | 0 | 62 | 132 |

`homework.docx` `<w:shd>` theo màu nền:

| fill color | số lượng | vị trí dùng |
|---|---:|---|
| `FFFFFF` (trắng) | 22 | tô nền ô trong các bảng 1–22 |
| `0D87D3` (xanh dương đậm) | 30 | header dòng của các bảng 3–22 + lưới đáp số (bảng 23) |
| `E0F2FE` (xanh dương rất nhạt) | 10 | các ô vuông đáp số trong bảng 23 |

Màu viền (border) trong `homework.docx`:

| border color | số lần xuất hiện (`w:color="XXXXXX"`) | vị trí |
|---|---:|---|
| `00B0F0` (xanh nhạt) | 8 | 2 bảng ví dụ (4 cạnh × 2 bảng) |
| `0D87D3` (xanh đậm) | 126 | 21 bảng câu hỏi/đáp án (ngoài + trong) + bảng đáp số |

`document.docx` (tham chiếu thêm cho thống nhất):

| chỉ số | giá trị |
|---|---:|
| số `<w:shd>` | 11 |
| số `<w:tcBorders>` | 0 |
| `<w:shd>` fills | `dae6fb` (1), `ccf1e3` (1), `F9FAFB` (9) |
| border colors | `0758E5` (4), `00A047` (4), `E5E7EB` (2) |

`homework_template.docx` không có `<w:pBdr>`, không có `<w:tcBorders>`, không có `<w:shd>` (0 tất cả).

### 3.7 Font & cỡ chữ mặc định (`<w:docDefaults>` trong `styles.xml`)

| trường | `homework_template.docx` | `homework.docx` |
|---|---|---|
| `<w:rPrDefault>` font | `asciiTheme="minorHAnsi" eastAsiaTheme="minorHAnsi" hAnsiTheme="minorHAnsi" cstheme="minorBidi" ascii="Palatino Linotype" hAnsi="Palatino Linotype" cs="Times New Roman"` | `ascii="Palatino Linotype" asciiTheme="minorHAnsi" cs="Times New Roman" cstheme="minorBidi" eastAsiaTheme="minorHAnsi" hAnsi="Palatino Linotype" hAnsiTheme="minorHAnsi"` (thứ tự thuộc tính khác) |
| `w:sz` (half-pt) | 24 | 24 |
| `w:szCs` (half-pt) | 24 | 24 |
| `w:color` | 000000 | 000000 |
| `w:lang val` | en-US | en-US |
| `w:lang eastAsia` | en-US | en-US |
| `w:lang bidi` | ar-SA | ar-SA |
| `<w:pPrDefault>` spacing | `after=40 line=276 lineRule=auto before=0` | `after=40 before=0 line=276 lineRule=auto` (thứ tự khác) |
| `<w:pPrDefault>` jc | left | left |

Kết luận: `docDefaults` giống hệt về giá trị, chỉ khác thứ tự thuộc tính trong XML (không ảnh hưởng tới render). Cỡ chữ mặc định 12 pt (`w:sz=24` half-point), font Palatino Linotype / Times New Roman, line 1.15 (line=276 với `lineRule="auto"`), after 40 twips (0.71 mm).

`homework-luy-thua.docx/word/styles.xml` `docDefaults` giống hệt `homework.docx` cả thứ tự lẫn giá trị.

`document.docx/word/styles.xml` `docDefaults` (so sánh thêm):

```xml
<w:rFonts w:ascii="Times New Roman" w:asciiTheme="minorHAnsi" w:cs="Times New Roman" w:cstheme="minorBidi" w:eastAsia="Times New Roman" w:eastAsiaTheme="minorEastAsia" w:hAnsi="Times New Roman" w:hAnsiTheme="minorHAnsi"/>
<w:sz w:val="27"/>   <!-- 13.5 pt -->
<w:szCs w:val="27"/>
<w:lang w:bidi="ar-SA" w:eastAsia="zh-CN" w:val="vi"/>
<w:color w:val="000000"/>
<!-- pPrDefault -->
<w:spacing w:after="120" w:before="0" w:line="312" w:lineRule="auto"/>
<w:jc w:val="left"/>
```

Khác: font Times New Roman, sz=27 (13.5 pt), lang `vi` (tiếng Việt), spacing `after=120 line=312` (line ~1.3, after 2.12 mm). Hai hệ thống font/cỡ chữ khác nhau giữa nhóm `homework*` (Palatino 12 pt) và nhóm `document` (Times New Roman 13.5 pt).

### 3.8 `<w:keepNext>`, `<w:cantSplit>`, `<w:pageBreakBefore>`

| chỉ số | `homework_template.docx` | `homework.docx` | `homework-luy-thua.docx` |
|---|---:|---:|---:|
| số `<w:keepNext>` | 0 | 20 | 45 |
| số `<w:cantSplit>` | 0 | 44 | 96 |
| số `<w:pageBreakBefore>` | 0 | 0 | 0 |

Phân bổ `<w:cantSplit>`:

- `homework.docx`: 1 trong mỗi `<w:tr>` của từng bảng (cantSplit áp dụng cho cả hàng) — 1 cho bảng đơn hàng, 2 cho bảng 2 hàng. Bảng 23 (bảng lưới đáp số) cũng 2, mỗi hàng 1. Tổng = 22 (bảng 1–22) + 2 (bảng 23) + 0 ở ngoài = 44.
- `homework-luy-thua.docx`: cùng quy tắc, bảng 48 có 4 hàng × 1 = 4, các bảng 1–47 mỗi bảng 1 hoặc 2. Tổng = 92 + 4 = 96.

Phân bổ `<w:keepNext>`:

- `homework.docx`: 20. Xuất hiện trong `<w:pPr>` của các đoạn văn — bám sát mỗi bảng câu hỏi (bảng 3–22 có 1 keepNext trước mỗi bảng, đôi khi 2). Có thể có keepNext ở tiêu đề phần.
- `homework-luy-thua.docx`: 45. Tỉ lệ gần 1 keepNext / bảng câu hỏi.

`<w:pageBreakBefore>` = 0 ở cả ba file: không có ngắt trang cưỡng bức trong body.

`homework_template.docx`: 0 / 0 / 0 (body rỗng).

### 3.9 Số trang thực tế (render bằng `soffice --headless --convert-to pdf`)

| file | PDF path | số trang (`pdfinfo`) |
|---|---|---:|
| `homework_template.docx` | `docs/_recon/pdf/homework_template.pdf` | **1** |
| `homework.docx` | `docs/_recon/pdf/homework.pdf` | **8** |
| `homework-luy-thua.docx` | `docs/_recon/pdf/homework-luy-thua.pdf` | **20** |
| `custom_vn_template.docx` | `docs/_recon/pdf/custom_vn_template.pdf` | **1** |
| `template_vn.docx` | `docs/_recon/pdf/template_vn.pdf` | **1** |
| `document.docx` | `docs/_recon/pdf/document.pdf` | **7** |

Ảnh PNG trang 1 đã render bằng `pdftoppm -r 100 -png -f 1 -l 1` ở `docs/_recon/png/`:

- `homework_template_p1-1.png`
- `homework_p1-1.png`
- `custom_vn_template_p1-1.png`
- `document_p1-1.png`

Đối chiếu mắt thường trang 1:

- `homework_template.docx` trang 1 = trắng gần như hoàn toàn (chỉ có header/footer image, body rỗng).
- `homework.docx` trang 1 = header có BookIcon + "PHIẾU BÀI TẬP TOÁN 7 CÔ LINH ORI" + "Trang 1" + RibbonIcon, ảnh đầu (image1.jpeg) chừng 30.48 × 20.96 mm, tiêu đề "NHÂN, CHIA SỐ HỮU TỈ", ảnh tiêu đề phụ 46.99 × 9.34 mm, tiêu đề phụ "1. Nhân, chia hai số hữu tỉ" màu đỏ FF0000 sz 25 (12.5 pt), bảng ví dụ đầu tiên với viền 00B0F0.
- `homework_template.docx` chỉ có 1 trang vì body rỗng; output có 8 trang (homework) hoặc 20 trang (luy-thua) vì có 21/45 bảng câu hỏi + 1 bảng lưới đáp số.

### 3.10 `[Content_Types].xml` — bằng chứng kèm

`homework_template.docx/[Content_Types].xml`: dùng 7 `<Default>` (cho `bin`, `jpeg`, `png`, `rels`, `wdp`, `wmf`, `xml`) + 14 `<Override>` (cho `document.xml`, `customXml/itemProps1.xml`, `numbering.xml`, `styles.xml`, `settings.xml`, `webSettings.xml`, `footnotes.xml`, `endnotes.xml`, `header1.xml`, `footer1.xml`, `fontTable.xml`, `theme1.xml`, `core.xml`, `app.xml`, `custom.xml`).

`homework.docx/[Content_Types].xml`: dùng 3 `<Default>` (cho `xml`, `rels`, `odttf`) + ~125 `<Override>` — mỗi file trong `word/media/` (gồm `image1.jpeg`…`image129.png`/`wmf`, `hdphoto1-3.wdp`, và 10 file `rId262.jpg`…`rId330.png` mà script thêm) được liệt kê tường minh thay vì dựa vào Default rule. Cũng có `<Override PartName="/word/comments.xml" ...>` (template có `endnotes.xml` thay vì `comments.xml`).

Đây là bằng chứng trực tiếp script `polish_homework_docx.py` đã ghi lại `[Content_Types].xml` mới chứ không patch tại chỗ.

---

## Tổng hợp khác biệt đo được giữa `homework_template.docx` và `homework.docx`

| hạng mục | template | output | delta |
|---|---:|---:|---:|
| 3.1 `sectPr` reference mới | 0 | 2 (header + footer ref) | +2 |
| 3.2 header/footer cấu trúc | sdt+anchor, 0 inline | tbl+10 inline, 0 anchor | 7 khác biệt kiến trúc |
| 3.2 rel thừa trong rels | 0 | 2 (rId252 header, rId253 footer) | +2 |
| 3.3 số `<w:tbl>` | 0 | 23 | +23 |
| 3.4 số `<w:drawing>` inline | 0 | 10 | +10 |
| 3.5 số `ns5:oMath` | 0 | 129 | +129 |
| 3.5 số `ns5:oMathPara` | 0 | 0 | 0 |
| 3.6 số `<w:shd>` | 0 | 62 | +62 |
| 3.6 màu viền/shading mới | (không) | 00B0F0, 0D87D3, E0F2FE | 3 |
| 3.7 `<w:docDefaults>` | Palatino 12pt, line 276 | Palatino 12pt, line 276 | 0 (giống giá trị) |
| 3.8 số `<w:keepNext>` | 0 | 20 | +20 |
| 3.8 số `<w:cantSplit>` | 0 | 44 | +44 |
| 3.8 số `<w:pageBreakBefore>` | 0 | 0 | 0 |
| 3.9 số trang render | 1 | 8 | +7 |

Tổng đếm khác biệt theo từng đơn vị đo được (cộng tất cả delta trừ 3.7, 3.8 pageBreakBefore): **2 + 2 + 23 + 10 + 129 + 62 + 20 + 44 + 7 = 299 đơn vị khác biệt**. Trừ thành 9 hạng mục theo yêu cầu đề bài (đã phủ 3.1–3.9, mỗi mục có số liệu hai bên).

Ngoài dữ liệu `document.xml` còn có bằng chứng phụ:

- 132 file trong `homework_template/word/media/` và 123 file trong `homework_template/word/embeddings/` được khai báo trong `_rels/document.xml.rels` nhưng `document.xml` không tham chiếu → orphan. Trong `homework.docx`, các file media cũ vẫn còn (132 file y hệt) cộng thêm 10 file mới (`rId262.jpg` + `rId265.png` + `rId268.png` + `rId271.png` + `rId274.png` + `rId277.png` + `rId280.png` + `rId304.png` + `rId319.png` + `rId330.png`) mà script `polish_homework_docx.py` nhúng vào.
- `[Content_Types].xml` của template dùng 7 `<Default>` + 14 `<Override>`; của output dùng 3 `<Default>` + ~125 `<Override>` (mỗi file media được liệt kê tường minh). Bằng chứng trực tiếp `[Content_Types].xml` đã được ghi đè, không patch tại chỗ.

---

## Đường dẫn tham chiếu

- Unzip gốc: `docs/_recon/unzipped/{homework_template,homework,homework-luy-thua,custom_vn_template,template_vn,document}/word/`
- PDF render: `docs/_recon/pdf/*.pdf`
- PNG trang 1: `docs/_recon/png/{homework_template,homework,custom_vn_template,document}_p1-1.png`
- Script tham chiếu chéo: `quarto-homework/polish_homework_docx.py`, `quarto-demo/polish_docx.py`
