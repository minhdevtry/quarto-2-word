# Mẫu Vàng: Kế Hoạch Bài Dạy / Giáo Án (Công Văn 5512/BGDĐT)

Bộ khung mẫu chuẩn dành cho Kế hoạch bài dạy / Giáo án sư phạm các cấp học tại Việt Nam tuân thủ chuẩn cấu trúc theo **Công văn số 5512/BGDĐT-GDTrH** của Bộ Giáo dục và Đào tạo.

## 📁 Cấu Trúc Bộ Khung

- `lesson_plan.qmd`: File nguồn Quarto Markdown mẫu hoàn chỉnh chứa đầy đủ 4 hoạt động dạy học chuẩn (Mở đầu, Hình thành kiến thức, Luyện tập, Vận dụng) và Phiếu học tập phụ lục.
- `template.docx`: File mẫu Word tham chiếu (reference-doc) chuẩn hóa font Times New Roman, cấu trúc Heading và Table styles.
- `polish_lesson_docx.py`: Script Python hậu xử lý OpenXML chuyên sâu:
  - Căn lề khổ giấy A4 chuẩn sư phạm: Trên 20mm, Dưới 20mm, Trái 25mm, Phải 20mm.
  - Tự động gán `<w:tblHeader/>` cho toàn bộ hàng tiêu đề bảng để **lặp lại header tự động** khi bảng tiến trình kéo dài qua nhiều trang.
  - Tự động gán `<w:cantSplit/>` cho mọi hàng bảng để chống xé đôi hàng khi ngắt trang.
  - Định dạng bảng tiến trình hoạt động dạy học 2 cột chuẩn (`w:tcW` 5000 dxa và 4400 dxa) với viền xanh sư phạm `#0D87D3` và header nền xanh nhạt `#E0F2FE`.
- `README.md`: Tài liệu hướng dẫn sử dụng bộ khung.

## 🚀 Hướng Dẫn Sử Dụng & Biên Dịch

### 1. Khởi tạo tài liệu mới từ CLI `q2w`
```bash
python3 tools/q2w.py init lesson-plan-5512 ./my-lesson-plan "KẾ HOẠCH BÀI DẠY: BÀI 2 - CỘNG TRỪ SỐ HỮU TỈ"
```

### 2. Biên dịch 1 lệnh
```bash
# Sử dụng công cụ q2w:
python3 tools/q2w.py build ./my-lesson-plan/lesson_plan.qmd

# Hoặc chạy trực tiếp trong thư mục:
quarto render lesson_plan.qmd --to docx
python3 polish_lesson_docx.py lesson_plan.docx
```

## 📋 Hợp Đồng Cấu Trúc Bắt Buộc (Structural Contract)

### 1. Bảng Thông Tin Đầu Trang (Meta Header)
Bắt buộc dùng bảng Markdown 2 cột không viền:
```markdown
| **Trường:** THCS Chu Văn An<br>**Tổ chuyên môn:** Toán - Tin học | **Giáo viên:** Nguyễn Thị Mai Linh<br>**Môn học:** Toán 7 |
|:---|:---|
```

### 2. Bảng Tiến Trình Hoạt Động Dạy Học (Activity Table)
Bắt buộc sử dụng cấu trúc bảng 2 cột:
- Cột 1: **Hoạt động của Giáo viên & Học sinh** (Triển khai tuần tự 4 bước: *Bước 1: Chuyển giao nhiệm vụ*, *Bước 2: Thực hiện nhiệm vụ*, *Bước 3: Báo cáo, thảo luận*, *Bước 4: Kết luận, nhận định*).
- Cột 2: **Sản phẩm dự kiến cần đạt** (Nội dung ghi bảng, lời giải, kiến thức trọng tâm).

```markdown
| Hoạt động của Giáo viên & Học sinh | Sản phẩm dự kiến cần đạt |
|:---|:---|
| **Bước 1: Chuyển giao nhiệm vụ**<br>- GV giao nhiệm vụ...<br><br>**Bước 2: Thực hiện nhiệm vụ**<br>- HS làm việc nhóm...<br><br>**Bước 3: Báo cáo, thảo luận**<br>- Đại diện trình bày...<br><br>**Bước 4: Kết luận, nhận định**<br>- GV chốt kiến thức... | **Nội dung kiến thức:**<br>- Định nghĩa...<br>- Ví dụ minh họa... |

: Tiến trình Hoạt động 1: Mở đầu và Khởi động {#tbl-act1}
```

### 3. Khung Phiếu Học Tập / Phụ Lục (Callout Box)
```markdown
::: {.callout-note}
### PHIẾU HỌC TẬP SỐ 1
**Họ và tên:** ............................................. **Lớp:** 7A...

Nội dung câu hỏi bài tập tại đây...
:::
```
