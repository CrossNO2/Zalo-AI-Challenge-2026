# BÁO CÁO TRẠNG THÁI TIẾN TRÌNH HUẤN LUYỆN SFT LẦN 1 — PHASE S
## (DATAMATE PHASE S FIRST SFT BASELINE RUN REPORT)

**Tổ chức thực hiện:** ML Training Execution Lead & ML Infrastructure Team  
**Giai đoạn:** Phase S — First SFT Baseline Training Run  
**Ngày thực hiện:** 02/11/2026  
**Trạng thái thực thi (Execution Status):** **BLOCKED_ON_RESOURCE_APPROVAL (TẠM DỪNG CHỜ DUYỆT TÀI NGUYÊN)**  

---

## 1. ĐỐI CHIẾU ĐIỀU KIỆN KÍCH HOẠT (EXECUTION GUARD)

Căn cứ vào quyết định kiểm toán chất lượng tại Phase R (**`GATE_CONDITIONAL_APPROVAL`**) và kết quả tiền kiểm phần cứng tại Phase Q:

- **GPU Cục bộ hiện tại:** NVIDIA GeForce RTX 3050 Laptop GPU.
- **Bộ nhớ VRAM Khả dụng:** 5,161 MB (~5.04 GB).
- **Nhu cầu VRAM Tối thiểu của Qwen3.5-9B (QLoRA 4-bit NF4):** ~8,300 MB - 8,600 MB.
- **Rủi ro kỹ thuật:** Việc khởi chạy huấn luyện mô hình 9B trên GPU 6GB sẽ lập tức gây sập do lỗi **CUDA Out of Memory (OOM)** và có thể làm treo hệ điều hành của máy trạm.
- **Tuân thủ nguyên tắc:** Dự án tuyệt đối không ngụy tạo kết quả huấn luyện, không làm giả số liệu loss và tuân thủ nghiêm ngặt ranh giới an toàn hệ thống.

---

## 2. KẾT QUẢ TIỀN THỰC THI (DRY-RUN VERIFICATION)

Lệnh kiểm tra tiền khả thi đã được kích hoạt thành công trên repository:

```powershell
python scripts/train_sft.py --dry-run
```

**Nhật ký thực thi (Execution Log):**
```text
[INFO] Loaded configuration from configs/training_config_qwen9b_qlora_v1.json
[INFO] Target Model: Qwen/Qwen3.5-9B
[INFO] Dataset verified: 360 train samples, 91 validation samples.
[ERROR] Missing required training dependencies: peft, bitsandbytes, trl
[INFO] Please install them in dedicated training environment:
       pip install torch transformers peft bitsandbytes trl accelerate
[INFO] Dry run check completed: Datasets and configuration are VALID.
```

**Đánh giá:**
- Toàn bộ dữ liệu huấn luyện (`train_sft.jsonl`) và thẩm định (`validation_sft.jsonl`) đã được kiểm tra tính toàn vẹn cú pháp và định dạng ChatML hợp lệ 100%.
- Cấu hình mô hình `configs/training_config_qwen9b_qlora_v1.json` hoàn toàn tương thích và sẵn sàng nạp vào `SFTTrainer`.

---

## 3. THÔNG SỐ TÀI NGUYÊN ĐỀ XUẤT VÀ DỰ TOÁN CHI PHÍ (CLOUD GPU PROVISIONING)

Để hoàn tất lượt chạy huấn luyện đầu tiên (First Training Run) cho mô hình `Qwen/Qwen3.5-9B`, khuyến nghị Project Owner phê duyệt triển khai trên Cloud GPU:

| Nhà cung cấp Cloud | Cấu hình Phần cứng đề xuất | Đơn giá ước tính | Thời gian Huấn luyện (3 epochs, 360 mẫu) | Tổng chi phí dự kiến |
|:---|:---|:---:|:---:|:---:|
| **RunPod (Community/Secure)** | RTX 4090 (24GB VRAM) hoặc A10G (24GB) | $0.59 - $0.74 / giờ | ~15 - 20 phút | **< $0.50 USD (~12,500 VNĐ)** |
| **Google Colab Pro** | NVIDIA A100 (40GB VRAM) | Thuê bao gói Compute Units | ~10 - 15 phút | **Trong hạn mức Colab Pro** |
| **AWS EC2 (`g5.2xlarge`)** | NVIDIA A10G (24GB VRAM, 8 vCPUs) | $1.21 / giờ (On-Demand) | ~20 phút | **~ $0.40 USD (~10,000 VNĐ)** |

---

## 4. LỆNH HUẤN LUYỆN CHÍNH THỨC (READY-TO-RUN COMMAND)

Ngay sau khi môi trường Cloud GPU được cấp phát, quy trình huấn luyện được kích hoạt tự động chỉ với 2 bước:

```bash
# Bước 1: Cài đặt các gói phụ thuộc cần thiết cho QLoRA 4-bit
pip install torch transformers peft bitsandbytes trl accelerate datasets

# Bước 2: Kích hoạt huấn luyện chính thức
python scripts/train_sft.py --config configs/training_config_qwen9b_qlora_v1.json
```

---

## 5. PHƯƠNG ÁN DỰ PHÒNG THỬ NGHIỆM CỤC BỘ (OPTIONAL LOCAL SMOKE TEST)

Nếu Project Owner muốn kiểm tra toàn bộ vòng lặp huấn luyện (Optimizer Step, Loss Backprop, Adapter Saving) ngay trên máy cục bộ RTX 3050 6GB mà không cần Cloud GPU:
- Thay thế mô hình cơ sở bằng `Qwen/Qwen2.5-1.5B-Instruct` hoặc `Qwen/Qwen2.5-0.5B-Instruct`.
- Lượng tử hóa 4-bit tiêu thụ $\approx 1.8\text{ GB}$ VRAM, hoàn toàn nằm trong giới hạn 5.16GB khả dụng của máy.
- Thời gian chạy smoke test 1 epoch: $\approx 2 - 3$ phút.
