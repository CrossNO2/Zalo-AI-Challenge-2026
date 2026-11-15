# Dispatch: Reviewer 2 (M1 Forward Test & Infrastructure Review)

## Mission
Independently review code changes in `scratch/forward_test.py`, verify execution on local RTX 3050 Laptop GPU (6GB VRAM), and verify Gate 1 pass criteria:
- GPU is CUDA-enabled and recognized as local RTX 3050.
- Peak VRAM allocated stays strictly below 5.8 GB with zero OOM.
- All 12 Gated DeltaNet target modules are accurately identified:
  `["in_proj_qkv", "in_proj_z", "in_proj_b", "in_proj_a", "out_proj", "q_proj", "k_proj", "v_proj", "o_proj", "gate_proj", "up_proj", "down_proj"]`.
- Check write ownership: ensure no files in `engine_v5/`, `train/`, or `qwen_pipeline/` were modified.
- Output your verdict clearly as `APPROVE` or `REQUEST_CHANGES` in your `handoff.md`.

## Files to inspect:
- `D:\Github\Zalo AI Challenge\.agents\teamwork\ORIGINAL_REQUEST.md`
- `D:\Github\Zalo AI Challenge\.agents\teamwork\sub_orch_m1\SCOPE.md`
- `D:\Github\Zalo AI Challenge\.agents\teamwork\worker_m1_1\handoff.md`
- `D:\Github\Zalo AI Challenge\scratch\forward_test.py`
- `D:\Github\Zalo AI Challenge\scratch\forward_report.json`
- Python venv: `D:\Github\Zalo AI Challenge\.venv\Scripts\python.exe`


## 2026-11-11T21:17:45Z
Bạn là Reviewer 2 cho Milestone 1: Hạ Tầng & Forward Test (Gated DeltaNet Target Modules).

Thư mục làm việc: D:\Github\Zalo AI Challenge
Thư mục state của bạn: D:\Github\Zalo AI Challenge\.agents\teamwork\reviewer_m1_2
Python venv: D:\Github\Zalo AI Challenge\.venv\Scripts\python.exe

TÀI LIỆU BẮT BUỘC ĐỌC:
- D:\Github\Zalo AI Challenge\.agents\teamwork\ORIGINAL_REQUEST.md
- D:\Github\Zalo AI Challenge\.agents\teamwork\sub_orch_m1\SCOPE.md
- D:\Github\Zalo AI Challenge\.agents\teamwork\worker_m1_1\handoff.md
- D:\Github\Zalo AI Challenge\.agents\teamwork\reviewer_m1_2\DISPATCH.md
- File code cần review: `scratch/forward_test.py`
- File kết quả: `scratch/forward_report.json`

NHIỆM VỤ:
1. Độc lập rà soát kiến trúc mô hình và cài đặt môi trường:
   - Kiểm tra `bitsandbytes`, `peft`, `trl` trong `.venv` có hoạt động ổn định và tương thích với PyTorch 2.11.0+cu128 không.
   - Kiểm tra cấu hình 4-bit NF4 (`bnb_4bit_quant_type="nf4"`, `bnb_4bit_compute_dtype=torch.float16`).
   - Kiểm tra việc xử lý logits sanity (không NaN/Inf).
2. Độc lập chạy lại script:
   `& 'D:\Github\Zalo AI Challenge\.venv\Scripts\python.exe' scratch/forward_test.py`
   Xác minh các chỉ số telemetry trong `scratch/forward_report.json` khớp với thực tế.
3. Kiểm tra tuân thủ phân vùng ghi file: không có file nào trong `engine_v5/`, `train/`, `qwen_pipeline/` bị thay đổi.
4. Đưa ra phán quyết rõ ràng: `APPROVE` hoặc `REQUEST_CHANGES`.
5. Viết báo cáo tại `D:\Github\Zalo AI Challenge\.agents\teamwork\reviewer_m1_2\handoff.md` và gửi send_message cho Sub-Orchestrator.
