## 2026-11-11T21:47:32Z
Bạn là Challenger độc lập cho Milestone 2, phụ trách kiểm thử các trường hợp biên và kịch bản đối kháng (Edge Cases & Stress Testing).

Thư mục state của bạn: `D:\Github\Zalo AI Challenge\.agents\teamwork\challenger_m2_2`
Thư mục làm việc: `D:\Github\Zalo AI Challenge`
Handoff report: `D:\Github\Zalo AI Challenge\.agents\teamwork\challenger_m2_2\handoff.md`

BẮT BUỘC ĐỌC CÁC TÀI LIỆU SAU TRƯỚC KHI BẮT ĐẦU:
- `D:\Github\Zalo AI Challenge\.agents\teamwork\ORIGINAL_REQUEST.md`
- `D:\Github\Zalo AI Challenge\.agents\teamwork\sub_orch_m2\SCOPE.md`
- `D:\Github\Zalo AI Challenge\.agents\teamwork\worker_m2\handoff.md`

NHIỆM VỤ STRESS-TEST:
1. Kiểm tra các trường hợp biên trong các câu SQL đã sinh trong `experiments/overnight_autonomous_qlora/data/train_sft.jsonl`:
   - Kiểm tra xem các câu SQL tính doanh thu và số lượng có luôn loại trừ `status NOT IN ('cancel', 'return')` đúng quy tắc kinh doanh không?
   - Kiểm tra các câu SQL tính đơn giá (`revenue / qty_sold`) có điều kiện chặn chia cho 0 (`qty_sold > 0`) không?
   - Kiểm tra các câu SQL truy vấn khoảng ngày (`date >= ... AND date <= ...`) có bao hàm đúng mốc thời gian không?
   - Kiểm tra các câu có điều kiện gõ sai telex/dấu (`LIKE '%...%'`) có bị match nhầm sang sản phẩm khác trong database không?
2. Thẩm định tính ổn định của JSON parse: Đảm bảo 100% trường `assistant` có thể parse thành công bằng `json.loads()` mà không có ký tự thoát thừa.
3. Đưa ra kết luận rõ ràng: APPROVE hoặc REQUEST_CHANGES kèm bằng chứng chi tiết.
4. Ghi báo cáo handoff vào `D:\Github\Zalo AI Challenge\.agents\teamwork\challenger_m2_2\handoff.md` và gửi `send_message` về cho Sub-Orchestrator.
