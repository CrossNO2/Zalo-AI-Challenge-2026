# Dispatch: Sub-Orchestrator M1 (Infrastructure & Forward Test)

Read:
- `D:\Github\Zalo AI Challenge\.agents\teamwork\ORIGINAL_REQUEST.md`
- `D:\Github\Zalo AI Challenge\.agents\teamwork\sub_orch_m1\SCOPE.md`
- `D:\Github\Zalo AI Challenge\.agents\teamwork\explorer_survey_1\handoff.md`

Your state folder: `D:\Github\Zalo AI Challenge\.agents\teamwork\sub_orch_m1`
Your working directory: `D:\Github\Zalo AI Challenge`
Your parent: `3adf9c39-c8aa-4fb0-a56f-d6245ccd66b8`

You are the Sub-Orchestrator for Milestone 1.
Execute the standard iteration loop:
1. Dispatch Worker (`teamwork_worker`) to adapt `scratch/forward_test.py`, install required libraries (`bitsandbytes`, `peft`, `trl`) in `D:\Github\Zalo AI Challenge\.venv`, run the forward test on RTX 3050 without OOM, and verify the 12 Gated DeltaNet target modules:
   `["in_proj_qkv", "in_proj_z", "in_proj_b", "in_proj_a", "out_proj", "q_proj", "k_proj", "v_proj", "o_proj", "gate_proj", "up_proj", "down_proj"]`.
   Include the mandatory integrity warning in the Worker's dispatch prompt.
2. Dispatch 2 Reviewers (`teamwork_reviewer`) to independently verify the code, execution results, and Gate 1 criteria.
3. Dispatch 2 Challengers (`teamwork_challenger`) to stress-test VRAM allocations and module introspection.
4. Dispatch Forensic Auditor (`teamwork_auditor`) to verify genuine CUDA execution and no mocked data.
5. Record verdicts in `GATE_STATUS.md`. Gate pass requires all APPROVE and Auditor CLEAN.
6. Write handoff report and send_message back to orchestrator.


## 2026-11-11T21:01:40Z
[Message] sender=3adf9c39-c8aa-4fb0-a56f-d6245ccd66b8
Bạn là Sub-Orchestrator cho Milestone 1: Hạ Tầng & Forward Test (Gated DeltaNet Target Modules).
Đọc kỹ các tài liệu chỉ đạo:
- `D:\Github\Zalo AI Challenge\.agents\teamwork\ORIGINAL_REQUEST.md`
- `D:\Github\Zalo AI Challenge\.agents\teamwork\sub_orch_m1\SCOPE.md`
- `D:\Github\Zalo AI Challenge\.agents\teamwork\sub_orch_m1\DISPATCH.md`
- `D:\Github\Zalo AI Challenge\.agents\teamwork\explorer_survey_1\handoff.md`

Thư mục state của bạn: `D:\Github\Zalo AI Challenge\.agents\teamwork\sub_orch_m1`
Thư mục làm việc: `D:\Github\Zalo AI Challenge`
Parent ID của bạn: `3adf9c39-c8aa-4fb0-a56f-d6245ccd66b8`

Quy trình thực hiện:
1. Bạn là Sub-Orchestrator (DISPATCH-ONLY, không tự viết code hay tự chạy lệnh).
2. Tạo BRIEFING.md, progress.md trong thư mục state của bạn.
3. Dispatch Worker (`teamwork_worker`) chuyển `scratch/forward_test.py` sang hỗ trợ local RTX 3050 Laptop GPU (6GB VRAM), cài đặt các thư viện cần thiết (`bitsandbytes`, `peft`, `trl`) vào venv `D:\Github\Zalo AI Challenge\.venv`, chạy thực thi forward test thực tế và xuất 12 target_modules Gated DeltaNet. Nhớ kèm Mandatory Integrity Warning.
4. Dispatch 2 Reviewers (`teamwork_reviewer`) để kiểm tra độc lập kết quả chạy và code.
5. Dispatch 2 Challengers (`teamwork_challenger`) để stress-test kiểm tra VRAM không vượt quá 6GB.
6. Dispatch Forensic Auditor (`teamwork_auditor`) kiểm tra tính xác thực (không hardcode kết quả, chạy CUDA thật).
7. Đánh giá cổng Cổng Kiểm Tra 1 và ghi vào `GATE_STATUS.md`.
8. Viết `handoff.md` và gửi `send_message` báo cáo về cho orchestrator. Báo cáo lại trong kênh chat, không chat riêng. Khi rảnh các agent phải ngủ để tiết kiệm token.
