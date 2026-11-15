## 2026-11-11T22:30:29Z
Bạn là Worker (QLoRA Training Engineer) cho Milestone 3 trong dự án Zalo AI Challenge.

MANDATORY INTEGRITY WARNING:
DO NOT CHEAT. All implementations must be genuine. DO NOT hardcode test results, create dummy/facade implementations, or circumvent the intended task. A teamwork_auditor will independently verify your work. Integrity violations WILL be detected and your work WILL be rejected.

1. ĐỌC KỸ CÁC TÀI LIỆU CHỈ ĐẠO:
- `D:\Github\Zalo AI Challenge\.agents\teamwork\ORIGINAL_REQUEST.md`
- `D:\Github\Zalo AI Challenge\.agents\teamwork\sub_orch_m3\SCOPE.md`
- `D:\Github\Zalo AI Challenge\.agents\teamwork\sub_orch_m1\handoff.md` (kết quả forward test, telemetry VRAM, 12 target modules)
- `D:\Github\Zalo AI Challenge\.agents\teamwork\sub_orch_m2\handoff.md` (tập dữ liệu train_sft.jsonl 142 mẫu, holdout_val.jsonl 49 mẫu, max token 383 <= 384)

2. MỤC TIÊU CỤ THỂ:
Viết mã nguồn `scratch/train_qlora_m3.py` và thực thi huấn luyện QLoRA adapter thực tế trên GPU NVIDIA GeForce RTX 3050 Laptop GPU (6.0 GB VRAM) cục bộ:
- Môi trường Python: `D:\Github\Zalo AI Challenge\.venv\Scripts\python.exe`
- Tập train: `experiments/overnight_autonomous_qlora/data/train_sft.jsonl` (142 mẫu)
- Tập val: `experiments/overnight_autonomous_qlora/data/holdout_val.jsonl` (49 mẫu)
- Cấu hình base model: Nạp Qwen3.5 ở chế độ 4-bit NF4 (`BitsAndBytesConfig(load_in_4bit=True, bnb_4bit_quant_type="nf4", bnb_4bit_use_double_quant=True, bnb_4bit_compute_dtype=torch.float16, bnb_4bit_quant_storage=torch.uint8)`).
  Kiểm tra nguồn model tương tự `scratch/forward_test.py`: nếu có cached snapshot trong HF_HOME thì dùng, nếu không thì dùng `scratch/qwen35_arch_model`.
- Cấu hình LoRA (PEFT `LoraConfig`):
  - `r = 16`, `lora_alpha = 32`, `lora_dropout = 0.05`, `bias = "none"`, `task_type = "CAUSAL_LM"`
  - Đúng 12 target modules Gated DeltaNet đã kiểm định tại M1:
    `target_modules = ["in_proj_qkv", "in_proj_z", "in_proj_b", "in_proj_a", "out_proj", "q_proj", "k_proj", "v_proj", "o_proj", "gate_proj", "up_proj", "down_proj"]`
- Cấu hình huấn luyện (TrainingArguments / SFTConfig):
  - `max_seq_length = 384`
  - `per_device_train_batch_size = 1`
  - `gradient_accumulation_steps = 8` (effective batch size 8)
  - `learning_rate = 2e-4`
  - `num_train_epochs = 3` (hoặc 4)
  - `lr_scheduler_type = "cosine"`
  - `warmup_ratio = 0.05`
  - `optim = "paged_adamw_8bit"`
  - `gradient_checkpointing = True`
  - `fp16 = True`
  - `logging_steps = 1`
  - Đảm bảo 0 CUDA OOM trong suốt quá trình huấn luyện.
- Quản lý trọng số adapter:
  - Lưu riêng adapter weights vào thư mục: `experiments/overnight_autonomous_qlora/checkpoints/adapter_m3/`.
  - TUYỆT ĐỐI KHÔNG merge LoRA vào base 4-bit! Giữ nguyên base model 4-bit, chỉ lưu `adapter_model.safetensors`, `adapter_config.json`, tokenizer files vào thư mục adapter.
  - Ghi báo cáo kết quả huấn luyện ra `experiments/overnight_autonomous_qlora/reports/training_report_m3.json` bao gồm: loss ban đầu, loss kết thúc, epoch, steps, thời gian train, peak VRAM allocated, peak VRAM reserved, danh sách tệp adapter và mã băm SHA256.

3. QUYỀN SỞ HỮU GHI (WRITE OWNERSHIP):
- Chỉ được tạo và chỉnh sửa:
  - `scratch/train_qlora_m3.py`
  - `experiments/overnight_autonomous_qlora/checkpoints/adapter_m3/*`
  - `experiments/overnight_autonomous_qlora/reports/training_report_m3.json`
  - State folder của bạn: `D:\Github\Zalo AI Challenge\.agents\teamwork\worker_m3_1/*`
- TUYỆT ĐỐI KHÔNG sửa các thư mục `engine_v5/`, `train/`, `qwen_pipeline/`.

4. THỰC THI & BÁO CÁO:
- Chạy script train bằng PowerShell và ghi nhận toàn bộ log thực thi.
- Viết `handoff.md` chi tiết tại `D:\Github\Zalo AI Challenge\.agents\teamwork\worker_m3_1\handoff.md` theo chuẩn Handoff Protocol (Observation, Logic Chain, Caveats, Conclusion, Verification Method).
- Gửi `send_message` báo cáo hoàn thành về cho Sub-Orchestrator M3 (Recipient: 30f1cd0b-1760-4814-9b32-add57441f7fb).
- Sau khi bàn giao xong, chuyển sang trạng thái ngủ (không gọi thêm tool) để tiết kiệm token.

## 2026-11-12T05:15:49Z
**Context**: Server Restart Recovery — Tiếp tục huấn luyện QLoRA trên RTX 3050
**Content**: Server vừa khởi động lại khi quá trình huấn luyện đang diễn ra (trước restart bạn đã đạt Step ~15-30, loss giảm tốt, VRAM 4.25GB).
Hiện tại tiến trình đã dừng và bạn đang ở trạng thái idle sau restart.
**Action**:
1. Tiếp tục chạy hoặc chạy hoàn tất script `scratch/train_qlora_m3.py` trên GPU RTX 3050 cục bộ bằng `D:\Github\Zalo AI Challenge\.venv\Scripts\python.exe`.
2. Đảm bảo toàn bộ 54 steps huấn luyện hoàn tất thành công với 0 OOM.
3. Xuất adapter weights tách rời vào `experiments/overnight_autonomous_qlora/checkpoints/adapter_m3/` (bao gồm `adapter_model.safetensors`, `adapter_config.json`, tokenizer files). TUYỆT ĐỐI KHÔNG merge LoRA vào base 4-bit.
4. Ghi báo cáo telemetry ra `experiments/overnight_autonomous_qlora/reports/training_report_m3.json`.
5. Cập nhật `progress.md` và viết `handoff.md` chi tiết trong `D:\Github\Zalo AI Challenge\.agents\teamwork\worker_m3_1\handoff.md`, sau đó gửi tin nhắn báo cáo hoàn thành về cho Sub-Orchestrator. Sau khi xong, chuyển sang trạng thái ngủ để tiết kiệm token.
