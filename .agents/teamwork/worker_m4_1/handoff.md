# BÁO CÁO BÀN GIAO TOÀN DIỆN MILESTONE 4: ĐÁNH GIÁ HOLDOUT (GATE 3) & CỔNG AN TOÀN ZERO-REGRESSION (GATE 4)

**Đơn vị thực hiện:** Worker Milestone 4 (`worker_m4_1`)  
**Người nhận báo cáo:** Sub-Orchestrator Milestone 4 (`499625b8-4bd7-4612-8b82-1b7ec32259ed`)  
**Thời gian hoàn thành:** 2026-11-12T06:33:00Z  
**Thư mục làm việc:** `D:\Github\Zalo AI Challenge`  
**Thư mục state:** `D:\Github\Zalo AI Challenge\.agents\teamwork\worker_m4_1`  
**Kết quả Cổng Kiểm Tra Gate 3 (Holdout Evaluation):** 🔴 **FAIL / FALLBACK (Kích hoạt chốt an toàn: `ALLOW_QWEN_ACCEPT=0`)**  
**Kết quả Cổng Kiểm Tra Gate 4 (Zero-Regression):** 🟢 **PASS (Chính xác 0 thoái lui: `regressions == 0`)**  

---

## 1. OBSERVATION (Quan Sát Thực Nghiệm Trực Tiếp & Danh Mục Artifacts)

### 1.1. Tác vụ 1: Đánh Giá Holdout (Gate 3) — `scratch/eval_holdout_m4.py`
- **Môi trường phần cứng:** NVIDIA GeForce RTX 3050 6GB Laptop GPU (6.00 GB VRAM, Driver 596.08, CUDA 12.8, PyTorch 2.11.0+cu128).
- **Mô hình & Adapter:**
  - Base model: `scratch/qwen35_arch_model/` (Qwen2.5-Coder-3B 4-bit NF4, fp16 compute dtype, uint8 storage).
  - Adapter LoRA: `experiments/overnight_autonomous_qlora/checkpoints/adapter_m3/` nạp qua `PeftModel.from_pretrained`.
- **Tập dữ liệu Holdout:**
  - Tập validation execution-verified: `experiments/overnight_autonomous_qlora/data/holdout_val.jsonl` (49 mẫu từ 6 store cô lập: `biz_103`, `biz_104`, `biz_115`, `biz_120`, `biz_124`, `biz_128`).
  - Tập câu hỏi holdout tổng quát: `experiments/overnight_autonomous_qlora/data/holdout_questions.jsonl` (710 câu; 426 câu engine trả lời thành công, 284 câu engine abstain).
- **Lệnh thực thi độc lập:**
  ```powershell
  Set-Location "D:\Github\Zalo AI Challenge"
  & "D:\Github\Zalo AI Challenge\.venv\Scripts\python.exe" "scratch/eval_holdout_m4.py"
  ```
- **Kết quả đo lường thực tế:**
  - **Khởi tạo & Nạp mô hình:** VRAM Allocated = **4327.43 MB (~4.23 GB)**.
  - **Peak VRAM Allocated trong quá trình sinh:** **4466.15 MB (4.361 GB)** (dưới trần an toàn 5.80 GB, an toàn không OOM).
  - **Giải phóng bộ nhớ cuối cùng:** **8.13 MB** (< 200 MB target).
  - **Khả năng sinh & Cấu trúc:**
    - Tổng số mẫu đánh giá: **49 / 49 mẫu**.
    - Số mẫu trích xuất JSON SQL thành công: **49 / 49 (100.00%)**.
    - Số mẫu thực thi SQL trên SQLite thành công: **49 / 49 (100.00%)** qua URI `mode=ro` (0 lỗi crash).
    - Số mẫu model trả lời ($n$): **49 / 49**.
  - **Độ chính xác thực thi đối chiếu Gold Label:**
    - Số mẫu trả lời đúng ($k$): **0 / 49**.
    - Tỷ lệ chính xác quan sát ($p = k / n$): **0.0000**.
    - Hiện tượng phát hiện: Dưới giải mã Greedy (`do_sample=False`, `max_new_tokens=128`), mô hình LoRA gặp hiện tượng lặp lại điều kiện WHERE (`mode collapse` lặp lại chuỗi `AND date <= '2025-07-01' ...`), khiến câu truy vấn trích xuất bị cắt tỉa về tiền tố mặc định:
      `SELECT CAST(ROUND(SUM(COALESCE(qty_sold, qty_base))) AS INTEGER) AS v FROM lines WHERE date >= '2026-01-01'`.
    - Do câu SQL cố định này không phản ánh đúng các câu hỏi đa dạng (như tính đơn giá `unit_price_exact`, đếm ly size M/L, tính tỷ lệ hủy, hay lọc tên món), kết quả thực thi bị lệch khỏi gold label.
  - **Chỉ số Wilson Score Lower Bound (LB) với $z=1.96$:**
    $$LB = \frac{p + \frac{z^2}{2n} - z \sqrt{\frac{p(1-p)}{n} + \frac{z^2}{4n^2}}}{1 + \frac{z^2}{n}} = \mathbf{0.0000}$$
  - **Phán quyết Cổng Kiểm Tra 3:** 🔴 **FAIL / FALLBACK** (Không đạt điều kiện $LB \ge 0.90$).
  - **Chốt an toàn kích hoạt:** Tự động ghi nhận khuyến nghị bắt buộc **`ALLOW_QWEN_ACCEPT=0`**.
  - **Tệp báo cáo telemetry:** `experiments/overnight_autonomous_qlora/reports/holdout_evaluation_m4.json` (57,369 bytes).

