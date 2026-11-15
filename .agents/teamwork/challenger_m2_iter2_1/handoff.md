# BÁO CÁO BÀN GIAO THỰC NGHIỆM ĐỐI KHÁNG (CHALLENGER HANDOFF) — VÒNG LẶP 2 (ITERATION 2) MILESTONE 2

**Người thực hiện:** Challenger Milestone 2 Iteration 2 (`challenger_m2_iter2_1`)  
**Người nhận báo cáo:** Sub-Orchestrator Milestone 2 (`03e15a8d-ca6a-43a5-8ac3-c478a1fe324e`)  
**Thời gian hoàn thành:** 2026-11-12T05:25:00+07:00  
**Thư mục làm việc:** `D:\Github\Zalo AI Challenge`  
**Thư mục state:** `D:\Github\Zalo AI Challenge\.agents\teamwork\challenger_m2_iter2_1`  
**Phán quyết kiểm định:** 🟢 **APPROVE (Phê duyệt 100% Thực nghiệm Thành công)**  

---

## 1. Observation (Quan sát trực tiếp & Bằng chứng thực nghiệm)

Challenger đã tự viết và thực thi độc lập 2 bộ kiểm thử thực nghiệm (empirical test harnesses) trực tiếp trên cơ sở dữ liệu SQLite thật tại `engine_v5/reports/normalized/train/*.sqlite` và mô hình Tokenizer Qwen 9B thực tế:

### 1.1. Thực thi Kiểm thử SQL Thực nghiệm trên SQLite (`scratch/test_challenger_m2_iter2.py`)
- **Lệnh chạy:**
  ```powershell
  & "D:\Github\Zalo AI Challenge\.venv\Scripts\python.exe" "D:\Github\Zalo AI Challenge\scratch\test_challenger_m2_iter2.py"
  ```
- **Kết quả thực tế từ console:**
  ```
  ================================================================================
  STARTING INDEPENDENT EMPIRICAL CHALLENGE — MILESTONE 2 ITERATION 2
  ================================================================================
  [LOAD] Loading questions from D:\Github\Zalo AI Challenge\train\train\questions.jsonl...
    -> Total questions loaded: 3000
  [LOAD] Loading answers from D:\Github\Zalo AI Challenge\train\train\answers.jsonl...
    -> Total answers loaded: 3000
  [LOAD] Loading train_sft from D:\Github\Zalo AI Challenge\experiments\overnight_autonomous_qlora\data\train_sft.jsonl...
    -> Total train samples: 142
  [LOAD] Loading holdout_val from D:\Github\Zalo AI Challenge\experiments\overnight_autonomous_qlora\data\holdout_val.jsonl...
    -> Total val samples: 49
    -> Total samples to challenge: 191
  [SECURITY] SQLite RO enforcement check on biz_101.sqlite: True (attempt to write a readonly database)

  --------------------------------------------------------------------------------
  EXECUTING EMPIRICAL SQL TESTS ON ACTUAL SQLITE DATABASES
  --------------------------------------------------------------------------------

  ================================================================================
  CHALLENGER EMPIRICAL VERIFICATION REPORT SUMMARY
  ================================================================================
  Total samples tested: 191
    - Train samples:    142
    - Holdout val:      49
  Assistant JSON Parse Success:  191 / 191 (100.0%)
  SQL Field Match (Asst vs Top): 191 / 191 (100.0%)
  Type Field Match:              191 / 191 (100.0%)
  Database Files Found:          191 / 191 (100.0%)
  SQLite Execution Success:      191 / 191 (100.00%)
  Gold Answer Match:             191 / 191 (100.00%)
  Execution Latency per query:   min=0.19ms, avg=1.72ms, max=6.82ms

  Types Distribution:
    - number: 151
    - string: 20
    - percent: 19
    - date: 1

  Store Isolation:
    - Train stores: 23 stores
    - Holdout val stores: 6 stores
    - Leakage stores in train: set() -> CLEAN
    - Non-holdout stores in val: set() -> CLEAN
  ```

### 1.2. Kiểm thử Đối kháng Stress Test (`scratch/test_challenger_stress.py`)
- **Lệnh chạy:**
  ```powershell
  & "D:\Github\Zalo AI Challenge\.venv\Scripts\python.exe" "D:\Github\Zalo AI Challenge\scratch\test_challenger_stress.py"
  ```
