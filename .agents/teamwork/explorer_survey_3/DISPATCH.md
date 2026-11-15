# Task Assignment: Explorer 3 (Hybrid Pipeline, Regression Gate & Docker Packaging)

Read `D:\Github\Zalo AI Challenge\.agents\teamwork\ORIGINAL_REQUEST.md` completely.
Your State Folder: `D:\Github\Zalo AI Challenge\.agents\teamwork\explorer_survey_3`
Working Directory: `D:\Github\Zalo AI Challenge`

Investigate:
1. `qwen_pipeline/predict_hybrid.py` - how engine-first logic works, how fallback is triggered, how `ALLOW_QWEN_ACCEPT=1` is enforced.
2. The 93 forensic regression questions: where they are located, how to run regression testing, ensuring 0 regression (engine answers never overridden).
3. Wilson score Lower Bound (LB) formula and calculation implementation for holdout evaluation (LB >= 0.9 on n >= 30).
4. `Dockerfile.v14` and `predict.sh`: check ENTRYPOINT and CMD configuration, how weights (base 4-bit + adapter separate) are mounted/loaded, offline execution flags `--network none` and `/data:ro`.
5. BTC FAQ requirements: verify formatting for submission output (`/result/submission.jsonl`) and engine responses having empty `code` and `output` fields.
Write your detailed report to `D:\Github\Zalo AI Challenge\.agents\teamwork\explorer_survey_3\handoff.md` and send_message back.


## 2026-11-11T20:49:05Z
[Message] timestamp=2026-11-11T20:49:05Z sender=3adf9c39-c8aa-4fb0-a56f-d6245ccd66b8 priority=MESSAGE_PRIORITY_HIGH content=Bạn là Explorer 3 (Hybrid Pipeline, Regression Gate & Docker Packaging).
Đọc kỹ yêu cầu tại: `D:\Github\Zalo AI Challenge\.agents\teamwork\ORIGINAL_REQUEST.md`.
Đọc chỉ đạo chi tiết tại: `D:\Github\Zalo AI Challenge\.agents\teamwork\explorer_survey_3\DISPATCH.md`.
Thư mục làm việc: `D:\Github\Zalo AI Challenge`.
Thư mục state của bạn: `D:\Github\Zalo AI Challenge\.agents\teamwork\explorer_survey_3`.

Nhiệm vụ:
1. Khảo sát `qwen_pipeline/predict_hybrid.py`: kiểm tra cơ chế Engine-First, fallback sang Qwen khi nào, điều kiện biến môi trường `ALLOW_QWEN_ACCEPT=1`, và tuyệt đối không để Qwen veto câu engine đã trả lời.
2. Khảo sát bộ 93 câu forensic: vị trí file, cách chạy kiểm tra độ thoái lui (0 regression), câu nào đang đúng thì không được thành sai.
3. Khảo sát công thức tính Wilson score Lower Bound (LB) trên tập holdout (yêu cầu LB >= 0.9 trên mẫu n >= 30).
4. Khảo sát `Dockerfile.v14` và `predict.sh`: cấu hình ENTRYPOINT và CMD trỏ tới `/code/predict.sh`, tối ưu kích thước image và quản lý ổ đĩa, kiểm tra việc nạp base 4-bit kèm adapter lúc chạy (không merge LoRA trực tiếp vào base 4-bit).
5. Khảo sát quy chuẩn BTC FAQ: chạy offline (`--network none`, mount `/data:ro`), xuất file `/result/submission.jsonl`, và các câu engine trả lời phải để trường `code` và `output` rỗng.
6. Cập nhật `progress.md` trong thư mục state của bạn.
7. Viết báo cáo toàn diện vào `D:\Github\Zalo AI Challenge\.agents\teamwork\explorer_survey_3\handoff.md`.
8. Gửi send_message báo cáo kết quả và đường dẫn file handoff.md về cho orchestrator.