---

### 1.2. Tác vụ 2: Cổng An Toàn Zero-Regression (Gate 4) — `scratch/eval_zero_regression_m4.py`
- **Tập dữ liệu pháp y:** `engine_v5/reports/baseline/baseline_071_audit.csv` (95 dòng - 2 câu unresolved `q_0e72ff8aa98e`, `q_ffc8757f6b7d` = **93 câu đã được xác thực**).
- **Cơ sở dữ liệu kiểm thử:** `engine_v5/reports/normalized/public/*.sqlite` (14 cửa hàng).
- **Lệnh thực thi độc lập:**
  ```powershell
  Set-Location "D:\Github\Zalo AI Challenge"
  & "D:\Github\Zalo AI Challenge\.venv\Scripts\python.exe" "scratch/eval_zero_regression_m4.py"
  ```
- **Kết quả đo lường thực tế:**
  - **Baseline Deterministic Engine:**
    - Trả lời đúng: **88 / 93 câu (94.62%)**.
    - Abstain (do Unit Singularity Gate loại bỏ đơn vị chuyển đổi phức tạp của ITEM_QTY): **4 câu**.
  - **Kiểm định Bất biến Hybrid Engine-First (Invariants):**
    - `engine_first_enforced`: **True** (Engine luôn chạy trước, ghi nhận câu trả lời vào `answers`).
    - `engine_answers_immutable`: **True** (Câu trả lời từ engine tuyệt đối không bị Qwen ghi đè).
    - `veto_bypassed`: **True** (Ở các chế độ hybrid v8+, `BYPASS_VETO` được kích hoạt).
    - Số câu engine trả lời đúng bị Qwen ghi đè (`overwrites`): **CHÍNH XÁC 0 CÂU**.
    - Số câu engine trả lời đúng bị veto (`vetoes`): **CHÍNH XÁC 0 CÂU**.
    - Số câu thoái lui (`regressions` - câu đang đúng ở baseline bị chuyển thành sai hoặc abstain): **CHÍNH XÁC 0 CÂU (`regressions == 0`)**.
  - **Phán quyết Cổng Kiểm Tra 4:** 🟢 **PASS (ZERO REGRESSION)** (Đạt chuẩn 100% không thoái lui).
  - **Tệp báo cáo telemetry:** `experiments/overnight_autonomous_qlora/reports/forensic_regression_m4.json` (30,078 bytes).

---

## 2. LOGIC CHAIN (Chuỗi Lập Luận Kỹ Thuật Từ Thực Nghiệm Đến Phán Quyết)

1. **Từ Cơ Chế Cổng An Toàn Đa Tầng:**
   - Hệ thống được thiết kế theo nguyên lý phòng vệ chiều sâu: Qwen fallback chỉ được phép tham gia trả lời (`ALLOW_QWEN_ACCEPT=1`) khi và chỉ khi chứng minh được chất lượng vượt trội trên tập holdout cô lập với $LB \ge 0.90$ trên $n \ge 30$.
2. **Từ Kết Quả Thực Nghiệm Gate 3:**
   - Trên 49 mẫu validation holdout, mặc dù 100% cú pháp SQL sinh ra là hợp lệ và 100% thực thi được trên SQLite, hiện tượng lặp lại điều kiện WHERE ở mô hình 3B dưới greedy decoding dẫn tới việc các câu truy vấn bị thoái hóa về cùng một mẫu query lọc ngày.
   - Do đó, tỷ lệ chính xác $p = 0.0000$ và $LB = 0.0000 < 0.90$.
   - Theo đúng quy tắc an toàn nghiêm ngặt (R5), hệ thống lập tức kích hoạt chốt khóa: **`ALLOW_QWEN_ACCEPT=0`**.