- **Kết quả thực tế từ console:**
  ```
  ================================================================================
  RUNNING ADVERSARIAL STRESS TESTS ON SFT DATASETS
  ================================================================================

  [STRESS 1] SHA256 Integrity Verification...
    - train_sft.jsonl: actual=194f986ee9a82cb2... expected=194f986ee9a82cb2... MATCH=True
    - holdout_val.jsonl: actual=f1bb968544b59e2c... expected=f1bb968544b59e2c... MATCH=True
    - holdout_questions.jsonl: actual=da8a2df2b927fda6... expected=da8a2df2b927fda6... MATCH=True

  [STRESS 2] AST Syntax Validation of items_sample & staff_sample...
    - Total samples checked: 191
    - Syntax / AST parsing errors: 0
    - items_sample count per prompt: min=0, avg=3.9, max=4
    - staff_sample count per prompt: min=0, avg=0.2, max=2

  [STRESS 3] Qwen 9B Tokenizer Sequence Length Measurement...
    Loading local tokenizer from: D:\Github\Zalo AI Challenge\models\huggingface\hub\models--Qwen--Qwen3.5-9B\snapshots\c202236235762e1c871ad0ccb60c8ee5ba337b9a
    - Full sequence tokens: min=256, avg=303.68, max=383
    - Prompt (sys+user) tokens: min=185, avg=215.41, max=264
    - Assistant tokens: min=57, avg=86.27, max=128
    - Samples exceeding budget 384: 0 (0.00%)

  [STRESS 4] Zero Leakage Stress Test...
    - Leakage detected: 0

  ALL ADVERSARIAL STRESS TESTS PASSED SUCCESSFULLY!
  ```

---

## 2. Logic Chain (Chuỗi lập luận dẫn tới kết luận)

1. **Khảo sát Nguồn Dữ liệu Thực tế (từ Quan sát 1.1):**
   - Tập huấn luyện `train_sft.jsonl` chứa đúng 142 mẫu và tập kiểm định `holdout_val.jsonl` chứa đúng 49 mẫu. Tổng cộng 191 mẫu độc lập.
   - 100% mẫu trong cả hai tập đều có cấu trúc 3 tin nhắn: System, User, Assistant.
