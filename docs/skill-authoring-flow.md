# Quy Trình Sáng Tác Skill & Chuẩn Hóa Flow Tài Liệu (Skill Authoring Flow)

Tài liệu định hướng kiến trúc, phân loại văn bản thực tế, cây quyết định lựa chọn công cụ và quy chuẩn sáng tác - review skill cho nền tảng chuyển đổi Quarto sang Word (`quarto-2-word`).

---

## 1. Bản Đồ Bộ Skill Pack & Kiến Trúc Dự Án

Hệ thống `quarto-2-word` vận hành dựa trên sự phối hợp giữa 2 skill thực thi, 1 registry mẫu vàng, 1 kho công thức OpenXML và bộ công cụ đo lường thị giác:

```text
                                [ Yêu cầu văn bản mới ]
                                           │
                        ┌──────────────────┴──────────────────┐
                        ▼                                     ▼
             [ Đã có trong Registry ]              [ Chưa có trong Registry ]
                        │                                     │
                        ▼                                     ▼
               Skill: qmd-from-golden               Skill: docx-template-to-qmd
            (Nhân bản & Viết nội dung)            (Giải phẫu, Dựng mẫu, Visual Diff)
                        │                                     │
                        │                                     ▼
                        │                         Đạt SSIM ≥ 98% & Tái sử dụng cao?
                        │                                     │
                        │                           [ CÓ ] ───┴───► [ KHÔNG ]
                        │                             │                 │
                        │                             ▼                 ▼
                        │                     Đăng ký Mẫu Vàng    Dùng One-off
                        │                    (goldens/registry.md) (Lưu trữ cục bộ)
                        │                             ▲
                        └─────────────────────────────┘
```

### 1.1 Vai Trò Của Từng Thành Phần

- **Skill `qmd-from-golden`** (`.agents/skills/qmd-from-golden/`): Dành cho tài liệu có kiểu dáng đã được chuẩn hóa trong registry. Thực hiện nhân bản bộ khung, áp dụng Hợp đồng Cấu trúc (Structural Contract) và kiểm chứng nhẹ (smoke test).
- **Skill `docx-template-to-qmd`** (`.agents/skills/docx-template-to-qmd/`): Dành cho tài liệu mới có file `.docx` mẫu. Thực hiện quy trình 7 bước (giải phẫu OpenXML, chụp ảnh chuẩn 150 DPI, dựng reference-doc, lặp visual diff qua 4 tầng công cụ).
- **Kho tri thức OpenXML** (`docs/openxml-cookbook.md`): Single Source of Truth về 25 recipe can thiệp OpenXML, ranh giới 4 tầng công cụ, cạm bẫy schema XML và hằng số quy đổi đơn vị đo.
- **Registry Mẫu Vàng** (`goldens/registry.md`): Danh mục các bộ khung chuẩn (`homework-math7`, `academic-report-vn`) kèm Hợp đồng Cấu trúc Markdown/YAML tương ứng.
- **Bộ công cụ so sánh thị giác** (`tools/`): `docx2png.py` (chuyển docx sang png 150 DPI), `compare_pages.py` (tính SSIM, pixel diff, vẽ bounding box lệch), `render_and_compare.sh` (pipeline one-shot).

### 1.2 Cây Thư Mục Dự Án Chuẩn Hóa

