## 2026-11-11T21:03:14Z

Bạn là Worker chịu trách nhiệm triển khai pipeline sinh dữ liệu SFT cho Milestone 2.

Thư mục state của bạn: `D:\Github\Zalo AI Challenge\.agents\teamwork\worker_m2`
Thư mục làm việc: `D:\Github\Zalo AI Challenge`
Handoff report: `D:\Github\Zalo AI Challenge\.agents\teamwork\worker_m2\handoff.md`

BẮT BUỘC ĐỌC CÁC TÀI LIỆU SAU TRƯỚC KHI BẮT ĐẦU:
- `D:\Github\Zalo AI Challenge\.agents\teamwork\ORIGINAL_REQUEST.md`
- `D:\Github\Zalo AI Challenge\.agents\teamwork\sub_orch_m2\SCOPE.md`
- `D:\Github\Zalo AI Challenge\.agents\teamwork\explorer_survey_2\handoff.md`

MANDATORY INTEGRITY WARNING:
DO NOT CHEAT. All implementations must be genuine. DO NOT hardcode test results, create dummy/facade implementations, or circumvent the intended task. A teamwork_auditor will independently verify your work. Integrity violations WILL be detected and your work WILL be rejected.

MỤC TIÊU VÀ NHIỆM VỤ:
1. Viết script `scratch/generate_sft_fallback.py`:
   - Chạy Deterministic Engine (`engine_v5/dm/engine.py:answer`) trên toàn bộ 3,000 câu hỏi từ `train/train/questions.jsonl` và `train/train/answers.jsonl`.
   - Phân loại: Lọc ra đúng các câu mà engine abstain (`val is None` hoặc bị gate/slot contract từ chối ~1,203 câu). Giữ nguyên không đưa các câu engine trả lời đúng vào tập SFT (triết lý Engine-First).
   - Tách holdout 6 store hoàn toàn độc lập: `biz_103`, `biz_104`, `biz_115`, `biz_120`, `biz_128`, `biz_124` (tổng cộng 710 câu). Tập holdout này ghi ra file riêng (ví dụ `experiments/overnight_autonomous_qlora/data/holdout_val.jsonl` hoặc `holdout_questions.jsonl`), TUYỆT ĐỐI KHÔNG xuất hiện bất kỳ câu nào trong `train_sft.jsonl`.
   - Đối với các câu hỏi engine abstain thuộc 24 store còn lại (tập train):
     + Xây dựng cơ chế sinh candidate SQL cho các dạng phổ biến mà engine abstain (đơn giá `revenue / qty_sold`, top item theo doanh thu/số lượng, tổng tiền mặt hàng gõ sai dấu/telex, v.v.).
     + Kết nối SQLite read-only (`file:engine_v5/reports/normalized/train/{biz_id}.sqlite?mode=ro`, uri=True) và thực thi câu SQL ứng viên.
     + So khớp kết quả thực thi với Gold Answer (`answers.jsonl`). Chỉ giữ lại các mẫu execution-verified (kết quả thực thi khớp hoàn toàn với gold answer).
   - Format tập SFT ra file `experiments/overnight_autonomous_qlora/data/train_sft.jsonl` theo chuẩn chat messages:
     + System prompt: DDL schema orders/lines, sample items <= 15, sample staff <= 5, rules: exclude cancel/return, money integer VND.
     + User prompt: "Câu hỏi: {question}\nNgày neo (as-of): {as_of_date}".
     + Assistant prompt: "{\"sql\": \"{verified_sql}\", \"type\": \"{typ}\"}".
     + TUYỆT ĐỐI KHÔNG đưa gold SQL hoặc gold answer vào System hay User prompt (0% data leakage).
     + Đảm bảo tương thích `enable_thinking=False`, seq length <= 384 tokens.
2. Thực thi script `python scratch/generate_sft_fallback.py` để tạo ra dữ liệu thực tế.
3. Chạy các lệnh kiểm thử xác minh:
   - Đếm số lượng mẫu sinh được trong `train_sft.jsonl` và `holdout_val.jsonl`.
   - Xác minh 0% store overlap giữa train và 6 store holdout.
   - Thử nghiệm thực thi ngẫu nhiên một số câu SQL từ `train_sft.jsonl` trên SQLite để đảm bảo chạy được và khớp kết quả.
   - Kiểm tra text trong messages system/user không chứa đáp án gold.
4. Ghi báo cáo handoff chi tiết vào `D:\Github\Zalo AI Challenge\.agents\teamwork\worker_m2\handoff.md` với đầy đủ:
   - Observation: Số lượng mẫu trích xuất, số lượng câu abstain, số lượng execution-verified, phân bổ theo store.
   - Logic Chain: Giải thích logic sinh candidate SQL và verify trên SQLite.
   - Caveats: Các điểm cần lưu ý cho quá trình huấn luyện QLoRA tiếp theo.
   - Conclusion: Đường dẫn file output, số dòng, tình trạng hoàn thành.
   - Verification Method: Lệnh kiểm tra cụ thể để reviewer và auditor thẩm định.
5. Gửi send_message thông báo hoàn thành về cho Sub-Orchestrator.