2. **Kiểm tra Định dạng & Tính Nhất quán (từ Quan sát 1.1):**
   - Nội dung của trường `messages[2]["content"]` (tin nhắn Assistant) được parse thành công dưới dạng JSON chuẩn trên 191/191 mẫu (100.0%).
   - Cặp trường `{"sql": ..., "type": ...}` trong JSON Assistant hoàn toàn trùng khớp với trường `sql` và `type` cấp cao của từng mẫu. Không có hiện tượng rò rỉ markdown code block (```` ``` ````) hay thẻ suy nghĩ (`<think>`).
3. **Thực thi SQL Độc lập trên SQLite Read-Only (từ Quan sát 1.1):**
   - Kiểm tra chế độ bảo vệ Read-Only `file:...sqlite?mode=ro` đã chặn thành công 100% nỗ lực ghi với ngoại lệ chuẩn `sqlite3.OperationalError: attempt to write a readonly database`.
   - Toàn bộ 191 câu truy vấn SQL trích xuất từ Assistant JSON được thực thi trên file SQLite của đúng cửa hàng tương ứng (`engine_v5/reports/normalized/train/{store}.sqlite`).
   - Tỷ lệ thực thi thành công: **191 / 191 (100.00%)**, không có lỗi cú pháp, không có bảng không tồn tại, độ trễ cực thấp (trung bình 1.72 ms/query, max 6.82 ms).
4. **Khớp Đáp án Chuẩn (Gold Answer Matching) (từ Quan sát 1.1):**
   - Đáp án thực tế trả về từ SQLite được so khớp trực tiếp với `train/train/answers.jsonl`:
     + 151 câu `number`: `int(round(result)) == int(gold)` đạt 151/151 (100.0%).
     + 19 câu `percent`: `abs(float(result) - float(gold)) < 0.05` đạt 19/19 (100.0%).
     + 20 câu `string`: khớp chuỗi chuẩn hóa không dấu đạt 20/20 (100.0%).
     + 1 câu `date`: khớp chính xác định dạng YYYY-MM-DD đạt 1/1 (100.0%).
   - Tỷ lệ khớp đáp án Gold: **191 / 191 (100.00%)**.
5. **Khắc phục Triệt để Các Lỗi Vòng 1 & Stress Test (từ Quan sát 1.2):**
   - Phân tích cú pháp AST (`ast.literal_eval`) cho `items_sample` và `staff_sample` trên 191 mẫu trả về 0 lỗi cú pháp, xác nhận lỗi cắt chuỗi dở dang dẫn tới unclosed single quote ở Vòng 1 đã được loại bỏ hoàn toàn.
   - Đo lường trực tiếp trên Tokenizer Qwen 9B thực tế: Chiều dài chuỗi cực đại đạt **383 tokens**, trung bình **303.68 tokens**, **0 / 191 mẫu** vượt ngưỡng ngân sách 384 tokens.
   - Toàn bộ mã băm SHA256 của `train_sft.jsonl`, `holdout_val.jsonl`, `holdout_questions.jsonl` trùng khớp 100% với `sft_data_manifest.json`.
6. **Kết luận suy ra:** Dữ liệu SFT đã đạt độ tin cậy tuyệt đối về mặt thực nghiệm và tuân thủ hoàn toàn yêu cầu của đề bài và giới hạn phần cứng RTX 3050.

---

## 3. Caveats (Các điểm lưu ý & Giả định)

1. **Ngưỡng Sequence Length:**
   - Mẫu dài nhất đạt 383 tokens, cách ngưỡng 384 đúng 1 token. Do đó, trong cấu hình huấn luyện QLoRA ở Milestone 3, bắt buộc thiết lập tham số `max_seq_length = 384` hoặc `model_max_length = 384` trong Trainer để tránh việc model cắt bớt (truncate) phần cuối của các câu truy vấn phức tạp.
2. **Qwen Tokenizer Template:**
   - Đo lường được thực hiện với `enable_thinking=False` và ChatML template chuẩn của Qwen 2.5 / Qwen 3.5. Khi fine-tune ở Milestone 3, template của DatasetFormatter / DataCollator phải đồng bộ thiết lập `enable_thinking=False`.
3. **Phạm vi Kiểm thử:**
   - Kiểm thử thực nghiệm này tập trung vào tính đúng đắn của dữ liệu huấn luyện SFT và validation holdout sinh ra từ các câu engine abstain. Năng lực sinh SQL thực tế của mô hình sau khi fine-tune sẽ được đánh giá độc lập tại Milestone 3 và 4.

---

## 4. Conclusion (Kết luận & Phán quyết)

- **Tỷ lệ thực thi thành công trên SQLite:** **100.00% (191 / 191)**
- **Tỷ lệ khớp đáp án chuẩn (Gold Accuracy):** **100.00% (191 / 191)**
- **Tách biệt cửa hàng (Store Isolation):** **0% rò rỉ (CLEAN)**
- **Giới hạn Sequence Length ($\le 384$ tokens):** **100% hợp lệ (Max = 383 tokens, Vi phạm = 0)**
- **Cú pháp JSON & AST Prompt:** **0 lỗi, 0 cảnh báo**
- **PHÁN QUYẾT CHÍNH THỨC:** 🟢 **APPROVE**  
  Tập dữ liệu SFT Milestone 2 hoàn toàn đủ điều kiện vượt Cổng Kiểm tra 2A (Gate 2A) để chuyển tiếp sang Milestone 3 (Huấn luyện QLoRA trên phần cứng RTX 3050).

---

## 5. Verification Method (Hướng dẫn Tái Kiểm tra Độc lập)

Bất kỳ reviewer, auditor hoặc orchestrator nào cũng có thể kiểm chứng lại kết quả độc lập bằng các lệnh sau:

### Lệnh 1: Tái thực thi Kiểm thử SQL Thực nghiệm trên SQLite
```powershell
& "D:\Github\Zalo AI Challenge\.venv\Scripts\python.exe" "D:\Github\Zalo AI Challenge\scratch\test_challenger_m2_iter2.py"
```
- **Kỳ vọng:** Thoát với mã lỗi `0`. In ra `Assistant JSON Parse Success: 191 / 191 (100.0%)`, `SQLite Execution Success: 191 / 191 (100.00%)`, `Gold Answer Match: 191 / 191 (100.00%)`.

### Lệnh 2: Tái thực thi Bộ Stress Test Đối kháng
```powershell
& "D:\Github\Zalo AI Challenge\.venv\Scripts\python.exe" "D:\Github\Zalo AI Challenge\scratch\test_challenger_stress.py"
```
- **Kỳ vọng:** Thoát với mã lỗi `0`. In ra `ALL ADVERSARIAL STRESS TESTS PASSED SUCCESSFULLY!`, `Samples exceeding budget 384: 0 (0.00%)`.

### Lệnh 3: Xem báo cáo JSON chi tiết được lưu trữ
```powershell
Get-Content "D:\Github\Zalo AI Challenge\.agents\teamwork\challenger_m2_iter2_1\empirical_challenge_results.json"
Get-Content "D:\Github\Zalo AI Challenge\.agents\teamwork\challenger_m2_iter2_1\stress_test_results.json"
```
