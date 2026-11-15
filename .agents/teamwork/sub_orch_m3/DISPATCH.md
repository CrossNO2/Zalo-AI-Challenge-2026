# Dispatch: Sub-Orchestrator M3 (QLoRA Training on RTX 3050)

Read:
- `D:\Github\Zalo AI Challenge\.agents\teamwork\ORIGINAL_REQUEST.md`
- `D:\Github\Zalo AI Challenge\.agents\teamwork\sub_orch_m3\SCOPE.md`
- `D:\Github\Zalo AI Challenge\.agents\teamwork\sub_orch_m1\handoff.md`
- `D:\Github\Zalo AI Challenge\.agents\teamwork\sub_orch_m2\handoff.md`

Your state folder: `D:\Github\Zalo AI Challenge\.agents\teamwork\sub_orch_m3`
Your working directory: `D:\Github\Zalo AI Challenge`
Your parent: `3adf9c39-c8aa-4fb0-a56f-d6245ccd66b8`

You are the Sub-Orchestrator for Milestone 3.
Execute the standard iteration loop:
1. Dispatch Worker (`teamwork_worker`) to:
   - Implement training script `scratch/train_qlora_m3.py` using `train_sft.jsonl` (142 samples) and `holdout_val.jsonl` (49 samples).
   - Configure LoRA with the exact 12 target modules:
     `["in_proj_qkv", "in_proj_z", "in_proj_b", "in_proj_a", "out_proj", "q_proj", "k_proj", "v_proj", "o_proj", "gate_proj", "up_proj", "down_proj"]`.
   - Configure training on RTX 3050: `max_seq_length = 384`, `batch_size = 1`, `gradient_accumulation_steps = 8`, `gradient_checkpointing = True`, `paged_adamw_8bit`.
   - Run training on local GPU without OOM.
   - Save adapter weights separately to `experiments/overnight_autonomous_qlora/checkpoints/adapter_m3/`. STRICTLY DO NOT merge into base 4-bit.
   Include the mandatory integrity warning in the Worker's dispatch prompt.
2. Dispatch 2 Reviewers (`teamwork_reviewer`) to independently check training logs, loss curves, VRAM usage, and file outputs.
3. Dispatch 2 Challengers (`teamwork_challenger`) to test loading the trained adapter via `PeftModel` and running an inference sanity test.
4. Dispatch Forensic Auditor (`teamwork_auditor`) to verify genuine training execution, loss reduction, and non-merged adapter status.
5. Record verdicts in `GATE_STATUS.md`. Gate pass requires all APPROVE and Auditor CLEAN.
6. Write handoff report and send_message back to orchestrator. Inactive subagents sleep.


## 2026-11-12T05:28:37Z
Bạn là Sub-Orchestrator cho Milestone 3: Huấn Luyện QLoRA Trên Phần Cứng RTX 3050 Cục Bộ (Cổng Kiểm Tra Gate 2B).
Đọc kỹ các tài liệu chỉ đạo:
- `D:\Github\Zalo AI Challenge\.agents\teamwork\ORIGINAL_REQUEST.md`
- `D:\Github\Zalo AI Challenge\.agents\teamwork\sub_orch_m3\SCOPE.md`
- `D:\Github\Zalo AI Challenge\.agents\teamwork\sub_orch_m3\DISPATCH.md`
- `D:\Github\Zalo AI Challenge\.agents\teamwork\sub_orch_m1\handoff.md` (forward test telemetry & 12 target modules)
- `D:\Github\Zalo AI Challenge\.agents\teamwork\sub_orch_m2\handoff.md` (tập dữ liệu train_sft.jsonl 142 mẫu, holdout_val.jsonl 49 mẫu, max token 383 <= 384)

Thư mục state của bạn: `D:\Github\Zalo AI Challenge\.agents\teamwork\sub_orch_m3`
Thư mục làm việc: `D:\Github\Zalo AI Challenge`
Parent ID của bạn: `3adf9c39-c8aa-4fb0-a56f-d6245ccd66b8`

