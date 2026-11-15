# BÁO CÁO MỨC ĐỘ SẴN SÀNG CỦA MÔI TRƯỜNG HUẤN LUYỆN — PHASE Q
## (DATAMATE TRAINING ENVIRONMENT & HARDWARE READINESS REPORT)

**Tổ chức thực hiện:** ML Infrastructure & Training Pipeline Lead  
**Giai đoạn:** Phase Q — Model Architecture, Environment Verification & Hardware Capacity  
**Ngày thực hiện:** 02/11/2026  
**Trạng thái môi trường:** **CẦN DUYỆT TÀI NGUYÊN (HARDWARE CONSTRAINED / BLOCKED ON RESOURCE)**  

---

## 1. KẾT QUẢ KIỂM TRA MÔI TRƯỜNG THỰC THI (ENVIRONMENT PREFLIGHT)

Tập lệnh tiền kiểm định `scripts/training_preflight.py` đã được kích hoạt trực tiếp trên môi trường ảo của repository (`.venv`):

| Hạng mục tiền kiểm | Yêu cầu kỹ thuật | Hiện trạng thực tế | Đánh giá |
|:---|:---|:---|:---:|
| **Python Version** | $\ge 3.10$ | `3.12.10 (AMD64)` | **PASS** |
| **PyTorch & CUDA** | PyTorch hỗ trợ GPU CUDA | `2.11.0+cu128` (CUDA Available) | **PASS** |
| **GPU Phần cứng** | NVIDIA GPU | `NVIDIA GeForce RTX 3050 Laptop GPU` | **PASS** |
| **Thư viện Transformers** | $\ge 4.40$ | `5.22.1` | **PASS** |
| **Thư viện Accelerate** | Quản lý phân phối tài nguyên | `1.15.0` | **PASS** |
| **Thư viện PEFT** | $\ge 0.10$ | `Chưa cài đặt (None)` | **BLOCKED** |
| **Thư viện BitsAndBytes** | $\ge 0.43$ (4-bit NF4) | `Chưa cài đặt (None)` | **BLOCKED** |
| **Thư viện TRL** | $\ge 0.8$ (SFTTrainer) | `Chưa cài đặt (None)` | **BLOCKED** |

---

## 2. PHÂN TÍCH NĂNG LỰC BỘ NHỚ VÀ RỦI RO PHẦN CỨNG (HARDWARE CAPACITY AUDIT)

### Bảng toán học bộ nhớ cho kiến trúc Qwen3.5-9B (QLoRA 4-bit NF4):

1. **Trọng số mô hình cơ sở (4-bit NormalFloat):**  
   $$9.0 \times 10^9 \text{ tham số} \times 0.5 \text{ bytes} \approx 4.50 \text{ GB}$$  
   (Cộng thêm overhead và buffer chuyển đổi: $\approx 5.20 \text{ GB}$)
2. **Tham số LoRA Adapter ($r=16, \alpha=32$ trên 7 module chiếu):**  
   $$\approx 0.20 \text{ GB}$$
3. **Trạng thái Optimizer (Paged AdamW 8-bit):**  
   $$\approx 0.40 \text{ GB}$$
4. **Bộ nhớ Kích hoạt (Activations với seq_len=2048, batch_size=1, gradient checkpointing):**  
   $$\approx 2.50 \text{ GB}$$
5. **Tổng bộ nhớ VRAM tối thiểu bắt buộc:**  
   $$\mathbf{VRAM_{min} \approx 8.30 \text{ GB} - 8.60 \text{ GB}}$$

### Đối chiếu thực tế trên GPU cục bộ:
- **Tổng VRAM vật lý:** **6,144 MB (6.00 GB)**.
- **VRAM khả dụng hiện tại (Free):** **5,161 MB (5.04 GB)**.
- **Mức thâm hụt bộ nhớ (Deficit):** **$-3.26 \text{ GB}$ VRAM**.

> [!CAUTION]
> **KẾT LUẬN KỸ THUẬT VỀ PHẦN CỨNG CỤC BỘ:**  
> Nỗ lực nạp mô hình `Qwen/Qwen3.5-9B` trên GPU RTX 3050 (6GB) chắc chắn sẽ kích hoạt lỗi tràn bộ nhớ **CUDA Out of Memory (OOM)** hoặc đóng băng hệ điều hành máy tính của người dùng. Tuân thủ nguyên tắc an toàn, hệ thống tuyệt đối không giả lập thông số hoặc cố tình chạy huấn luyện 9B trên phần cứng không đủ dung lượng.

---

## 3. THIẾT KẾ CẤU HÌNH HUẤN LUYỆN CHUẨN (TRAINING SPECIFICATION)

Cấu hình huấn luyện sản xuất đã được đóng gói và ghi nhận tại `configs/training_config_qwen9b_qlora_v1.json`:

- **Mô hình cơ sở:** `Qwen/Qwen3.5-9B` (Dự phòng: `Qwen/Qwen2.5-7B-Instruct`).
- **Lượng tử hóa:** 4-bit NormalFloat (NF4), double quantization, compute dtype: `bfloat16`.
- **Cấu hình LoRA:** $r=16$, $\alpha=32$, dropout=$0.05$, Target modules: `q_proj`, `k_proj`, `v_proj`, `o_proj`, `gate_proj`, `up_proj`, `down_proj`.
- **Tham số tối ưu hóa:**
  - `per_device_train_batch_size`: 1
  - `gradient_accumulation_steps`: 8 (Effective batch size = 8)
  - `learning_rate`: $2 \times 10^{-4}$ với cosine scheduler và warmup 3%.
  - `gradient_checkpointing`: `True`
  - `max_seq_length`: 2048
  - `num_train_epochs`: 3
  - `logging_steps`: 5, `eval_steps`: 50, `save_steps`: 50.

---

## 4. ĐỀ XUẤT GIẢI PHÁP VÀ ĐIỀU KIỆN TIẾP TỤC

Để triển khai Phase S thực thi huấn luyện mô hình thực tế, cần thực hiện một trong hai phương án:

1. **Phương án A (Khuyến nghị sản xuất):**  
   Triển khai script huấn luyện trên Cloud GPU (Google Colab Pro A100, RunPod A10G 24GB, hoặc AWS g5.2xlarge). Cần sự phê duyệt chi phí từ Project Owner.
2. **Phương án B (Thử nghiệm cục bộ Smoke Test):**  
   Sử dụng mô hình nhỏ cùng kiến trúc (`Qwen/Qwen2.5-1.5B-Instruct` hoặc `Qwen/Qwen2.5-0.5B-Instruct`) để kiểm tra toàn trình đường ống SFTTrainer ngay trên RTX 3050 6GB mà không gây OOM.
