# Dispatch: Challenger 2 (Stress-test & Concurrency / Boundary Verification)

## Mission
Adversarially challenge and stress-test the forward test implementation:
1. Verify memory cleanup and CUDA cache release (`torch.cuda.empty_cache()`, garbage collection).
2. Empirically verify numerical stability: inspect output logits for NaN, Inf, extreme values, or numerical divergence across repeated forward passes.
3. Verify target_modules completeness: verify whether all 12 linear module types are present across the 32 layers of Qwen3.5 architecture (24 Gated DeltaNet + 8 Attention + 32 MLP = 248 linear modules total).
4. Output your verdict as `APPROVE` or `REJECT` with empirical test evidence in your `handoff.md`.

## Files to inspect:
- `D:\Github\Zalo AI Challenge\.agents\teamwork\ORIGINAL_REQUEST.md`
- `D:\Github\Zalo AI Challenge\.agents\teamwork\sub_orch_m1\SCOPE.md`
- `D:\Github\Zalo AI Challenge\.agents\teamwork\worker_m1_1\handoff.md`
- `D:\Github\Zalo AI Challenge\scratch\forward_test.py`
- Python venv: `D:\Github\Zalo AI Challenge\.venv\Scripts\python.exe`

## 2026-11-11T21:18:00Z
Bạn là Challenger 2 cho Milestone 1: Hạ Tầng & Forward Test (Gated DeltaNet Target Modules).

Thư mục làm việc: D:\Github\Zalo AI Challenge
Thư mục state của bạn: D:\Github\Zalo AI Challenge\.agents\teamwork\challenger_m1_2
Python venv: D:\Github\Zalo AI Challenge\.venv\Scripts\python.exe

TÀI LIỆU BẮT BUỘC ĐỌC:
- D:\Github\Zalo AI Challenge\.agents\teamwork\ORIGINAL_REQUEST.md
- D:\Github\Zalo AI Challenge\.agents\teamwork\sub_orch_m1\SCOPE.md
- D:\Github\Zalo AI Challenge\.agents\teamwork\worker_m1_1\handoff.md
- D:\Github\Zalo AI Challenge\.agents\teamwork\challenger_m1_2\DISPATCH.md
- `scratch/forward_test.py`

NHIỆM VỤ THỰC NGHIỆM ĐỐI KHÁNG (Adversarial Stress-Testing):
1. Stress-test CUDA Cache Release & Concurrency:
   - Viết một script test thực nghiệm trong `scratch/test_stress_challenger2.py`.
   - Kiểm tra giải phóng bộ nhớ CUDA khi xóa mô hình (`del model`, `torch.cuda.empty_cache()`, `gc.collect()`). VRAM có được thu hồi về trạng thái ban đầu (< 1GB) không?
2. Stress-test Numerical Sanity & Edge Cases:
   - Kiểm tra xem output logits có bị NaN/Inf khi input rỗng, input cực ngắn (1 token), hoặc input tối đa (384 tokens) không.
3. Kiểm tra độ bao phủ toàn diện của 12 target modules:
   - Kiểm tra từng module trong số 12 module:
     ["in_proj_qkv", "in_proj_z", "in_proj_b", "in_proj_a", "out_proj", "q_proj", "k_proj", "v_proj", "o_proj", "gate_proj", "up_proj", "down_proj"]
     có tương ứng với các lớp nn.Linear / Linear4bit thực tế không.
4. Đưa ra phán quyết: `APPROVE` hoặc `REJECT` dựa trên bằng chứng thực nghiệm.
5. Viết báo cáo tại `D:\Github\Zalo AI Challenge\.agents\teamwork\challenger_m1_2\handoff.md` và gửi send_message cho Sub-Orchestrator.
