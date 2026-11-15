# DANH MỤC CÁC ĐIỂM NGHẼN TRƯỚC HUẤN LUYỆN (PRETRAINING BLOCKERS REGISTER)
## DATAMATE AI — QWEN3.5-9B QLORA PREPARATION

**Mã tài liệu:** `REG-ML-BLOCKERS-V1`  
**Ngày cập nhật:** 2026-11-02  
**Trạng thái kiểm soát:** HARD STOP ACTIVE (Cấm tuyệt đối mọi hành vi chạy lệnh training trước khi gỡ bỏ P0).

---

## 1. Phân loại Cấp độ Điểm nghẽn (Severity Classification)

- **`P0` (Critical Blocker):** Bắt buộc phải giải quyết hoặc có quyết định phê duyệt chính thức trước khi khởi động bất kỳ lượt huấn luyện nào.
- **`P1` (High Priority Recommendation):** Khuyến nghị giải quyết để đảm bảo chất lượng mô hình và tránh lãng phí chi phí tính toán.
- **`P2` (Medium Priority):** Có thể xử lý trong các chu kỳ lặp sau (post-baseline iteration).

---

## 2. Bảng Đăng ký Điểm nghẽn Chi tiết (Blockers Table)

| Mã ID | Cấp độ | Tên Điểm nghẽn | Minh chứng Kỹ thuật (Evidence) | Tác động (Impact) | Đề xuất Hướng Xử lý (Proposed Resolution) | Bên Phụ trách | Trạng thái |
|:---|:---:|:---|:---|:---|:---|:---:|:---:|
| **`BLK-P0-01`** | **P0** | **Phần cứng Local OOM (RTX 3050 Laptop 6GB VRAM)** | Model Qwen3.5-9B weights 4-bit NF4 chiếm ~5.0GB; optimizer + gradient + activation vượt >7.5GB VRAM. Physical VRAM chỉ có 6.0GB. | Huấn luyện cục bộ chắc chắn bị lỗi `CUDA Out of Memory` hoặc tràn RAM/Disk cực chậm. | **Bắt buộc triển khai trên Cloud GPU** có VRAM >= 24GB (NVIDIA L4, A10G, RTX 4090, hoặc A100). | Project Owner & Infrastructure Lead | **OPEN (P0)** |
| **`BLK-P0-02`** | **P0** | **Chưa có Lệnh Phê duyệt Chính thức Tải Model 9B & Chi phí Cloud GPU** | Nguyên tắc bất biến và Hard Stop yêu cầu không tự ý tải weights 9B (~18GB bf16) hoặc phát sinh chi phí hạ tầng. | Chưa thể tải base model và tokenizer chính thức về môi trường chạy. | Trình Project Owner báo cáo thẩm định phần cứng để nhận quyết định môi trường (Colab Pro hoặc Cloud VM). | Project Owner | **PENDING_APPROVAL** |
| **`BLK-P1-01`** | **P1** | **2,484 / 3,000 Câu hỏi Huấn luyện Còn ở Trạng thái Unresolved** | Hiện tại mới có 516 mẫu được gán nhãn tự động theo quy tắc tất định 100%. 2,484 câu hỏi phức tạp còn lại cần quy tắc phân giải bảng hoặc teacher distillation. | Quy mô tập huấn luyện hiện tại là 411 train / 105 val. Đủ cho baseline proof-of-concept, nhưng chưa phủ 100% các biến thể câu hỏi phức tạp. | Tiến hành benchmark chọn Teacher Model (Qwen-2.5-72B hoặc GPT-4o) để tạo candidate labels cho 2,484 câu hỏi, lọc qua 10 Quality Gates. | Senior ML Lead | **READY_FOR_EXPANSION** |
| **`BLK-P1-02`** | **P1** | **Quyết định Mở Kiến trúc Phase 6 Còn Tồn tại (`ISS-PH6-001`, `003`, `005`)** | Bảng `Bridge_Service_Mechanic` chưa chốt quan hệ 1:N hay M:N; Độ hạt bảo hành dịch vụ; Bí danh sản phẩm `dev_001`. | Các câu hỏi liên quan đến thợ sửa xe hoặc bí danh chưa thể tạo Golden Plan an toàn. | Giữ nguyên trạng thái từ chối (UNANSWERABLE / Open Decision) cho các câu hỏi thuộc nhóm này cho đến khi Owner chốt. | Project Owner | **PRESERVED_OPEN** |
| **`BLK-P2-01`** | **P2** | **Tối ưu hóa Bnb 4-bit NF4 Kernel trên Windows vs Linux** | `bitsandbytes` 0.50.2 đã pass test cơ bản trên Windows, nhưng môi trường Linux (Ubuntu / Docker) trên Cloud GPU luôn ổn định hơn cho multi-epoch SFT. | Rủi ro lỗi driver tương thích nếu cố chạy trên Windows local. | Chuẩn hóa Dockerfile chạy môi trường Linux trên Cloud GPU. | ML Platform Lead | **PLANNED** |

---
*Bảng danh mục điểm nghẽn kết thúc tại đây. Hard Stop tiếp tục duy trì cho đến khi Project Owner phê chuẩn `BLK-P0-01` và `BLK-P0-02`.*
"""