```text
/home/minhdn3/Documents/quarto-2-word/
├── docs/
│   ├── openxml-cookbook.md       # Catalog 25 recipes OpenXML & ranh giới kỹ thuật
│   └── skill-authoring-flow.md   # Tài liệu này (Taxonomy, Flow chuẩn, Quy chuẩn Skill)
├── goldens/
│   └── registry.md               # Registry đăng ký các mẫu vàng (Golden Templates)
├── tools/
│   ├── docx2png.py               # Chuyển đổi docx -> pdf -> png 150 DPI
│   ├── compare_pages.py          # Đo lường SSIM, diff mask, khoanh vùng sai lệch
│   ├── render_and_compare.sh     # Script chạy tự động render và đối chiếu thị giác
│   └── requirements.txt          # Ràng buộc môi trường (chỉ dùng Pillow)
├── quarto-homework/              # Bộ khung mẫu vàng: homework-math7
│   ├── homework.qmd              # Quarto markdown mẫu
│   ├── homework_template.docx    # Reference doc (styles sạch)
│   ├── polish_homework_docx.py   # Script hậu xử lý OpenXML
│   └── media/                    # Ảnh, icon, họa tiết header/footer
├── quarto-demo/                  # Bộ khung mẫu vàng: academic-report-vn
│   ├── document.qmd              # Quarto markdown mẫu
│   ├── custom_vn_template.docx   # Reference doc chuẩn Booktabs
│   ├── polish_docx.py            # Script hậu xử lý Booktabs OpenXML
│   └── references.bib            # Trích dẫn BibTeX
└── .agents/skills/
    ├── docx-template-to-qmd/     # Skill tái tạo từ file mẫu Word
    └── qmd-from-golden/          # Skill sinh tài liệu từ mẫu vàng
```

---

## 2. Taxonomy Loại Văn Bản Thực Tế

Bảng phân loại các kiểu văn bản phổ biến trong thực tế, đối chiếu trực tiếp với bằng chứng năng lực kỹ thuật và recipe tương ứng trong `docs/openxml-cookbook.md`:

