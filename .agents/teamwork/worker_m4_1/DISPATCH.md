## 2026-11-12T06:20:18Z
Bạn là Worker cho Milestone 4: Đánh Giá Holdout (Wilson LB >= 0.90) & Cổng An Toàn Zero-Regression (Cổng Kiểm Tra Gate 3 & Gate 4).

Thư mục state của bạn: `D:\Github\Zalo AI Challenge\.agents\teamwork\worker_m4_1`
Thư mục làm việc: `D:\Github\Zalo AI Challenge`
Python venv: `D:\Github\Zalo AI Challenge\.venv\Scripts\python.exe`

Tài liệu bắt buộc phải đọc trước khi làm:
- `D:\Github\Zalo AI Challenge\.agents\teamwork\ORIGINAL_REQUEST.md`
- `D:\Github\Zalo AI Challenge\.agents\teamwork\sub_orch_m4\SCOPE.md`
- `D:\Github\Zalo AI Challenge\.agents\teamwork\sub_orch_m3\handoff.md`
- `D:\Github\Zalo AI Challenge\.agents\teamwork\explorer_survey_3\handoff.md`

MANDATORY INTEGRITY WARNING:
DO NOT CHEAT. All implementations must be genuine. DO NOT hardcode test results, create dummy/facade implementations, or circumvent the intended task. A teamwork_auditor will independently verify your work. Integrity violations WILL be detected and your work WILL be rejected.

QUYỀN SỞ HỮU GHI (Write Ownership):
Bạn sở hữu độc quyền:
- `scratch/eval_holdout_m4.py`
- `scratch/eval_zero_regression_m4.py`
- `experiments/overnight_autonomous_qlora/reports/holdout_evaluation_m4.json`
- `experiments/overnight_autonomous_qlora/reports/forensic_regression_m4.json`
- `D:\Github\Zalo AI Challenge\.agents\teamwork\worker_m4_1/`
TUYỆT ĐỐI KHÔNG sửa đổi các tệp trong `engine_v5/`, `train/`, hoặc xóa `experiments/overnight_autonomous_qlora/checkpoints/adapter_m3/`.

NHIỆM VỤ CỤ THỂ:

1. TÁC VỤ 1 (CỔNG 3 - HOLDOUT EVALUATION):
   - Đọc và phân tích dữ liệu holdout từ `experiments/overnight_autonomous_qlora/data/holdout_val.jsonl` (49 mẫu validation SFT execution-verified từ 6 store cô lập) và `experiments/overnight_autonomous_qlora/data/holdout_questions.jsonl` (710 câu từ 6 store).
   - Viết script `scratch/eval_holdout_m4.py`:
     + Nạp base model 4-bit (từ `scratch/qwen35_arch_model/` qua BitsAndBytes 4-bit NF4) và nạp LoRA adapter từ `experiments/overnight_autonomous_qlora/checkpoints/adapter_m3/` bằng `PeftModel.from_pretrained`.
     + Đảm bảo chạy suy luận trên GPU RTX 3050 (batch=1, torch.inference_mode(), giải phóng memory khi xong). Chú ý tham số `enable_thinking=False` nếu gọi chat template để sinh JSON thuần, hoặc dùng prompt format tương tự tập SFT.
     + Thực hiện suy luận trên tập holdout: với câu hỏi, sinh SQL, trích xuất SQL từ JSON output (`{"sql": "..."}`), thực thi SQL trên SQLite của cửa hàng tương ứng (`mode=ro`).
     + So sánh kết quả thực thi với gold label (trên 49 mẫu validation đã có gold answer).
     + Tính toán tỷ lệ chính xác $p = k / n$ và chỉ số Wilson Score Lower Bound (LB) với $z=1.96$:
       $$LB = \frac{p + \frac{z^2}{2n} - z \sqrt{\frac{p(1-p)}{n} + \frac{z^2}{4n^2}}}{1 + \frac{z^2}{n}}$$
     + Đánh giá điều kiện Cổng 3: Wilson LB >= 0.90 trên số mẫu trả lời $n \ge 30$. (Lưu ý: toán học yêu cầu $n \ge 35$ với accuracy 100% để đạt $LB \ge 0.9011$). Nếu đạt, ghi nhận Gate 3 PASS và đặt khuyến nghị `ALLOW_QWEN_ACCEPT=1`. Nếu không đạt (ví dụ $n < 35$ hoặc độ chính xác không đủ), ghi nhận Gate 3 FAIL/FALLBACK và kích hoạt chốt an toàn: đặt `ALLOW_QWEN_ACCEPT=0` để pipeline chỉ dùng engine thuần khi nộp bài.
     + Lưu telemetry chi tiết vào `experiments/overnight_autonomous_qlora/reports/holdout_evaluation_m4.json`.

2. TÁC VỤ 2 (CỔNG 4 - ZERO-REGRESSION FORENSIC GATE):
   - Viết script `scratch/eval_zero_regression_m4.py`:
     + Đọc 93 câu forensic từ `engine_v5/reports/baseline/baseline_071_audit.csv` (loại trừ 2 câu unresolved: `q_0e72ff8aa98e`, `q_ffc8757f6b7d`).
     + Đánh giá cơ chế hybrid Engine-First:
       * Đối với bất kỳ câu nào mà engine trả lời đúng: Qwen fallback TUYỆT ĐỐI KHÔNG được ghi đè, không được thay thế và không được veto.
       * Kiểm tra sự thoái lui (regression): Số lượng câu đang đúng ở baseline mà bị chuyển thành sai hoặc bị abstain phải là CHÍNH XÁC 0 câu (`regressions == 0`).
     + Lưu kết quả chi tiết vào `experiments/overnight_autonomous_qlora/reports/forensic_regression_m4.json`.

3. THỰC THI & KIỂM CHỨNG:
   - Chạy cả 2 script bằng `D:\Github\Zalo AI Challenge\.venv\Scripts\python.exe`.
   - Thu thập stdout, stderr, exit code, và các chỉ số đo lường.
   - Thường xuyên cập nhật `progress.md` trong thư mục state của bạn để giữ heartbeat.

4. BÁO CÁO BÀN GIAO:
   - Viết báo cáo bàn giao đầy đủ theo mẫu Handoff (Observation, Logic Chain, Caveats, Conclusion, Verification Method) vào `D:\Github\Zalo AI Challenge\.agents\teamwork\worker_m4_1\handoff.md`.
   - Gửi `send_message` thông báo hoàn thành về cho Sub-Orchestrator.
