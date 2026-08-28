# Mẫu Vàng: Văn Bản Hành Chính Nhà Nước (Nghị Định 30/2020/NĐ-CP)

Bộ khung mẫu chuẩn dành cho văn bản hành chính nhà nước tại Việt Nam (Kế hoạch, Quyết định, Công văn, Tờ trình, Thông báo, Báo cáo...) tuân thủ chặt chẽ các quy định về thể thức và kỹ thuật trình bày theo **Nghị định số 30/2020/NĐ-CP**.

## 📁 Cấu Trúc Bộ Khung

- `administrative.qmd`: File nguồn Quarto Markdown mẫu hoàn chỉnh chứa đầy đủ các khối cấu trúc thể thức văn bản hành chính.
- `template.docx`: File mẫu Word tham chiếu (reference-doc) đã chuẩn hóa font Times New Roman và kiểu dáng tương thích OpenXML.
- `polish_admin_docx.py`: Script Python hậu xử lý OpenXML chuyên dụng:
  - Căn lề khổ giấy A4 chuẩn NĐ 30: Trên 20mm, Dưới 20mm, **Trái 30mm** (đóng gáy hồ sơ), Phải 15mm.
  - Xóa viền bảng Quốc hiệu / Tiêu ngữ (Header) và bảng Nơi nhận / Chữ ký (Footer).
  - Áp dụng `cantSplit` chống xé dòng bảng và `tblHeader` cho bảng số liệu dự toán.
- `README.md`: Tài liệu hướng dẫn sử dụng bộ khung.

## 🚀 Hướng Dẫn Sử Dụng & Biên Dịch

### 1. Khởi tạo tài liệu mới từ CLI `q2w`
```bash
python3 tools/q2w.py init administrative-vn-nd30 ./my-admin-doc "KẾ HOẠCH CÔNG TÁC NĂM 2026"
```

### 2. Biên dịch 1 lệnh
```bash
# Sử dụng công cụ q2w:
python3 tools/q2w.py build ./my-admin-doc/administrative.qmd

# Hoặc chạy trực tiếp trong thư mục:
quarto render administrative.qmd --to docx
python3 polish_admin_docx.py administrative.docx
```

## 📋 Hợp Đồng Cấu Trúc Bắt Buộc (Structural Contract)

### 1. Bảng Quốc Hiệu & Tiêu Ngữ (Header)
Bắt buộc dùng bảng Markdown 2 cột không viền:
```markdown
| **ỦY BAN NHÂN DÂN THÀNH PHỐ**<br>**SỞ KHOA HỌC VÀ CÔNG NGHỆ**<br>Số: 128/KH-SKHCN | **CỘNG HÒA XÃ HỘI CHỦ NGHĨA VIỆT NAM**<br>**Độc lập - Tự do - Hạnh phúc**<br>*Hà Nội, ngày 28 tháng 8 năm 2026* |
|:---|:---:|
```

### 2. Tên Loại Văn Bản & Trích Yếu
```markdown
::: {custom-style="Title"}
**KẾ HOẠCH**
:::

::: {custom-style="Subtitle"}
**Về việc triển khai chuyển đổi số và ứng dụng CNTT giai đoạn 2026 - 2030**
:::
```

### 3. Bảng Nơi Nhận & Chữ Ký (Signatures)
Bắt buộc dùng bảng Markdown 2 cột ở cuối văn bản:
```markdown
| ***Nơi nhận:***<br>- Thường trực UBND TP;<br>- Lãnh đạo đơn vị;<br>- Lưu: VT, CNTT. | **GIÁM ĐỐC**<br>*(Ký, ghi rõ họ tên và đóng dấu)*<br><br><br><br>**TS. Nguyễn Văn An** |
|:---|:---:|
```