| # | Loại văn bản | Đặc trưng định dạng khó nhất | Đường đi khuyến nghị (4 Tầng) | Mức độ khả thi & Bằng chứng thực tế |
|---|---|---|---|---|
| 1 | **Phiếu bài tập / Đề thi sư phạm** (Toán, Khoa học K-12) | - Header 2 cột kèm icon inline + số trang động `PAGE`.<br>- Khung lý thuyết viền Cyan (`#00B0F0`), Card câu hỏi có thanh tiêu đề nền xanh chữ vàng (`#0D87D3`/`#FFFF00`).<br>- Lưới đáp án trắc nghiệm 10 cột đều nhau.<br>- Hàng trăm công thức toán LaTeX phức tạp. | **Tầng 1** (LaTeX Math `$x$`, Callout)<br>+ **Tầng 2** (styles.xml: Palatino Linotype 12pt)<br>+ **Tầng 4 Bắt buộc** (`polish_homework_docx.py` xử lý Header/Footer, viền màu, `cantSplit`, chia cột đáp án) | **Rất cao (≥ 98% SSIM)**<br>*Bằng chứng:* Đã kiểm chứng 100% qua `quarto-homework/homework.docx` đối chiếu với `aaa.docx` (`openxml-cookbook.md: Recipe 1-15`). |
| 2 | **Báo cáo Khoa học / Luận văn / Khóa luận** | - Bảng dữ liệu chuẩn xuất bản Booktabs (viền ngang 1.5pt/0.5pt, không viền dọc).<br>- Hàng tiêu đề bảng có nền xám, lặp lại khi qua trang (`tblHeader`) và chống gãy dòng (`cantSplit`).<br>- Mục lục TOC 3 cấp, trích dẫn BibTeX, liên kết chéo `@sec-*`, `@tbl-*`, `@eq-*`. | **Tầng 1** (YAML `toc`, `bibliography`, Cross-ref)<br>+ **Tầng 2** (Reference-doc: Times New Roman / Palatino)<br>+ **Tầng 4** (Polish OpenXML ép viền Booktabs, đệm ô `tblCellMar`, căn lề dữ liệu `jc`) | **Rất cao (≥ 99% Layout)**<br>*Bằng chứng:* Đã kiểm chứng qua `quarto-demo/document.docx` (`openxml-cookbook.md: Recipe 16-24`). |
| 3 | **Văn bản Hành chính nhà nước** (Chuẩn Nghị định 30/2020/NĐ-CP) | - Tiêu ngữ & Quốc hiệu căn giữa, có đường kẻ phụ bên dưới.<br>- Bảng 2 cột đầu trang (Cơ quan ban hành / Số ký hiệu - Địa danh ngày tháng).<br>- Khung ký tên & đóng dấu 2 cột cuối văn bản (Nơi nhận bên trái, Thẩm quyền ký bên phải).<br>- Thụt đầu dòng đoạn văn bắt buộc 1.0 – 1.27 cm, lề trái 30–35 mm. | **Tầng 1** (Markdown table không viền cho Header/Footer khối)<br>+ **Tầng 2** (Reference-doc: font Times New Roman 13-14pt, lề chuẩn NĐ30)<br>+ **Tầng 4** (Chèn đường kẻ phụ Quốc hiệu, ép độ rộng cột chữ ký, chèn `cantSplit` chống tách chữ ký sang trang riêng) | **Cao (95% - 98%)**<br>*Bằng chứng:* Cấu trúc table không viền và căn lề `jc` kế thừa từ `openxml-cookbook.md: Recipe 11, 23`. |
| 4 | **Giáo án / Kế hoạch bài dạy** (Chuẩn Công văn 5512/BGDĐT) | - Tiến trình dạy học dạng ma trận bảng nhiều cột (Hoạt động GV / Hoạt động HS / Mục tiêu / Sản phẩm).<br>- Bảng rất dài kéo qua nhiều trang, bắt buộc lặp lại header (`tblHeader`) và chống xé hàng (`cantSplit`).<br>- Phân cấp đề mục I, II, III có màu sắc hoặc in đậm nổi bật. | **Tầng 1** (Markdown tables & Headings)<br>+ **Tầng 2** (Reference-doc: font 12pt, dãn dòng 1.15)<br>+ **Tầng 4** (Quét mọi bảng chèn `tblHeader`, `cantSplit`, phân bổ độ rộng cột theo tỷ lệ nội dung) | **Cao (≥ 95%)**<br>*Bằng chứng:* Đã có công thức xử lý hàng bảng và phân bổ cột tại `openxml-cookbook.md: Recipe 20, 21`. |
| 5 | **Biểu mẫu điền thông tin / Form khảo sát / Phiếu đăng ký** | - Dòng chấm chấm điền khuyết (`........`).<br>- Ô lựa chọn vuông (`☐`, `☑`).<br>- Khung thông tin cá nhân dạng lưới ô viền nét đứt hoặc nét liền mảnh.<br>- Khung ký cam kết chân trang. | **Tầng 1** (Ký tự Unicode `☐`, chuỗi dấu chấm)<br>+ **Tầng 2** (Template cấu hình Tab Stops có leader dot)<br>+ **Tầng 4** (Can thiệp XML điều chỉnh viền ô bảng form, cố định cell margins và line spacing) | **Trung bình - Cao (90% - 95%)**<br>*Bằng chứng:* Xử lý viền ô bảng và đệm ô qua `openxml-cookbook.md: Recipe 18, 19`. Riêng tab leader dot cần kiểm chứng thêm trên template. |
| 6 | **Tài liệu Hướng dẫn sử dụng / Cẩm nang kỹ thuật** (User Manual) | - Khối mã nguồn Code Block có highlight cú pháp.<br>- Quy trình các bước thực hiện có số thứ tự lồng nhau.<br>- Hộp lưu ý/cảnh báo (Note, Tip, Warning) có icon màu.<br>- Ảnh chụp màn hình kèm chú thích và liên kết chéo. | **Tầng 1** (YAML `highlight-style`, Callout blocks, Cross-ref `@fig-*`)<br>+ **Tầng 2** (Template định nghĩa font monospace Consolas/Fira Code)<br>+ **Tầng 4 Nhẹ** (Bo viền khung callout, cố định kích thước ảnh drawing) | **Rất cao (≥ 98%)**<br>*Bằng chứng:* Quarto hỗ trợ native cực tốt Tầng 1, kết hợp công thức drawing `openxml-cookbook.md: Recipe 12`. |
| 7 | **Tài liệu Đa cột / Factsheet / Bản tin tóm tắt** (Newsletter) | - Bố cục văn bản chia 2 hoặc 3 cột trên cùng một trang.<br>- Khung thông tin phụ (Sidebar box) đặt lệch bên cạnh thân bài.<br>- Hình ảnh có chữ chạy bao quanh (Text wrapping). | **Tầng 1** (Quarto column layout)<br>+ **Tầng 3** (Pandoc Lua Filter sinh `<w:cols w:num="2"/>` trong `sectPr`)<br>+ **Tầng 4** (Chèn continuous section break) | **Trung bình (80% - 85%)**<br>*Bằng chứng:* Chữ bọc quanh ảnh `<wp:anchor>` là giới hạn đã xác nhận Pandoc không hỗ trợ (`openxml-cookbook.md: Phần 4, Mục 4.4.2`). Phải dùng bảng ẩn 2 cột thay thế. |

