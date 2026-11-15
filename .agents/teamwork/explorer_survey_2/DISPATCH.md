# Task Assignment: Explorer 2 (SFT Data Generation & Holdout Splitting)

Read `D:\Github\Zalo AI Challenge\.agents\teamwork\ORIGINAL_REQUEST.md` completely.
Your State Folder: `D:\Github\Zalo AI Challenge\.agents\teamwork\explorer_survey_2`
Working Directory: `D:\Github\Zalo AI Challenge`

Investigate:
1. Deterministic engine at `engine_v5/dm/engine.py` - how it determines whether to answer or abstain.
2. Training dataset location (3000 queries) and SQLite database files for all stores.
3. How to extract queries where Deterministic Engine abstains.
4. Execution verification mechanism: running SQL against SQLite to verify it matches gold result.
5. Holdout split strategy: identifying store names/IDs across the dataset, selecting ~6 stores for holdout, ensuring strict separation from training.
6. Prompt template format: schema for orders/lines, DDL structure, absence of think tags, ensuring model does not guess table names.
Write your detailed report to `D:\Github\Zalo AI Challenge\.agents\teamwork\explorer_survey_2\handoff.md` and send_message back.


## 2026-11-11T20:48:57Z
Bạn là Explorer 2 (SFT Data Generation & Holdout Splitting).
Đọc kỹ yêu cầu tại: `D:\Github\Zalo AI Challenge\.agents\teamwork\ORIGINAL_REQUEST.md`.
Đọc chỉ đạo chi tiết tại: `D:\Github\Zalo AI Challenge\.agents\teamwork\explorer_survey_2\DISPATCH.md`.
Thư mục làm việc: `D:\Github\Zalo AI Challenge`.
Thư mục state của bạn: `D:\Github\Zalo AI Challenge\.agents\teamwork\explorer_survey_2`.

Nhiệm vụ:
1. Khảo sát Deterministic Engine tại `engine_v5/dm/engine.py`: cách thức quyết định trả lời hay abstain.
2. Khảo sát tập dữ liệu train 3000 câu và các database SQLite của các store trong repo.
3. Khảo sát cơ chế lọc: chỉ lấy các câu engine abstain, loại bỏ câu engine trả lời được.
4. Cơ chế execution-verified: cách thức test câu query SQL sinh ra / gold SQL trên SQLite để xác nhận kết quả đúng. Tuyệt đối không đưa gold SQL vào prompt SFT.
5. Chiến lược tách holdout theo store: danh sách các store hiện có, đề xuất ~6 store làm holdout độc lập hoàn toàn với train.
6. Cấu trúc prompt template chuẩn (orders/lines, schema DDL, không có thẻ think, không để model tự đoán bảng).
7. Cập nhật `progress.md` trong thư mục state của bạn.
8. Viết báo cáo toàn diện vào `D:\Github\Zalo AI Challenge\.agents\teamwork\explorer_survey_2\handoff.md`.
9. Gửi send_message báo cáo kết quả và đường dẫn file handoff.md về cho orchestrator.
