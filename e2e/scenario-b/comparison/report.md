# 📊 Báo Cáo So Sánh Trực Quan DOCX

- **Kết quả tổng quan**: ❌ **FAIL (CHƯA ĐẠT)**
- **Điểm tương đồng trung bình**: **`81.45%`** (Ngưỡng yêu cầu: `95.0%`)
- **Số trang (Mẫu ↔ Thành phẩm)**: 6 trang vs 5 trang ⚠️ **(Lệch số trang!)**
- **Trang lệch nhiều nhất**: **Trang 6** (`0.00%`)

## 📑 Chi Tiết Từng Trang

| Trang | Điểm SSIM | Trạng thái | Lệch Pixels | Vùng lệch chính | Ảnh đối chiếu |
| :---: | :---: | :---: | :---: | :--- | :---: |
| **Trang 01** | **88.73%** | ❌ FAIL | `3.62%` | 10 vùng: Nửa trên trang (Thân bài) (ở giữa); Nửa trên trang (Thân bài) (bên phải) | `side-001.png` |
| **Trang 02** | **100.00%** | ✅ PASS | `0.00%` | Khớp chuẩn, không lệch đáng kể | `side-002.png` |
| **Trang 03** | **100.00%** | ✅ PASS | `0.00%` | Khớp chuẩn, không lệch đáng kể | `side-003.png` |
| **Trang 04** | **100.00%** | ✅ PASS | `0.00%` | Khớp chuẩn, không lệch đáng kể | `side-004.png` |
| **Trang 05** | **100.00%** | ✅ PASS | `0.00%` | Khớp chuẩn, không lệch đáng kể | `side-005.png` |
| **Trang 06** | **0.00%** | ❌ MISSING_PAGE | `100.00%` | Trang thiếu ở thành phẩm (Mẫu có nhưng thành phẩm không có) | `-` |

## 🔍 Phân Tích & Hướng Dẫn Sửa Đổi

- ⚠️ **Lệch số lượng trang**: Mẫu có `6` trang nhưng thành phẩm tạo ra `5` trang. Cần kiểm tra lại ngắt trang (`keepNext`, `cantSplit`, margins hoặc cỡ chữ).
- 🎯 **Trang cần ưu tiên sửa**: **Trang 1** có độ tương đồng thấp nhất trong các trang đối chiếu (88.73%).
  - Các khu vực phát hiện lệch lớn:
    - **[1] Nửa trên trang (Thân bài) (ở giữa)**: diện tích lệch ~ 31584 px.
    - **[2] Nửa trên trang (Thân bài) (ở giữa)**: diện tích lệch ~ 76880 px.
    - **[3] Nửa trên trang (Thân bài) (bên phải)**: diện tích lệch ~ 3034 px.
    - **[4] Nửa trên trang (Thân bài) (bên phải)**: diện tích lệch ~ 9798 px.
    - **[5] Giữa trang (Thân bài / Bảng) (ở giữa)**: diện tích lệch ~ 14711 px.
  - Xem ảnh đối chiếu trực quan tại: `side-001.png`