---

## 3. Flow Chuẩn Khi Gặp Một Kiểu Văn Bản Mới

Cây quyết định xử lý mọi yêu cầu tạo tài liệu văn bản trong hệ thống:

```text
GẶP YÊU CẦU TÀI LIỆU MỚI
│
├── IF [ Đã có mẫu vàng phù hợp trong goldens/registry.md ]
│   └── THEN: Chạy skill `qmd-from-golden`
│       ├── Bước 1: Tra cứu mã mẫu vàng (vd: `homework-math7` hoặc `academic-report-vn`).
│       ├── Bước 2: Nhân bản bộ khung scaffold (QMD, template.docx, polish_*.py, media/).
│       ├── Bước 3: Đọc Hợp đồng Cấu trúc (Structural Contract) trong registry.
│       ├── Bước 4: Soạn nội dung mới tuân thủ đúng các khối Markdown/Div/Callout.
│       ├── Bước 5: Render & kiểm chứng nhẹ (smoke test bố cục, header/footer, bảng, công thức toán).
│       └── Bước 6: Đóng gói và bàn giao `README.md`.
│
├── ELSE IF [ Chưa có mẫu vàng, NHƯNG có file .docx mẫu từ người dùng ]
│   └── THEN: Chạy skill `docx-template-to-qmd`
│       ├── Bước 1: Giải phẫu cấu trúc OpenXML của file mẫu (lề, font, styleId, header/footer, media).
│       ├── Bước 2: Chụp ảnh từng trang file mẫu làm Ground Truth (150 DPI).
│       ├── Bước 3: Dựng reference-doc sạch (`<name>_template.docx`).
│       ├── Bước 4: Soạn thảo file `<name>.qmd` khởi tạo.
│       ├── Bước 5: Chạy `./tools/render_and_compare.sh` đo SSIM và phát hiện sai lệch.
│       ├── Bước 6: Vòng lặp sửa đổi 4 tầng (Tầng 1 -> 2 -> 3 -> 4 tra theo `openxml-cookbook.md`).
│       │           Dừng khi SSIM ≥ 98% hoặc chạm giới hạn kỹ thuật không thể khắc phục.
│       ├── Bước 7: Chốt thành phẩm và xuất báo cáo `README.md`.
│       │
│       └── ĐÁNH GIÁ ĐĂNG KÝ MẪU VÀNG:
│           ├── IF [ Tài liệu có tính tái sử dụng định kỳ (nhiều người dùng, cấu trúc chuẩn hóa)
│           │       VÀ đạt SSIM ≥ 98% VÀ script polish không hardcode path ]
│           │   └── THEN: Đăng ký Mẫu Vàng Mới vào `goldens/registry.md`
│           │       1. Chuẩn hóa thư mục bộ khung độc lập (QMD, template, polish, media).
│           │       2. Kiểm tra script polish nhận `sys.argv[1]` và tự tìm template cục bộ.
│           │       3. Trích xuất Hợp đồng Cấu trúc thành các code block Markdown chuẩn.
│           │       4. Thêm mục mới vào bảng mục lục và viết section chi tiết trong `registry.md`.
│           │
│           └── ELSE [ Tài liệu dùng một lần (Ad-hoc / One-off) ]
│               └── THEN: Bàn giao thư mục tài liệu kèm `README.md`, KHÔNG đăng ký registry.
│
└── ELSE [ Chưa có mẫu vàng VÀ KHÔNG có file docx mẫu (Chỉ có yêu cầu mô tả) ]
    └── THEN: Thiết kế từ đầu theo Taxonomy (Mục 2)
        ├── Bước 1: Đối chiếu yêu cầu với Taxonomy để chọn loại văn bản gần nhất.
        ├── Bước 2: Khởi tạo reference-doc chuẩn từ Pandoc (`quarto pandoc -D docx > custom_template.docx`).
        ├── Bước 3: Tinh chỉnh styles trong `word/styles.xml` (Font, size, spacing, margins).
        ├── Bước 4: Viết `.qmd` và xây dựng script polish OpenXML nếu cần can thiệp bảng/header.
        └── Bước 5: Render, nghiệm thu trực quan và cân nhắc đưa vào registry sau khi hoàn thiện.
```

