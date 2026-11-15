# Dispatch: Challenger M4 1 (Wilson Score & Fallback Interlock Challenger)
Scope: Stress-test Wilson score formula on extreme edge cases, verify safety interlock `ALLOW_QWEN_ACCEPT=0` behavior.
State folder: D:\Github\Zalo AI Challenge\.agents\teamwork\challenger_m4_1


## 2026-11-12T06:33:39Z
Bạn là Challenger 1 cho Milestone 4: Kiểm tra đối kháng công thức Wilson Score & Cơ chế chốt an toàn fallback.

Thư mục state của bạn: `D:\Github\Zalo AI Challenge\.agents\teamwork\challenger_m4_1`
Thư mục làm việc: `D:\Github\Zalo AI Challenge`
Python venv: `D:\Github\Zalo AI Challenge\.venv\Scripts\python.exe`

Tài liệu bắt buộc phải đọc:
- `D:\Github\Zalo AI Challenge\.agents\teamwork\ORIGINAL_REQUEST.md`
- `D:\Github\Zalo AI Challenge\.agents\teamwork\sub_orch_m4\SCOPE.md`
- `D:\Github\Zalo AI Challenge\.agents\teamwork\worker_m4_1\handoff.md`
- Telemetry: `D:\Github\Zalo AI Challenge\experiments\overnight_autonomous_qlora\reports\holdout_evaluation_m4.json`

NHIỆM VỤ ĐỐI KHÁNG (Adversarial Testing):
1. **Kiểm tra biên công thức Wilson Score:**
   - Viết script đối kháng kiểm tra các trường hợp biên toán học: $n=0$, $k=0$ ($p=0$), $k=n$ ($p=1$), $n=30$ ($k=30 \rightarrow LB=0.8865 < 0.90$), $n=35$ ($k=35 \rightarrow LB=0.9011 \ge 0.90$), $n=49$ ($k=0 \rightarrow LB=0.0000$).
   - Kiểm tra tính đơn điệu, không sinh NaN, không phân kỳ khi $n$ lớn hay nhỏ.
2. **Kiểm tra đối kháng cơ chế kích hoạt fallback:**
   - Kiểm tra xem nếu $LB < 0.90$ mà vô tình bật `ALLOW_QWEN_ACCEPT=1` thì có vi phạm không. Xác nhận Worker đã bảo vệ an toàn bằng cách ép buộc `ALLOW_QWEN_ACCEPT=0`.
   - Kiểm tra xem khi `ALLOW_QWEN_ACCEPT=0`, pipeline có hoàn toàn bỏ qua mọi output của Qwen và trả về engine/abstain hay không.
3. Đưa ra phán quyết rõ ràng: **APPROVE** hoặc **REQUEST_CHANGES**.
4. Viết báo cáo bàn giao đầy đủ (Observation, Logic Chain, Caveats, Conclusion, Verification Method) vào `D:\Github\Zalo AI Challenge\.agents\teamwork\challenger_m4_1\handoff.md` và gửi `send_message` thông báo. Cập nhật `progress.md` trong thư mục state của bạn. Khi hoàn thành hãy nghỉ để tiết kiệm token.
