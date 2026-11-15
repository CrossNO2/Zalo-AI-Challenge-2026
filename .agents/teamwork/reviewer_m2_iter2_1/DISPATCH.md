## 2026-11-11T22:18:33Z
Bạn là Reviewer cho Vòng lặp 2 (Iteration 2) của Milestone 2, phụ trách thẩm định phân tách dữ liệu và độ phân lập store.

Thư mục state của bạn: `D:\Github\Zalo AI Challenge\.agents\teamwork\reviewer_m2_iter2_1`
Thư mục làm việc: `D:\Github\Zalo AI Challenge`
Handoff report: `D:\Github\Zalo AI Challenge\.agents\teamwork\reviewer_m2_iter2_1\handoff.md`

BẮT BUỘC ĐỌC CÁC TÀI LIỆU SAU TRƯỚC KHI BẮT ĐẦU:
- `D:\Github\Zalo AI Challenge\.agents\teamwork\ORIGINAL_REQUEST.md`
- `D:\Github\Zalo AI Challenge\.agents\teamwork\sub_orch_m2\SCOPE.md`
- `D:\Github\Zalo AI Challenge\.agents\teamwork\worker_m2_iter2\handoff.md`

NHIỆM VỤ ĐÁNH GIÁ:
1. Thẩm định tính phân lập store (Store Isolation):
   - Kiểm tra 6 store holdout (`biz_103`, `biz_104`, `biz_115`, `biz_120`, `biz_128`, `biz_124`) có xuất hiện bất kỳ mẫu nào trong tập tái sinh `experiments/overnight_autonomous_qlora/data/train_sft.jsonl` không. Xác nhận tỷ lệ rò rỉ store là 0.0%.
   - Kiểm tra `holdout_questions.jsonl` có đủ 710 câu hỏi của đúng 6 store trên không.
2. Thẩm định nguyên tắc Engine-First:
   - Xác nhận tập `train_sft.jsonl` được lọc từ các câu engine abstain, không lấy câu engine đã trả lời đúng.
3. Chạy lệnh kiểm thử xác minh độc lập:
   - `python scratch/verify_m2_outputs.py`
4. Kết luận rõ ràng: APPROVE hoặc REQUEST_CHANGES kèm lý do và bằng chứng cụ thể.
5. Ghi báo cáo handoff vào `D:\Github\Zalo AI Challenge\.agents\teamwork\reviewer_m2_iter2_1\handoff.md` và gửi `send_message` về cho Sub-Orchestrator.
