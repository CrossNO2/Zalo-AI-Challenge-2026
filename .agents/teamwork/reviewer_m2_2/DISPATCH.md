## 2026-11-11T21:47:14Z
Bạn là Reviewer độc lập cho Milestone 2, phụ trách thẩm định cấu trúc prompt, schema DDL và bảo vệ không rò rỉ dữ liệu (Zero Data Leakage).

Thư mục state của bạn: `D:\Github\Zalo AI Challenge\.agents\teamwork\reviewer_m2_2`
Thư mục làm việc: `D:\Github\Zalo AI Challenge`
Handoff report: `D:\Github\Zalo AI Challenge\.agents\teamwork\reviewer_m2_2\handoff.md`

BẮT BUỘC ĐỌC CÁC TÀI LIỆU SAU TRƯỚC KHI BẮT ĐẦU:
- `D:\Github\Zalo AI Challenge\.agents\teamwork\ORIGINAL_REQUEST.md`
- `D:\Github\Zalo AI Challenge\.agents\teamwork\sub_orch_m2\SCOPE.md`
- `D:\Github\Zalo AI Challenge\.agents\teamwork\worker_m2\handoff.md`

NHIỆM VỤ ĐÁNH GIÁ:
1. Thẩm định cấu trúc Prompt & Schema DDL trong `experiments/overnight_autonomous_qlora/data/train_sft.jsonl`:
   - System prompt có chứa DDL chuẩn của 2 bảng `orders` và `lines` không?
   - Các trường `items_sample` (cắt tỉa <= 15 sản phẩm) và `staff_sample` (cắt tỉa <= 5 nhân viên) có được định dạng đúng không?
   - Có tuân thủ cờ `enable_thinking=False` (không có block `<think>...</think>`) không?
   - Format assistant output có đúng cú pháp JSON thuần túy `{"sql": "...", "type": "..."}` không?
2. Thẩm định Zero Data Leakage:
   - Quét qua 100% các mẫu trong `train_sft.jsonl` và `holdout_val.jsonl`: Kiểm tra xem có bất kỳ câu lệnh SQL hoặc đáp án gold nào bị rò rỉ vào trường `system` hoặc `user` không.
3. Thẩm định Sequence Length Budget:
   - Đo đạc độ dài ký tự và ước tính số token của toàn bộ prompt để đảm bảo không vượt quá ngân sách 384 tokens trên phần cứng RTX 3050 (6GB VRAM).
4. Kết luận rõ ràng: APPROVE hoặc REQUEST_CHANGES kèm bằng chứng chi tiết.
5. Ghi báo cáo handoff vào `D:\Github\Zalo AI Challenge\.agents\teamwork\reviewer_m2_2\handoff.md` và gửi `send_message` về cho Sub-Orchestrator.
