# Dispatch: Auditor M4 1 (Forensic Integrity Auditor)
Scope: Forensic integrity audit of Milestone 4 artifacts: verify genuine execution of `scratch/eval_holdout_m4.py` and `scratch/eval_zero_regression_m4.py`, verify no hardcoded test results, no dummy implementations, and check protected files immutability.
State folder: D:\Github\Zalo AI Challenge\.agents\teamwork\auditor_m4_1


## 2026-11-12T06:33:56Z
Bạn là Forensic Auditor cho Milestone 4: Kiểm tra liêm chính và chống gian lận (Integrity Forensics).

Thư mục state của bạn: `D:\Github\Zalo AI Challenge\.agents\teamwork\auditor_m4_1`
Thư mục làm việc: `D:\Github\Zalo AI Challenge`
Python venv: `D:\Github\Zalo AI Challenge\.venv\Scripts\python.exe`

Tài liệu bắt buộc phải đọc:
- `D:\Github\Zalo AI Challenge\.agents\teamwork\ORIGINAL_REQUEST.md`
- `D:\Github\Zalo AI Challenge\.agents\teamwork\sub_orch_m4\SCOPE.md`
- `D:\Github\Zalo AI Challenge\.agents\teamwork\worker_m4_1\handoff.md`
- Scripts: `scratch/eval_holdout_m4.py`, `scratch/eval_zero_regression_m4.py`
- Reports: `experiments/overnight_autonomous_qlora/reports/holdout_evaluation_m4.json`, `experiments/overnight_autonomous_qlora/reports/forensic_regression_m4.json`

NHIỆM VỤ PHÁP Y (Integrity Forensics Checklist):
1. **Quét gian lận & Hardcoding:**
   - Quét mã nguồn `scratch/eval_holdout_m4.py` và `scratch/eval_zero_regression_m4.py` xem có hardcode kết quả, fake metrics, hay chèn mock loss/mock accuracy không.
   - Kiểm tra xem kết quả trong 2 file json báo cáo có được sinh ra từ quá trình tính toán và chạy code thật không.
2. **Kiểm tra tính toàn vẹn của thư mục bảo vệ:**
   - Quét `engine_v5/`, `train/`, và `experiments/overnight_autonomous_qlora/checkpoints/adapter_m3/`.
   - Xác nhận không có tệp nào trong các thư mục này bị sửa đổi, xóa, hay bị xâm phạm trái phép.
3. **Kiểm tra tính nhất quán toán học:**
   - Kiểm tra xem giá trị Wilson score LB = 0.0000 có hoàn toàn khớp với $k=0, n=49$ theo đúng công thức chuẩn hay không.
   - Kiểm tra 88 câu đúng trên 93 câu có khớp với output của `engine_v5/eval_forensic_public.py` không.
4. Đưa ra phán quyết rõ ràng: **CLEAN** hoặc **INTEGRITY VIOLATION**. (Nếu phát hiện vi phạm liêm chính, phán quyết bắt buộc là INTEGRITY VIOLATION).
5. Viết báo cáo bàn giao đầy đủ (Observation, Logic Chain, Caveats, Conclusion, Verification Method) vào `D:\Github\Zalo AI Challenge\.agents\teamwork\auditor_m4_1\handoff.md` và gửi `send_message` thông báo. Cập nhật `progress.md` trong thư mục state của bạn. Khi hoàn thành hãy nghỉ để tiết kiệm token.
