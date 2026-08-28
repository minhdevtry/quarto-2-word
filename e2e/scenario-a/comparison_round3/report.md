# 📊 Báo Cáo So Sánh Trực Quan DOCX

- **Kết quả tổng quan**: ❌ **FAIL (CHƯA ĐẠT)**
- **Điểm tương đồng trung bình**: **`40.31%`** (Ngưỡng yêu cầu: `98.0%`)
- **Số trang (Mẫu ↔ Thành phẩm)**: 8 trang vs 4 trang ⚠️ **(Lệch số trang!)**
- **Trang lệch nhiều nhất**: **Trang 5** (`0.00%`)

## 📑 Chi Tiết Từng Trang

| Trang | Điểm SSIM | Trạng thái | Lệch Pixels | Vùng lệch chính | Ảnh đối chiếu |
| :---: | :---: | :---: | :---: | :--- | :---: |
| **Trang 01** | **83.67%** | ❌ FAIL | `4.62%` | 10 vùng: Nửa trên trang (Thân bài) (ở giữa); Nửa trên trang (Thân bài) (bên trái) | `side-001.png` |
| **Trang 02** | **75.33%** | ❌ FAIL | `16.68%` | 10 vùng: Nửa trên trang (Thân bài) (ở giữa); Nửa trên trang (Thân bài) (bên phải) | `side-002.png` |
| **Trang 03** | **82.97%** | ❌ FAIL | `10.84%` | 8 vùng: Nửa trên trang (Thân bài) (ở giữa) | `side-003.png` |
| **Trang 04** | **80.52%** | ❌ FAIL | `14.24%` | 9 vùng: Giữa trang (Thân bài / Bảng) (ở giữa); Giữa trang (Thân bài / Bảng) (bên trái) | `side-004.png` |
| **Trang 05** | **0.00%** | ❌ MISSING_PAGE | `100.00%` | Trang thiếu ở thành phẩm (Mẫu có nhưng thành phẩm không có) | `-` |
| **Trang 06** | **0.00%** | ❌ MISSING_PAGE | `100.00%` | Trang thiếu ở thành phẩm (Mẫu có nhưng thành phẩm không có) | `-` |
| **Trang 07** | **0.00%** | ❌ MISSING_PAGE | `100.00%` | Trang thiếu ở thành phẩm (Mẫu có nhưng thành phẩm không có) | `-` |
| **Trang 08** | **0.00%** | ❌ MISSING_PAGE | `100.00%` | Trang thiếu ở thành phẩm (Mẫu có nhưng thành phẩm không có) | `-` |

## 🔍 Phân Tích & Hướng Dẫn Sửa Đổi

- ⚠️ **Lệch số lượng trang**: Mẫu có `8` trang nhưng thành phẩm tạo ra `4` trang. Cần kiểm tra lại ngắt trang (`keepNext`, `cantSplit`, margins hoặc cỡ chữ).
- 🎯 **Trang cần ưu tiên sửa**: **Trang 2** có độ tương đồng thấp nhất trong các trang đối chiếu (75.33%).
  - Các khu vực phát hiện lệch lớn:
    - **[1] Nửa trên trang (Thân bài) (ở giữa)**: diện tích lệch ~ 276420 px.
    - **[2] Nửa trên trang (Thân bài) (bên phải)**: diện tích lệch ~ 5676 px.
    - **[3] Nửa trên trang (Thân bài) (ở giữa)**: diện tích lệch ~ 482460 px.
    - **[4] Nửa trên trang (Thân bài) (bên phải)**: diện tích lệch ~ 5762 px.
    - **[5] Giữa trang (Thân bài / Bảng) (ở giữa)**: diện tích lệch ~ 12064 px.
  - Xem ảnh đối chiếu trực quan tại: `side-002.png`
