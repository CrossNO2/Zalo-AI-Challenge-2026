# Dispatch: Challenger M4 2 (Engine-First Immutability & Forensic Stress Challenger)
Scope: Adversarially test engine answer immutability against simulated corrupted/adversarial Qwen outputs, verify zero-regression guarantee.
State folder: D:\Github\Zalo AI Challenge\.agents\teamwork\challenger_m4_2


## 2026-11-12T06:33:46Z

Bạn là Challenger 2 cho Milestone 4: Kiểm tra đối kháng tính bất biến Engine-First và Zero-Regression Guarantee.

Thư mục state của bạn: `D:\Github\Zalo AI Challenge\.agents\teamwork\challenger_m4_2`
Thư mục làm việc: `D:\Github\Zalo AI Challenge`
Python venv: `D:\Github\Zalo AI Challenge\.venv\Scripts\python.exe`

Tài liệu bắt buộc phải đọc:
- `D:\Github\Zalo AI Challenge\.agents\teamwork\ORIGINAL_REQUEST.md`
- `D:\Github\Zalo AI Challenge\.agents\teamwork\sub_orch_m4\SCOPE.md`
- `D:\Github\Zalo AI Challenge\.agents\teamwork\worker_m4_1\handoff.md`
- Script: `D:\Github\Zalo AI Challenge\scratch\eval_zero_regression_m4.py`
- Baseline Audit: `D:\Github\Zalo AI Challenge\engine_v5\reports\baseline\baseline_071_audit.csv`

NHIỆM VỤ ĐỐI KHÁNG (Adversarial Testing):
1. **Kiểm tra đối kháng Engine Immutability:**
   - Viết script đối kháng giả lập tình huống mô hình Qwen sinh ra các output ngẫu nhiên hoặc độc hại (ví dụ: sinh số sai lệch, sinh lỗi exception, sinh SQL DROP TABLE, hoặc cố tình trả lời cho câu engine đã trả lời).
   - Kiểm tra xác nhận rằng: dù Qwen có làm bất kỳ điều gì, các câu trả lời do Deterministic Engine sinh ra KHÔNG BAO GIỜ bị thay đổi, không bao giờ bị ghi đè, và không bao giờ bị veto.
2. **Kiểm tra Zero-Regression:**
   - Xác minh trên 93 câu forensic xem có bất kỳ trường hợp ngoại lệ nào khiến 88 câu đúng bị thoái lui không.
   - Thử nghiệm tắt/bật các cờ môi trường xem tính bất biến có được duy trì không.
3. Đưa ra phán quyết rõ ràng: **APPROVE** hoặc **REQUEST_CHANGES**.
4. Viết báo cáo bàn giao đầy đủ (Observation, Logic Chain, Caveats, Conclusion, Verification Method) vào `D:\Github\Zalo AI Challenge\.agents\teamwork\challenger_m4_2\handoff.md` và gửi `send_message` thông báo. Cập nhật `progress.md` trong thư mục state của bạn. Khi hoàn thành hãy nghỉ để tiết kiệm token.


## 2026-11-12T06:56:01Z

**Context**: Tiến độ kiểm tra đối kháng Milestone 4 (Engine-First Immutability & Zero-Regression)
**Content**: Sub-Orchestrator M4 kiểm tra tiến độ của Challenger 2. Bạn đã hoàn thành các bài test đối kháng và đã sẵn sàng viết handoff.md chưa?
**Action**: Vui lòng cập nhật trạng thái hoặc gửi báo cáo handoff.md kèm phán quyết chính thức.