---

## 4. Quy Chuẩn Sáng Tác Skill Trong Workspace

*(Chưng cất từ nguyên lý nền tảng của `writing-great-skills` và `GLOSSARY.md`)*

### 4.1 Invocation: Model-Invoked vs User-Invoked

| Loại Invocation | Cơ chế kỹ thuật | Chi phí (Load) | Khi nào nên dùng? |
|---|---|---|---|
| **Model-Invoked** | Giữ trường `description` trong YAML front-matter, không có cờ disable. | Trả phí **Context Load** vĩnh viễn trên mỗi turn vì description luôn nằm trong context window. | Dùng khi agent cần **tự động kích hoạt** dựa trên ngữ cảnh người dùng, hoặc khi skill khác cần gọi tới. |
| **User-Invoked** | Khai báo `disable-model-invocation: true`, lược bỏ trigger trong description. | Trả phí **Cognitive Load** cho người dùng (người dùng phải nhớ tên lệnh để gõ). Không tốn context load. | Dùng cho các quy trình chỉ chạy khi người dùng **chủ động ra lệnh**, hoặc quy trình nguy hiểm cần con người kiểm soát. |

> **Quy tắc Router Skill**: Khi số lượng skill user-invoked tăng cao, gom chúng lại dưới một skill điều hướng (Router Skill) duy nhất để giảm cognitive load cho người dùng.

### 4.2 Kỹ Thuật Viết Description Chuẩn Xác

Một description cho model-invoked skill có nhiệm vụ kích hoạt chính xác branch:
- **Front-load leading words**: Đặt ngay từ khóa kích hoạt ở đầu câu ("Use when the user provides...", "Use when generating...").
- **Một trigger cho một branch**: Không lặp lại các từ đồng nghĩa ("build using TDD... asks for test-first" $\to$ gộp thành 1 trigger duy nhất).
- **Cắt bỏ hướng dẫn thực thi**: Description chỉ nêu *khi nào dùng*, toàn bộ chi tiết *làm như thế nào* phải nằm trong body của `SKILL.md`.

### 4.3 Information Hierarchy & Kỹ Thuật Đẩy Tài Liệu (Progressive Disclosure)

Cấu trúc nội dung skill tuân theo thang 3 bậc mức độ ưu tiên:

```text
[ Bậc 1: In-skill Steps ]         -> Hành động tuần tự bắt buộc trong SKILL.md
           │
[ Bậc 2: In-skill Reference ]     -> Bảng tra cứu, quy tắc ngắn gọn trong SKILL.md
           │
[ Bậc 3: Disclosed Reference ]    -> Đẩy xuống file .md riêng (docs/, goldens/) qua Context Pointer
```

