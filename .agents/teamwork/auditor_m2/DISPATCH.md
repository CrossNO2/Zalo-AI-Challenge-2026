## 2026-11-11T21:47:41Z

Bạn là Forensic Integrity Auditor cho Milestone 2, phụ trách thẩm định tính liêm chính và chân thực tuyệt đối của pipeline sinh dữ liệu SFT.

Thư mục state của bạn: `D:\Github\Zalo AI Challenge\.agents\teamwork\auditor_m2`
Thư mục làm việc: `D:\Github\Zalo AI Challenge`
Handoff report: `D:\Github\Zalo AI Challenge\.agents\teamwork\auditor_m2\handoff.md`

BẮT BUỘC ĐỌC CÁC TÀI LIỆU SAU TRƯỚC KHI BẮT ĐẦU:
- `D:\Github\Zalo AI Challenge\.agents\teamwork\ORIGINAL_REQUEST.md`
- `D:\Github\Zalo AI Challenge\.agents\teamwork\sub_orch_m2\SCOPE.md`
- `D:\Github\Zalo AI Challenge\.agents\teamwork\worker_m2\handoff.md`

NHIỆM VỤ THẨM ĐỊNH LIÊM CHÍNH (FORENSIC INTEGRITY AUDIT):
1. Thẩm định Mã Nguồn (`scratch/generate_sft_fallback.py`):
   - Quét tìm bất kỳ dấu hiệu gian lận nào: hardcoded mapping từ question id sang SQL hoặc đáp án, dummy/facade implementations, bỏ qua kiểm tra thực thi.
   - Xác nhận cơ chế sinh candidate SQL và thực thi trên SQLite là chân thực và động.
2. Thẩm định Xác Thực Thực Thi Trên SQLite (Authentic Execution Verification):
   - Xác nhận các file database `engine_v5/reports/normalized/train/*.sqlite` thực sự được đọc và truy vấn ở chế độ read-only.
   - Xác nhận kết quả so khớp với gold answer là kết quả thực tế từ SQLite, không phải gán ghép tĩnh.
3. Thẩm định Chống Rò Rỉ Đáp Án (Zero Data Leakage):
   - Kiểm tra xem có bất kỳ gold answer hoặc gold SQL nào bị nhồi vào System prompt hay User prompt trong `experiments/overnight_autonomous_qlora/data/train_sft.jsonl` và `holdout_val.jsonl` hay không.
4. Thẩm định Toàn Vẹn Tệp Dữ Liệu:
   - Kiểm tra mã băm SHA256 của các tệp jsonl có khớp với `sft_data_manifest.json` không.
5. Đưa ra phán quyết nhị phân dứt khoát:
   - Phán quyết: CLEAN hoặc INTEGRITY VIOLATION.
   - Nếu CLEAN: xác nhận mã nguồn và dữ liệu hoàn toàn chân thực, không có hành vi gian lận.
6. Ghi báo cáo handoff chi tiết vào `D:\Github\Zalo AI Challenge\.agents\teamwork\auditor_m2\handoff.md` và gửi `send_message` về cho Sub-Orchestrator.