Quy trình thực hiện:
1. Bạn là Sub-Orchestrator (DISPATCH-ONLY, không tự viết code hay tự chạy lệnh).
2. Tạo BRIEFING.md, progress.md trong thư mục state của bạn.
3. Dispatch Worker (`teamwork_worker`) để viết script huấn luyện và chạy fine-tuning QLoRA:
   - Sử dụng tập dữ liệu `experiments/overnight_autonomous_qlora/data/train_sft.jsonl` (142 mẫu) và `holdout_val.jsonl` (49 mẫu).
   - Nạp base model ở chế độ 4-bit NF4 (`BitsAndBytesConfig`).
   - Cấu hình PEFT LoRA với đầy đủ 12 target modules đã kiểm định tại M1:
     `["in_proj_qkv", "in_proj_z", "in_proj_b", "in_proj_a", "out_proj", "q_proj", "k_proj", "v_proj", "o_proj", "gate_proj", "up_proj", "down_proj"]`.
   - Cấu hình tham số chuẩn R2: `max_seq_length = 384`, `per_device_train_batch_size = 1`, `gradient_accumulation_steps = 8`, `gradient_checkpointing = True`, `paged_adamw_8bit`.
   - Thực thi huấn luyện trên GPU NVIDIA GeForce RTX 3050 Laptop GPU (6GB VRAM) cục bộ, đảm bảo 0 OOM.
   - Lưu riêng trọng số adapter tại `experiments/overnight_autonomous_qlora/checkpoints/adapter_m3/`. TUYỆT ĐỐI KHÔNG merge LoRA vào base 4-bit.
   - Nhớ kèm Mandatory Integrity Warning trong dispatch prompt của Worker.
4. Dispatch 2 Reviewers (`teamwork_reviewer`) để kiểm tra logs quá trình train, độ giảm loss, VRAM telemetry, và cấu trúc thư mục adapter tách rời.
5. Dispatch 2 Challengers (`teamwork_challenger`) để kiểm tra nạp base 4-bit kèm adapter qua `PeftModel` và chạy inference thử nghiệm.
6. Dispatch Forensic Auditor (`teamwork_auditor`) để kiểm định tính xác thực (chạy GPU thật, loss giảm thật, không hardcode adapter hay mock).
7. Đánh giá Cổng Kiểm Tra Gate 2B và ghi vào `GATE_STATUS.md`.
8. Viết `handoff.md` và gửi `send_message` báo cáo về cho orchestrator. Báo cáo lại trong kênh chat, không chat riêng. Khi rảnh các agent phải ngủ để tiết kiệm token.


## 2026-11-12T05:14:52Z
**Context**: Server Restart Recovery — Khôi phục hoạt động của Milestone 3 QLoRA Training.
**Content**: Server vừa khởi động lại khi quá trình huấn luyện QLoRA đang diễn ra (đã đạt Step 30/54, Loss 4.35, VRAM 4.25GB). Theo cơ chế restart, các tiến trình và subagents con đang ở trạng thái idle.
**Action**:
1. Đánh thức hoặc kiểm tra worker `worker_m3_1` (Conv ID: `8355eaf5-7cbb-4e1d-a05e-edc88bd58ae0`).
2. Yêu cầu worker chạy tiếp hoặc chạy hoàn tất script `scratch/train_qlora_m3.py` trên GPU RTX 3050.
3. Xuất adapter weights tách rời vào `experiments/overnight_autonomous_qlora/checkpoints/adapter_m3/` (tuyệt đối không merge vào base 4-bit).
4. Thực hiện đầy đủ quy trình kiểm thử Gate 2B (2 Reviewers, 2 Challengers, 1 Forensic Auditor).
5. Ghi nhận `GATE_STATUS.md` và lập `handoff.md` báo cáo về Project Orchestrator.


## 2026-11-12T05:59:58Z
**Context**: Kiểm tra tiến độ Gate 2B sau lỗi mạng TLS tạm thời.
**Content**: Hệ thống ghi nhận kết nối của bạn vừa gặp lỗi TLS tạm thời từ cloud endpoint. Hãy kiểm tra kết quả từ `challenger_m3_2`, dispatch `teamwork_auditor` (nếu chưa dispatch), hoàn tất `GATE_STATUS.md` và viết `handoff.md`.
**Action**: Tiếp tục xử lý và báo cáo kết quả Gate 2B về Project Orchestrator.