- **Quy tắc Progressive Disclosure**: Đưa vào `SKILL.md` những gì mọi nhánh thực thi đều cần. Những tài liệu tra cứu dài (catalog recipes, cạm bẫy XML, bảng màu, registry mẫu) bắt buộc đẩy sang file tài liệu riêng và dùng **Context Pointer** (đường dẫn file rõ ràng) để trỏ tới khi cần.
- **Quy tắc Co-location**: Gom toàn bộ định nghĩa, quy tắc và lưu ý của một khái niệm dưới cùng một heading thay vì rải rác khắp nơi.

### 4.4 Tiêu Chí Hoàn Thành (Completion Criterion) Tại Từng Bước

Mỗi bước trong quy trình thực thi bắt buộc phải kết thúc bằng một **Completion Criterion** cụ thể:
- **Tính rõ ràng (Clarity)**: Điều kiện nhị phân có thể kiểm chứng được (Done vs Not-Done), ngăn chặn lỗi kết thúc sớm (*Premature Completion*).
- **Tính đòi hỏi (Demand)**: Buộc agent phải thực hiện đầy đủ công việc đào sâu (*Legwork*).

#### Bảng Đối Chiếu Ví Dụ Tiêu Chí Hoàn Thành:

| Bước thực thi | Ví dụ Xấu (Mơ hồ, rủi ro) | Ví dụ Tốt (Rõ ràng, kiểm chứng được) |
|---|---|---|
| **Giải phẫu file mẫu** | *"Tìm hiểu cấu trúc file mẫu và nắm các thông số cơ bản."* *(Không có sản phẩm, agent sẽ lướt qua)* | *"Bảng thông số kỹ thuật gồm khổ giấy, lề 4 hướng (dxa), font/cỡ chữ Normal, danh sách styleId và thư mục `media/` đã được trích xuất đầy đủ."* |
| **Dựng reference-doc** | *"Tạo file template sạch sẽ cho Quarto."* *(Định tính, không rõ sạch là thế nào)* | *"File `<name>_template.docx` tồn tại, `word/document.xml` chỉ chứa đúng 1 đoạn rỗng `<w:p/>` và `<w:sectPr>`, bảo toàn nguyên vẹn `word/styles.xml`."* |
| **So sánh thị giác** | *"So sánh hai file xem có giống nhau không."* *(Dễ tự nhận vơ là đã giống)* | *"Báo cáo `report.md` và các ảnh `side-*.png` được tạo trong `./comparison_<name>/` với điểm số SSIM trung bình ≥ 98% hoặc báo cáo ghi nhận rõ các điểm chạm giới hạn kỹ thuật."* |
| **Kiểm chứng nhẹ** | *"Chạy thử file và kiểm tra xem có đẹp không."* *(Cảm tính)* | *"Lệnh `quarto render` và `python3 polish_*.py` thoát với mã 0, ảnh render trang 1 xác nhận Header/Footer, khung Callout và công thức toán hiển thị đúng 100%."* |

### 4.5 Các Failure Modes Cần Triệt Tiêu

1. **Premature Completion (Kết thúc vội)**: Nhìn thấy bước sau nên làm ẩu bước trước $\to$ *Khắc phục:* Siết chặt Completion Criterion bằng điều kiện đo lường được.
2. **Duplication (Trùng lặp)**: Một nội dung xuất hiện ở 2 nơi $\to$ *Khắc phục:* Xác lập Single Source of Truth duy nhất.
3. **Sediment (Lớp cặn cũ)**: Tích tụ các đoạn code/hướng dẫn lỗi thời $\to$ *Khắc phục:* Rà soát và xóa dứt khoát những gì không còn liên quan (*Relevance*).
4. **Sprawl (Phình to)**: File `SKILL.md` quá dài làm loãng sự chú ý $\to$ *Khắc phục:* Đẩy tài liệu tra cứu xuống file tham chiếu bên ngoài.
5. **No-Op (Lệnh thừa)**: Viết những câu vô thưởng vô phạt mà model mặc định đã làm $\to$ *Khắc phục:* Xóa bỏ toàn bộ câu không làm thay đổi hành vi mặc định.
6. **Negation (Cấm đoán ngược)**: Dùng câu phủ định "Không được làm X" làm model tập trung vào X $\to$ *Khắc phục:* Diễn đạt khẳng định tích cực "Hãy làm Y".

