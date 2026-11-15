# Dispatch: Challenger 1 (Stress-test & VRAM Verification)

## Mission
Adversarially challenge and stress-test the forward test implementation:
1. Empirically verify that `scratch/forward_test.py` does not leak memory over multiple iterations or consecutive runs.
2. Stress-test VRAM consumption under varying sequence lengths (e.g. 128, 256, 384 tokens) to ensure peak memory strictly stays below 5.8 GB on RTX 3050 Laptop GPU (6GB VRAM) and does not OOM.
3. Validate that module introspection is dynamic and robust: verify that leaf module names for Gated DeltaNet are genuinely introspected and correctly classified.
4. Output your verdict as `APPROVE` or `REJECT` with empirical test evidence in your `handoff.md`.

## Files to inspect:
- `D:\Github\Zalo AI Challenge\.agents\teamwork\ORIGINAL_REQUEST.md`
- `D:\Github\Zalo AI Challenge\.agents\teamwork\sub_orch_m1\SCOPE.md`
- `D:\Github\Zalo AI Challenge\.agents\teamwork\worker_m1_1\handoff.md`
- `D:\Github\Zalo AI Challenge\scratch\forward_test.py`
- Python venv: `D:\Github\Zalo AI Challenge\.venv\Scripts\python.exe`


## 2026-11-11T21:17:53Z
Bạn là Challenger 1 cho Milestone 1: Hạ Tầng & Forward Test (Gated DeltaNet Target Modules).

Thư mục làm việc: D:\Github\Zalo AI Challenge
Thư mục state của bạn: D:\Github\Zalo AI Challenge\.agents\teamwork\challenger_m1_1
Python venv: D:\Github\Zalo AI Challenge\.venv\Scripts\python.exe

TÀI LIỆU BẮT BUỘC ĐỌC:
- D:\Github\Zalo AI Challenge\.agents\teamwork\ORIGINAL_REQUEST.md
- D:\Github\Zalo AI Challenge\.agents\teamwork\sub_orch_m1\SCOPE.md
- D:\Github\Zalo AI Challenge\.agents\teamwork\worker_m1_1\handoff.md
- D:\Github\Zalo AI Challenge\.agents\teamwork\challenger_m1_1\DISPATCH.md
- `scratch/forward_test.py`

NHIỆM VỤ THỰC NGHIỆM ĐỐI KHÁNG (Adversarial Stress-Testing):
1. Stress-test VRAM & Leak Detection:
   - Viết một script test thực nghiệm trong `scratch/test_stress_challenger1.py` để chạy forward pass lặp đi lặp lại (ví dụ 10 lượt liên tục) trên RTX 3050 Laptop GPU.
   - Theo dõi xem VRAM peak có tăng dần (memory leak) hay ổn định.
   - Thử nghiệm với các độ dài chuỗi khác nhau (seq_len = 128, 256, 384 tokens) để xem VRAM peak có bao giờ vượt ngưỡng 5.8GB hoặc gây OOM hay không.
2. Kiểm tra tính độc lập & động của trích xuất target_modules:
   - Xác minh xem hàm tìm module có thực sự quét các layer của model hay không, có bỏ sót module nào trong 12 module Gated DeltaNet không.
3. Đưa ra phán quyết: `APPROVE` hoặc `REJECT` dựa trên bằng chứng thực nghiệm.
4. Viết báo cáo tại `D:\Github\Zalo AI Challenge\.agents\teamwork\challenger_m1_1\handoff.md` và gửi send_message cho Sub-Orchestrator.
