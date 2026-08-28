# 📊 Báo Cáo So Sánh Trực Quan DOCX

- **Kết quả tổng quan**: ❌ **FAIL (CHƯA ĐẠT)**
- **Điểm tương đồng trung bình**: **`22.12%`** (Ngưỡng yêu cầu: `98.0%`)
- **Số trang (Mẫu ↔ Thành phẩm)**: 1 trang vs 4 trang ⚠️ **(Lệch số trang!)**
- **Trang lệch nhiều nhất**: **Trang 2** (`0.00%`)

## 📑 Chi Tiết Từng Trang

| Trang | Điểm SSIM | Trạng thái | Lệch Pixels | Vùng lệch chính | Ảnh đối chiếu |
| :---: | :---: | :---: | :---: | :--- | :---: |
| **Trang 01** | **88.49%** | ❌ FAIL | `3.36%` | 8 vùng: Đầu trang (Header / Tiêu đề) (ở giữa); Đầu trang (Header / Tiêu đề) (bên trái); Nửa trên trang (Thân bài) (ở giữa) | `side-001.png` |
| **Trang 02** | **0.00%** | ❌ EXTRA_PAGE | `100.00%` | Trang thừa ở thành phẩm (Mẫu không có trang này) | `-` |
| **Trang 03** | **0.00%** | ❌ EXTRA_PAGE | `100.00%` | Trang thừa ở thành phẩm (Mẫu không có trang này) | `-` |
| **Trang 04** | **0.00%** | ❌ EXTRA_PAGE | `100.00%` | Trang thừa ở thành phẩm (Mẫu không có trang này) | `-` |

## 🔍 Phân Tích & Hướng Dẫn Sửa Đổi

- ⚠️ **Lệch số lượng trang**: Mẫu có `1` trang nhưng thành phẩm tạo ra `4` trang. Cần kiểm tra lại ngắt trang (`keepNext`, `cantSplit`, margins hoặc cỡ chữ).
- 🎯 **Trang cần ưu tiên sửa**: **Trang 1** có độ tương đồng thấp nhất trong các trang đối chiếu (88.49%).
  - Các khu vực phát hiện lệch lớn:
    - **[1] Đầu trang (Header / Tiêu đề) (ở giữa)**: diện tích lệch ~ 68273 px.
    - **[2] Đầu trang (Header / Tiêu đề) (bên trái)**: diện tích lệch ~ 28116 px.
    - **[3] Nửa trên trang (Thân bài) (ở giữa)**: diện tích lệch ~ 18816 px.
    - **[4] Nửa trên trang (Thân bài) (bên trái)**: diện tích lệch ~ 15789 px.
    - **[5] Giữa trang (Thân bài / Bảng) (ở giữa)**: diện tích lệch ~ 725931 px.
  - Xem ảnh đối chiếu trực quan tại: `side-001.png`