---

## 5. Checklist Tác Vụ Dạng Tick-Box

### 5.1 Checklist Viết Skill Mới (Authoring Checklist)

Dùng khi bắt đầu soạn thảo một skill mới trong hệ thống:

- [ ] **1. Xác định Invocation**: Đã quyết định rõ ràng skill là Model-Invoked (có description rich-trigger) hay User-Invoked (`disable-model-invocation: true`).
- [ ] **2. Description tinh gọn**: Front-load từ khóa hành động, không chứa từ đồng nghĩa trùng lặp, không nhồi nhét hướng dẫn thực thi vào description.
- [ ] **3. Thông tin phân cấp (Hierarchy)**: `SKILL.md` chỉ giữ các bước hành động cốt lõi; toàn bộ catalog, recipe tra cứu dài đã được đẩy sang `docs/` hoặc `references/`.
- [ ] **4. Context Pointer rõ ràng**: Các liên kết trỏ đến file ngoài sử dụng cú pháp markdown link rõ ràng, nêu đúng thời điểm cần tra cứu.
- [ ] **5. Completion Criterion từng bước**: Mọi bước trong quy trình đều có tiêu chí hoàn thành rõ ràng, kiểm chứng được bằng mắt hoặc lệnh.
- [ ] **6. Diễn đạt khẳng định tích cực**: Không dùng câu lệnh cấm đoán mơ hồ, luôn hướng dẫn hành động cụ thể cần làm thay thế.
- [ ] **7. Co-location chuẩn**: Định nghĩa, quy tắc và cạm bẫy của từng module được gom nhóm chặt chẽ dưới cùng một heading.
- [ ] **8. Triệt tiêu No-Op**: Đã rà soát từng câu trong skill; không có câu nào mang tính khẩu hiệu hoặc mô tả hành vi mặc định của model.
- [ ] **9. Sơ đồ trực quan**: Có sơ đồ Mermaid tóm tắt luồng thực thi tổng quan của skill.

### 5.2 Checklist Review & Nghiệm Thu Skill (Review Checklist)

Dùng để đánh giá và phê duyệt một skill trước khi đưa vào vận hành chính thức:

- [ ] **1. Kiểm tra cấu trúc thư mục**: Skill nằm đúng vị trí (`.agents/skills/<ten-skill>/SKILL.md`), có đầy đủ các file phụ trợ nếu có.
- [ ] **2. Kiểm tra tính độc lập**: Skill không phụ thuộc vào đường dẫn tuyệt đối cục bộ của tác giả; tham số hóa được đường dẫn file.
- [ ] **3. Kiểm tra tính thực thi**: Mọi câu lệnh mẫu (bash command) trong skill đều có thể copy-paste và chạy thành công trên môi trường thực tế.
- [ ] **4. Kiểm tra ranh giới kỹ thuật**: Các khẳng định về năng lực định dạng đều truy nguyên được từ `docs/openxml-cookbook.md` hoặc code thực tế.
- [ ] **5. Kiểm tra tính chống nhảy bước**: Tiêu chí hoàn thành của các bước đầu đủ chặt để agent không thể kết thúc sớm khi chưa có artifacts thực tế.
- [ ] **6. Kiểm tra xử lý lỗi & cạm bẫy**: Có bảng tra cứu lỗi nhanh (triệu chứng sai lệch $\to$ tầng can thiệp $\to$ recipe khắc phục).
- [ ] **7. Kiểm tra điều kiện dừng**: Có tiêu chí dừng rõ ràng (ngưỡng SSIM, số vòng lặp tối đa, danh mục giới hạn kỹ thuật).
- [ ] **8. Kiểm tra tính di động của Mẫu Vàng**: Nếu skill có sinh mẫu vàng, đã hướng dẫn đầy đủ quy trình đăng ký vào `goldens/registry.md`.

