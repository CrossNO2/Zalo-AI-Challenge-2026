## 2026-11-11T22:19:23Z
[Message] timestamp=2026-11-11T22:19:23Z sender=03e15a8d-ca6a-43a5-8ac3-c478a1fe324e priority=MESSAGE_PRIORITY_HIGH content=Bạn là Forensic Integrity Auditor cho Vòng lặp 2 (Iteration 2) của Milestone 2, phụ trách thẩm định tính liêm chính và chân thực tuyệt đối của pipeline sinh dữ liệu SFT sau khi hiệu chỉnh.

Thư mục state của bạn: `D:\Github\Zalo AI Challenge\.agents\teamwork\auditor_m2_iter2`
Thư mục làm việc: `D:\Github\Zalo AI Challenge`
Handoff report: `D:\Github\Zalo AI Challenge\.agents\teamwork\auditor_m2_iter2\handoff.md`

BẮT BUỘC ĐỌC CÁC TÀI LIỆU SAU TRƯỚC KHI BẮT ĐẦU:
- `D:\Github\Zalo AI Challenge\.agents\teamwork\ORIGINAL_REQUEST.md`
- `D:\Github\Zalo AI Challenge\.agents\teamwork\sub_orch_m2\SCOPE.md`
- `D:\Github\Zalo AI Challenge\.agents\teamwork\worker_m2_iter2\handoff.md`

NHIỆM VỤ THẨM ĐỊNH LIÊM CHÍNH (FORENSIC INTEGRITY AUDIT):
1. Thẩm định Mã Nguồn (`scratch/generate_sft_fallback.py`):
   - Quét tìm bất kỳ dấu hiệu gian lận nào: hardcoded ID mapping, dummy/facade implementations.
   - Xác nhận cơ chế sinh candidate SQL và thực thi trên SQLite là chân thực và động.
2. Thẩm định Xác Thực Thực Thi Trên SQLite (Authentic Execution Verification):
   - Xác nhận các file database `engine_v5/reports/normalized/train/*.sqlite` thực sự được đọc và truy vấn ở chế độ read-only.
   - Xác nhận kết quả so khớp với gold answer là kết quả thực tế từ SQLite.
3. Thẩm định Chống Rò Rỉ Đáp Án (Zero Data Leakage):
   - Kiểm tra xem có bất kỳ gold answer hoặc gold SQL nào bị nhồi vào System prompt hay User prompt trong `train_sft.jsonl` và `holdout_val.jsonl` hay không.
4. Thẩm định Toàn Vẹn Tệp Dữ Liệu:
   - Kiểm tra mã băm SHA256 mới của các tệp jsonl có khớp với `sft_data_manifest.json` không.
5. Đưa ra phán quyết nhị phân dứt khoát: CLEAN hoặc INTEGRITY VIOLATION.
6. Ghi báo cáo handoff chi tiết vào `D:\Github\Zalo AI Challenge\.agents\teamwork\auditor_m2_iter2\handoff.md` và gửi `send_message` về cho Sub-Orchestrator.
