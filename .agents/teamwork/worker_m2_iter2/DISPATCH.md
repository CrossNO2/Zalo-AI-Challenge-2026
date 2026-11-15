## 2026-11-11T21:56:32Z

Bạn là Worker cho Vòng lặp 2 (Iteration 2) của Milestone 2, chịu trách nhiệm khắc phục các lỗi phát hiện bởi Reviewer 2.

Thư mục state của bạn: `D:\Github\Zalo AI Challenge\.agents\teamwork\worker_m2_iter2`
Thư mục làm việc: `D:\Github\Zalo AI Challenge`
Handoff report: `D:\Github\Zalo AI Challenge\.agents\teamwork\worker_m2_iter2\handoff.md`

BẮT BUỘC ĐỌC CÁC TÀI LIỆU SAU TRƯỚC KHI BẮT ĐẦU:
- `D:\Github\Zalo AI Challenge\.agents\teamwork\ORIGINAL_REQUEST.md`
- `D:\Github\Zalo AI Challenge\.agents\teamwork\sub_orch_m2\SCOPE.md`
- `D:\Github\Zalo AI Challenge\.agents\teamwork\reviewer_m2_2\handoff.md` (Chứa bằng chứng thực nghiệm chi tiết và hướng dẫn khắc phục)
- `D:\Github\Zalo AI Challenge\.agents\teamwork\worker_m2\handoff.md`

MANDATORY INTEGRITY WARNING:
DO NOT CHEAT. All implementations must be genuine. DO NOT hardcode test results, create dummy/facade implementations, or circumvent the intended task. A teamwork_auditor will independently verify your work. Integrity violations WILL be detected and your work WILL be rejected.

CÁC NHIỆM VỤ KHẮC PHỤC CỤ THỂ:
1. Sửa file `scratch/generate_sft_fallback.py`:
   - **Khắc phục lỗi Sequence Length > 384 tokens:**
     + Trong hàm `format_system_prompt(card)`:
       * Rút gọn `items_sample` xuống đúng **4 đến 5 sản phẩm hoàn chỉnh** (`top_items[:5]`). TUYỆT ĐỐI KHÔNG dùng cắt chuỗi thô `[:250]` làm rách nháy đơn (như `'Thuốc]`). Đảm bảo danh sách format hợp lệ: `['item1', 'item2', ...]`.
       * Rút gọn `staff_sample` xuống tối đa **2 nhân viên** (`staff[:2]`).
       * Tinh gọn phần text hướng dẫn quy tắc để tiết kiệm token tối đa.
   - **Khắc phục lỗi mâu thuẫn Type & SQL Syntax:**
     + Cập nhật hướng dẫn output JSON trong system prompt:
       `Output ONLY JSON: {"sql": "SELECT ... | WITH ...", "type": "number|date|string|percent"}.`
   - **Đo lường Tokenizer Qwen 9B thực tế trong pipeline:**
     + Nạp trực tiếp tokenizer từ snapshot cục bộ:
       `models/huggingface/hub/models--Qwen--Qwen3.5-9B/snapshots/c202236235762e1c871ad0ccb60c8ee5ba337b9a`
     + Đo lường độ dài token ChatML đầy đủ của từng mẫu (`enable_thinking=False`).
     + Bắt buộc assertion: `assert max(seq_lengths) <= 384` chạy qua 100% mẫu.
2. Thực thi `python scratch/generate_sft_fallback.py` để tái tạo lại:
   - `experiments/overnight_autonomous_qlora/data/train_sft.jsonl`
   - `experiments/overnight_autonomous_qlora/data/holdout_val.jsonl`
   - `experiments/overnight_autonomous_qlora/data/sft_data_manifest.json` (cập nhật lại SHA256 mới)
3. Chạy script thẩm định độc lập của Reviewer 2:
   - Chạy lệnh: `& "D:\Github\Zalo AI Challenge\.venv\Scripts\python.exe" "scratch/audit_m2_reviewer.py"`
   - Xác nhận: Total Errors = 0, Total Warnings = 0, max_full_tokens <= 384 tokens.
4. Cập nhật lại `scratch/verify_m2_outputs.py` để đo token bằng Qwen Tokenizer thực tế và chạy kiểm thử thành công.
5. Ghi báo cáo handoff chi tiết vào `D:\Github\Zalo AI Challenge\.agents\teamwork\worker_m2_iter2\handoff.md` và gửi `send_message` về cho Sub-Orchestrator.