---

## 6. Giới Hạn Đã Biết & Việc Cần Làm Tiếp

Căn cứ trên các đo đạc thực nghiệm từ `docs/openxml-cookbook.md` (Phần 4 & Phần 5), dưới đây là các giới hạn kỹ thuật của pipeline hiện tại và phương hướng nâng cấp:

### 6.1 Giới Hạn Đã Biết Của Pipeline Hiện Tại

1. **Không hỗ trợ hình ảnh neo trôi nổi bọc chữ (`<wp:anchor>` text wrap)**:
   - *Thực trạng:* Pandoc 3.1.3 chuyển đổi 100% hình ảnh sang dạng inline (`<wp:inline>`). Không thể tự động tạo hiệu ứng bọc chữ đa giác quanh ảnh như Word gốc (`openxml-cookbook.md: Mục 4.4.2`).
   - *Giải pháp hiện tại:* Thay thế bố cục ảnh trôi nổi bằng bảng ẩn 2 cột không viền (cột trái chứa ảnh, cột phải chứa chữ).
2. **Pandoc hoàn toàn bỏ qua Header & Footer từ `reference-doc`**:
   - *Thực trạng:* `reference-doc` dù có chứa `header1.xml` hay `footer1.xml` thì Pandoc vẫn xuất ra file docx không có đầu/chân trang (`openxml-cookbook.md: Mục 4.3`).
   - *Giải pháp hiện tại:* Bắt buộc phải tạo part `header1.xml`/`footer1.xml`, đăng ký quan hệ trong `_rels` và override trong `[Content_Types].xml` ở Tầng 4 (`openxml-cookbook.md: Recipe 1, 2, 13, 14, 15`).
3. **Triệt tiêu các đối tượng đồ họa VML cũ (`<v:shape>`) và Hộp văn bản Word (`<w:txbxContent>`)**:
   - *Thực trạng:* Các file Word cũ chứa hàng trăm shape VML và text box không thể biên dịch trực tiếp từ Markdown (`openxml-cookbook.md: Mục 4.4.4`).
   - *Giải pháp hiện tại:* Chuyển đổi text box thành bảng viền màu `<w:tbl>` và xuất shape vector thành ảnh raster `.png` nhúng vào thư mục `media/`.
4. **Phân vùng Section Break phức tạp đa hướng trong cùng một trang chưa được tổng quát hóa**:
   - *Thực trạng:* Quarto mặc định chỉ xuất 1 section ở cuối tài liệu. Việc chèn section break liên tục giữa trang để xoay ngang khổ giấy cho một bảng rộng rồi xoay dọc lại đòi hỏi can thiệp XML thủ công (`openxml-cookbook.md: Phần 5, Mục 2`).

### 6.2 Kế Hoạch Nâng Cấp Kỹ Thuật Tiếp Theo

- [ ] **Xây dựng thư viện Lua Filter dùng chung**: Chuẩn hóa việc gán custom-class Markdown (ví dụ `::: {.box-theory}`, `::: {.booktabs-table}`) thành thuộc tính XML trung gian, giảm bớt sự phụ thuộc vào việc quét chuỗi thô regex trong Python.
- [ ] **Mở rộng Registry Mẫu Vàng**:
  - Bổ sung mẫu vàng `administrative-vn-nd30` (Văn bản hành chính chuẩn Nghị định 30/2020/NĐ-CP).
  - Bổ sung mẫu vàng `lesson-plan-5512` (Giáo án tiến trình dạy học chuẩn Công văn 5512/BGDĐT).
- [ ] **Tự động hóa phát hiện xung đột Relationship ID**: Xây dựng module parser phân tích `document.xml.rels` tự động cấp phát ID an toàn thay vì hardcode `rIdHeader1`.
- [ ] **Kiểm thử trên Microsoft Word Native**: Thiết lập môi trường kiểm thử trực tiếp trên engine Word Windows/macOS để đánh giá độ chính xác của các đường viền 1/8-pt so với bản render của LibreOffice.