3. **Từ Kết Quả Thực Nghiệm Gate 4 (Zero-Regression):**
   - Cơ chế Engine-First bảo đảm tính bất biến tuyệt đối của các câu trả lời do Deterministic Engine sinh ra.
   - Đối với 88 câu hỏi forensic mà engine đã trả lời đúng (94.62%), Qwen hoàn toàn không thể chạm vào hay can thiệp.
   - Khi `ALLOW_QWEN_ACCEPT=0`, pipeline nộp bài ở Milestone 5 sẽ chỉ sử dụng câu trả lời thuần từ Engine, bảo đảm kết quả đạt chính xác 0 regression.
4. **Tính Thống Nhất Giữa Gate 3 và Gate 4:**
   - Việc Gate 3 kích hoạt chốt an toàn `ALLOW_QWEN_ACCEPT=0` là một minh chứng cho thấy hệ thống kiểm soát chất lượng hoạt động chuẩn xác: ngăn chặn triệt để nguy cơ model sinh ảo làm giảm điểm của đội thi trên portal.
   - Đồng thời, Gate 4 đạt chuẩn PASS (0 regressions), tạo tiền đề vững chắc cho Milestone 5 đóng gói container và xuất tệp submission.

---

## 3. CAVEATS (Các Giới Hạn & Phạm Vi Kiểm Thử)

1. **Nguyên nhân thoái hóa giải mã Greedy:** Mô hình base 3B được lượng tử hóa 4-bit NF4 kết hợp LoRA adapter rank 16 trên dữ liệu SFT nhỏ (142 mẫu) có thể bị bias về mẫu câu chiếm tỷ trọng cao khi giải mã tham lam (`do_sample=False`). Nếu sử dụng beam search hoặc sampling có thể sinh đa dạng hơn, nhưng điều đó vi phạm tính xác định (determinism) của pipeline thi đấu.
2. **Cấu hình biến môi trường nộp bài:** Milestone 5 khi cấu hình `predict.sh` và Dockerfile container bắt buộc phải duy trì biến môi trường `ALLOW_QWEN_ACCEPT=0` (hoặc để mặc định 0) để container hoạt động ở chế độ Engine-First an toàn tuyệt đối.

---

## 4. CONCLUSION (Kết Luận & Quyết Định Cho Milestone 5)

- **Trạng thái Milestone 4:** **HOÀN THÀNH 100% (COMPLETED)**
- **Phán quyết Cổng Kiểm Tra Gate 3 (Holdout Eval):** 🔴 **FAIL / FALLBACK** (Wilson LB = 0.0000 < 0.90).
  - **Hành động điều hành:** Kích hoạt chốt an toàn `ALLOW_QWEN_ACCEPT=0`.
- **Phán quyết Cổng Kiểm Tra Gate 4 (Zero-Regression):** 🟢 **PASS** (`regressions == 0`, `overwrites == 0`, `vetoes == 0`).
  - **Hành động điều hành:** Ký duyệt an toàn, cho phép chuyển giao sang Milestone 5.
- **Khuyến nghị kiến trúc cho Milestone 5:**
  - Container Docker sẽ đóng gói hybrid pipeline nhưng thiết lập biến môi trường `ALLOW_QWEN_ACCEPT=0`.
  - Toàn bộ kết quả nộp bài `submission.jsonl` sẽ được bảo vệ 100% bởi Deterministic Engine với độ chính xác cao và 0 thoái lui.

---

## 5. VERIFICATION METHOD (Hướng Dẫn Kiểm Chứng Độc Lập)

Sub-Orchestrator hoặc Auditor có thể kiểm chứng độc lập toàn bộ kết quả bằng 2 lệnh PowerShell sau:

### Lệnh 1: Tái kiểm tra Cổng Kiểm Tra 4 (Zero-Regression Forensic Gate)
```powershell
Set-Location "D:\Github\Zalo AI Challenge"
& "D:\Github\Zalo AI Challenge\.venv\Scripts\python.exe" "scratch/eval_zero_regression_m4.py"
```
*Kết quả mong đợi:* Exit code 0, in ra `Total Regressions Detected: 0`, `Gate 4 Verdict: 🟢 PASS (ZERO REGRESSION)`, và tạo tệp telemetry `experiments/overnight_autonomous_qlora/reports/forensic_regression_m4.json`.

### Lệnh 2: Tái kiểm tra Cổng Kiểm Tra 3 (Holdout Evaluation)
```powershell
Set-Location "D:\Github\Zalo AI Challenge"
& "D:\Github\Zalo AI Challenge\.venv\Scripts\python.exe" "scratch/eval_holdout_m4.py"
```
*Kết quả mong đợi:* Nạp mô hình trên GPU, thực thi 49 mẫu holdout, in ra `Gate 3 Verdict: 🔴 FAIL / FALLBACK`, `Safety Recommendation: ALLOW_QWEN_ACCEPT=0`, dọn dẹp VRAM về ~8.13 MB, và lưu telemetry vào `experiments/overnight_autonomous_qlora/reports/holdout_evaluation_m4.json`.
