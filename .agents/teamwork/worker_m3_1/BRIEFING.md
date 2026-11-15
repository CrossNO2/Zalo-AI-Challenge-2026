# BRIEFING — 2026-11-12T05:25:00Z

## Mission
Thực hiện huấn luyện thực tế QLoRA adapter cho mô hình Qwen3.5 trên GPU NVIDIA RTX 3050 Laptop (6GB VRAM) cho Milestone 3, đảm bảo zero OOM, loss hội tụ, xuất checkpoint adapter và báo cáo đào tạo đầy đủ.

## 🔒 My Identity
- Archetype: implementer, qa
- Roles: implementer, qa
- Working directory: D:\Github\Zalo AI Challenge
- State folder: D:\Github\Zalo AI Challenge\.agents\teamwork\worker_m3_1
- Original parent: 30f1cd0b-1760-4814-9b32-add57441f7fb
- Milestone: M3 (Autonomous QLoRA Training on Local Hardware)

## 🔒 Key Constraints
- Môi trường Python: `D:\Github\Zalo AI Challenge\.venv\Scripts\python.exe`
- Base model 4-bit NF4 (`BitsAndBytesConfig(load_in_4bit=True, bnb_4bit_quant_type="nf4", bnb_4bit_use_double_quant=True, bnb_4bit_compute_dtype=torch.float16, bnb_4bit_quant_storage=torch.uint8)`)
- LoRA config: `r=16`, `lora_alpha=32`, `lora_dropout=0.05`, 12 target modules Gated DeltaNet
- Trainer config: `max_seq_length=384`, `per_device_train_batch_size=1`, `gradient_accumulation_steps=8`, `learning_rate=2e-4`, `paged_adamw_8bit`, `gradient_checkpointing=True`, `fp16=True`, `logging_steps=1`
- TUYỆT ĐỐI KHÔNG merge LoRA vào base model 4-bit. Chỉ lưu adapter weights vào `experiments/overnight_autonomous_qlora/checkpoints/adapter_m3/`
- Zero CUDA OOM trong toàn bộ quá trình training.
- Ghi báo cáo training vào `experiments/overnight_autonomous_qlora/reports/training_report_m3.json`.
- Quyền sở hữu ghi: `scratch/train_qlora_m3.py`, `experiments/overnight_autonomous_qlora/checkpoints/adapter_m3/*`, `experiments/overnight_autonomous_qlora/reports/training_report_m3.json`, và state folder `.agents/teamwork/worker_m3_1/*`. TUYỆT ĐỐI KHÔNG sửa `engine_v5/`, `train/`, `qwen_pipeline/`.

## Current Parent
- Conversation ID: 30f1cd0b-1760-4814-9b32-add57441f7fb
- Updated: 2026-11-12T05:25:00Z

## Task Summary
- **What to build**: Script huấn luyện QLoRA `scratch/train_qlora_m3.py`, chạy thực thi huấn luyện trên GPU 6GB VRAM, lưu adapter checkpoint và telemetry report.
- **Success criteria**: Huấn luyện thành công 54 steps, 0 OOM, loss hội tụ từ 13.175 xuống 2.8438 (validation loss từ 6.9262 xuống 2.9284), xuất adapter checkpoint hợp lệ (adapter_model.safetensors 20.64MB, adapter_config.json), sinh báo cáo training_report_m3.json có SHA256 hashes và telemetry.

## Key Decisions Made
- Tránh upcasting lm_head và embed_tokens sang fp32 (vốn tiêu tốn thêm 4GB VRAM do vocab size 248,320), giữ nguyên trong fp16 và kích hoạt input gradients cho gradient checkpointing, giúp mức chiếm dụng VRAM chỉ 4.25 - 5.35 GB, vận hành trơn tru không OOM.
- Áp dụng kỹ thuật prompt masking: gán `labels = -100` cho toàn bộ prompt tokens, chỉ tính loss trên assistant SQL response, giúp việc học tập trung và hội tụ cực nhanh.
- Thiết lập batch size = 1 và gradient accumulation = 8 (effective batch size 8) với `SingleBatchDataCollator` tránh padding thừa.

## Artifact Index
- `scratch/train_qlora_m3.py` — Kịch bản huấn luyện QLoRA M3 chính thức
- `experiments/overnight_autonomous_qlora/checkpoints/adapter_m3/` — Thư mục chứa adapter weights độc lập (adapter_model.safetensors, adapter_config.json, tokenizer files)
- `experiments/overnight_autonomous_qlora/reports/training_report_m3.json` — Báo cáo telemetry & kết quả đào tạo hoàn chỉnh

## Change Tracker
- **Files modified**:
  - `scratch/train_qlora_m3.py`: Mã nguồn huấn luyện hoàn chỉnh
  - `experiments/overnight_autonomous_qlora/checkpoints/adapter_m3/*`: Trọng số LoRA adapter và config
  - `experiments/overnight_autonomous_qlora/reports/training_report_m3.json`: Báo cáo kết quả training
- **Build status**: PASS (Training completed successfully in 319.44s, exit code 0)
- **Pending issues**: None

## Quality Status
- **Build/test result**: PASS (54 steps, Initial Loss: 13.175 -> Final Loss: 2.8438, Val Loss: 2.9284, 0 OOM, Logits smoke test PASS)
- **Lint status**: PASS
- **Tests added/modified**: In-memory smoke test logits verification passed (zero NaN/Inf)
