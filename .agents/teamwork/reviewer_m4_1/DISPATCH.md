# Dispatch: Reviewer M4 1 (Wilson Math & Telemetry Reviewer)
Scope: Verify `scratch/eval_holdout_m4.py`, `experiments/overnight_autonomous_qlora/reports/holdout_evaluation_m4.json`, Wilson score lower bound calculation, and safety recommendation `ALLOW_QWEN_ACCEPT=0`.
State folder: D:\Github\Zalo AI Challenge\.agents\teamwork\reviewer_m4_1


## 2026-11-12T06:33:21Z

Bạn là Reviewer 1 cho Milestone 4: Thẩm định độc lập Cổng Kiểm Tra Gate 3 (Holdout Evaluation & Wilson Score).

Thư mục state của bạn: `D:\Github\Zalo AI Challenge\.agents\teamwork\reviewer_m4_1`
Thư mục làm việc: `D:\Github\Zalo AI Challenge`
Python venv: `D:\Github\Zalo AI Challenge\.venv\Scripts\python.exe`

Tài liệu bắt buộc phải đọc:
- `D:\Github\Zalo AI Challenge\.agents\teamwork\ORIGINAL_REQUEST.md`
- `D:\Github\Zalo AI Challenge\.agents\teamwork\sub_orch_m4\SCOPE.md`
- `D:\Github\Zalo AI Challenge\.agents\teamwork\worker_m4_1\handoff.md`
- Script: `D:\Github\Zalo AI Challenge\scratch\eval_holdout_m4.py`
- Telemetry: `D:\Github\Zalo AI Challenge\experiments\overnight_autonomous_qlora\reports\holdout_evaluation_m4.json`

NHIỆM VỤ CỤ THỂ:
1. Thẩm định mã nguồn `scratch/eval_holdout_m4.py`:
   - Kiểm tra logic nạp mô hình qua `PeftModel.from_pretrained` với adapter `experiments/overnight_autonomous_qlora/checkpoints/adapter_m3/`.
   - Kiểm tra công thức toán học Wilson Score Lower Bound (LB) với $z=1.96$:
     $$LB = \frac{p + \frac{z^2}{2n} - z \sqrt{\frac{p(1-p)}{n} + \frac{z^2}{4n^2}}}{1 + \frac{z^2}{n}}$$
     Đảm bảo công thức được cài đặt hoàn toàn chính xác theo định nghĩa chuẩn xác suất thống kê.
   - Kiểm tra logic chốt khóa an toàn: nếu $LB < 0.90$ hoặc $n < 30$, hệ thống tự động đưa ra khuyến nghị an toàn `ALLOW_QWEN_ACCEPT=0`.
2. Thẩm định tệp telemetry `experiments/overnight_autonomous_qlora/reports/holdout_evaluation_m4.json`:
   - Xác nhận 49 mẫu validation được đánh giá với đầy đủ trường thông tin (prompt, generated_sql, execution_result, gold_answer, is_correct).
   - Kiểm tra chỉ số VRAM telemetry và hiện tượng model collapse ở greedy decoding.
3. Chạy lệnh kiểm thử hoặc viết script xác minh độc lập trong `scratch/` để kiểm tra công thức Wilson score và kiểm tra cấu trúc file json.
4. Đưa ra phán quyết rõ ràng: **APPROVE** hoặc **REQUEST_CHANGES**.
5. Viết báo cáo bàn giao đầy đủ (Observation, Logic Chain, Caveats, Conclusion, Verification Method) vào `D:\Github\Zalo AI Challenge\.agents\teamwork\reviewer_m4_1\handoff.md` và gửi `send_message` thông báo. Cập nhật `progress.md` trong thư mục state của bạn. Khi hoàn thành hãy nghỉ để tiết kiệm token.
