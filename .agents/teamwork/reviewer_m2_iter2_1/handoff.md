# BÁO CÁO THẨM ĐỊNH REVIEWER — VÒNG LẶP 2 (ITERATION 2) MILESTONE 2

**Người thực hiện:** Reviewer & Adversarial Critic (`reviewer_m2_iter2_1`)  
**Người nhận báo cáo:** Sub-Orchestrator Milestone 2 (`03e15a8d-ca6a-43a5-8ac3-c478a1fe324e`)  
**Thời gian hoàn thành:** 2026-11-12T05:22:30+07:00  
**Thư mục làm việc:** `D:\Github\Zalo AI Challenge`  
**Thư mục state:** `D:\Github\Zalo AI Challenge\.agents\teamwork\reviewer_m2_iter2_1`  

---

## Review Summary

**Verdict**: **APPROVE**  
**Integrity Status**: **CLEAN (No integrity violations detected; zero hardcoded answers, genuine independent execution verification)**

---

## 1. Observation (Quan sát trực tiếp & Bằng chứng thực nghiệm)

Tôi đã tiến hành kiểm định độc lập và kiểm tra đối nghịch (adversarial audit) đối với toàn bộ dữ liệu tái sinh và script kiểm thử của Milestone 2 Iteration 2.

### 1.1. Kết quả thực thi script kiểm thử xác minh `scratch/verify_m2_outputs.py`
Lệnh thực thi:
```powershell
Set-Location "D:\Github\Zalo AI Challenge"; & "D:\Github\Zalo AI Challenge\.venv\Scripts\python.exe" scratch/verify_m2_outputs.py
```
Kết quả trực tiếp (trích xuất stdout):
```
============================================================
VERIFICATION OF MILESTONE 2 ARTIFACTS
============================================================
[CHECK 1] Lines count:
  train_sft.jsonl: 142 samples
  holdout_val.jsonl: 49 samples
  holdout_questions.jsonl: 710 questions

[CHECK 2] Store Isolation:
  Train stores count: 23
  Holdout stores: ['biz_103', 'biz_104', 'biz_115', 'biz_120', 'biz_124', 'biz_128']
  Overlap count: 0
  => Store overlap: EXACTLY 0.0% (PASSED)
  => Holdout questions count: EXACTLY 710 questions across 6 stores (PASSED)

[CHECK 3] Random Sample Execution Verification on SQLite:
  => 10/10 randomly sampled SQL queries executed and matched gold answers! (PASSED)

[CHECK 4] Zero Data Leakage Inspection:
  => Zero data leakage: 0 SQL keywords in user prompts, valid assistant JSON (PASSED)

[CHECK 5] Prompt Sequence Length Budget (Qwen 9B Tokenizer):
  Loaded Tokenizer: Qwen3_5Tokenizer from c202236235762e1c871ad0ccb60c8ee5ba337b9a
  Train SFT (142): min=256, avg=303.4, max=383 tokens
  Holdout Val (49): min=269, avg=304.4, max=371 tokens
  => Sequence length strictly fits <= 384 tokens across 100% of samples! (PASSED)

============================================================
ALL VERIFICATION CHECKS PASSED SUCCESSFULLY!
============================================================
```

### 1.2. Kết quả kiểm tra đối nghịch độc lập bằng `scratch/adversarial_audit_reviewer_m2_iter2.py`
Reviewer đã tự viết script kiểm tra toàn diện 100% mẫu (không lấy mẫu ngẫu nhiên):
Lệnh thực thi:
```powershell
& "D:\Github\Zalo AI Challenge\.venv\Scripts\python.exe" "D:\Github\Zalo AI Challenge\scratch\adversarial_audit_reviewer_m2_iter2.py"
```
Kết quả trực tiếp:
```
======================================================================
ADVERSARIAL INDEPENDENT AUDIT — M2 ITERATION 2
======================================================================
Loaded: raw_questions=3000, train_sft=142, holdout_val=49, holdout_q=710

--- [AUDIT 1: Store Isolation & Holdout Audit] ---
Raw questions belonging to 6 holdout stores: 710
  [OK] Raw questions in holdout stores is exactly 710.
  [OK] holdout_questions.jsonl matches raw holdout questions 100% (710/710).
Train SFT distinct stores: 23: ['biz_101', 'biz_102', 'biz_105', 'biz_106', 'biz_107', 'biz_108', 'biz_109', 'biz_111', 'biz_112', 'biz_113', 'biz_114', 'biz_116', 'biz_117', 'biz_118', 'biz_119', 'biz_121', 'biz_122', 'biz_123', 'biz_125', 'biz_126', 'biz_127', 'biz_129', 'biz_130']
Holdout stores overlap: set()
  [OK] Train SFT store overlap is strictly 0.0%!
  [OK] holdout_val contains only holdout stores: ['biz_103', 'biz_104', 'biz_115', 'biz_120', 'biz_124', 'biz_128']

--- [AUDIT 2: Engine-First Compliance Verification] ---
Evaluating deterministic engine on all 142 train_sft samples...
  [OK] 100% (142/142) samples in train_sft are confirmed ENGINE ABSTAIN. Engine-first principle is strictly maintained!

--- [AUDIT 3: 100% SQLite Execution Verification] ---
  [OK] 100% (142/142) SFT SQL queries successfully executed and matched gold answers!

--- [AUDIT 4: Data Leakage & Integrity Check] ---
  [OK] Unclosed quotes count: 0.
  [OK] SHA256 matches manifest for train_sft.jsonl (194f986ee9a82cb2...)
  [OK] SHA256 matches manifest for holdout_val.jsonl (f1bb968544b59e2c...)
  [OK] SHA256 matches manifest for holdout_questions.jsonl (da8a2df2b927fda6...)

--- [AUDIT 5: Qwen 9B Tokenizer Sequence Length Audit] ---
Train SFT: min=256, avg=303.43, max=383
Holdout Val: min=269, avg=304.41, max=371
  [OK] 100% of train samples fit within 384 budget (max=383 <= 384).
  [OK] 100% of val samples fit within 384 budget (max=371 <= 384).

======================================================================
AUDIT SUMMARY REPORT
======================================================================
Total Critical Errors: 0
Total Warnings: 0

VERDICT: ALL ADVERSARIAL AUDIT CHECKS PASSED WITH ZERO CRITICAL FINDINGS!
```

### 1.3. Kết quả chạy `scratch/audit_m2_reviewer.py`
Lệnh thực thi:
```powershell
Set-Location "D:\Github\Zalo AI Challenge"; & "D:\Github\Zalo AI Challenge\.venv\Scripts\python.exe" scratch/audit_m2_reviewer.py
```
Kết quả trực tiếp:
```
======================================================================
AUDIT SUMMARY:
Total Errors: 0
Total Warnings: 0
======================================================================
Audit results written to D:\Github\Zalo AI Challenge\.agents\teamwork\reviewer_m2_2\audit_results.json
```

### 1.4. Kiểm tra Anti-Cheat và Tính Liêm Chính (Integrity Mandate)
- Kiểm tra các Question ID hoặc chuỗi đáp án hardcode trong `scratch/generate_sft_fallback.py`:
  - Tìm regex `train_[0-9]{4,}`: **0** mẫu hardcode.
  - Candidate generation sinh thuật toán dựa trên tên mặt hàng và nhân viên thực tế truy vấn từ database SQLite.
  - 100% (191/191 mẫu train + val) đã được thực thi độc lập và so khớp trực tiếp trên SQLite.
  - Toàn bộ 142 câu hỏi trong `train_sft.jsonl` có `custom_id` là duy nhất (142 unique IDs).
  - Toàn bộ 710 câu hỏi trong `holdout_questions.jsonl` là duy nhất (710 unique IDs) và trùng khớp 100% với 710 câu hỏi của 6 store holdout trong tập gốc `train/train/questions.jsonl`.
  - Giao giữa tập `train_sft` và `holdout_val` / `holdout_questions`: **0 mẫu (0.0%)**.

---

## 2. Logic Chain (Chuỗi lập luận dẫn tới kết luận)

1. **Về tính phân lập store (Store Isolation):**
   - Từ Quan sát 1.1 và 1.2: 6 store holdout gồm `biz_103`, `biz_104`, `biz_115`, `biz_120`, `biz_124`, `biz_128` có đúng 710 câu hỏi trong bộ dữ liệu gốc `train/train/questions.jsonl`.
   - File `holdout_questions.jsonl` chứa chính xác 710 câu hỏi thuộc đúng 6 store trên (không thiếu, không thừa, không lẫn câu hỏi từ store khác).
   - Trong `train_sft.jsonl`, tập các store xuất hiện gồm 23 store (trong tổng số 24 store train, với `biz_110` có 0 mẫu SFT do không sinh được candidate verified).
   - Giao giữa tập store của `train_sft.jsonl` và 6 store holdout là $\emptyset$. Tỷ lệ rò rỉ store là **chính xác 0.0%**.

2. **Về nguyên tắc Engine-First (Engine-First Compliance):**
   - Từ Quan sát 1.2: Toàn bộ 142 câu hỏi trong `train_sft.jsonl` đã được nạp và chạy qua Deterministic Engine (`engine_answer` và `is_clean_slot_contract`).
   - Kết quả: Cả 142/142 câu hỏi (100%) đều là câu hỏi mà Deterministic Engine trả về `None` (abstain) hoặc bị slot contract từ chối.
   - Không có bất kỳ câu hỏi nào mà Engine có thể trả lời đúng bị đưa vào tập SFT. Điều này bảo vệ 100% nguyên tắc Engine-First: model fallback chỉ được huấn luyện để cứu các ca Engine không xử lý được, không học đè lên các ca Engine đã xử lý tốt.

3. **Về tính thực thi và độ khớp đáp án (SQLite Execution Verification):**
   - Toàn bộ 142 truy vấn SQL trong `train_sft.jsonl` và 49 truy vấn trong `holdout_val.jsonl` (tổng cộng 191 mẫu) đều thực thi thành công trên SQLite read-only của từng cửa hàng tương ứng.
   - Kết quả truy vấn khớp 100% với Gold Answer trong `train/train/answers.jsonl` theo đúng quy tắc đánh giá số học, tỷ lệ phần trăm, chuỗi ký tự và ngày tháng.

4. **Về ngân sách Token và Ràng buộc Phần cứng (Sequence Length Budget):**
   - Sử dụng Tokenizer Qwen 9B thực tế trên máy cục bộ để đo lường cấu trúc ChatML (`enable_thinking=False`):
     - `train_sft.jsonl`: min = 256, trung bình = 303.4, max = 383 tokens.
     - `holdout_val.jsonl`: min = 269, trung bình = 304.4, max = 371 tokens.
   - Tỷ lệ vi phạm ngưỡng 384 tokens: **0 / 191 mẫu (0.0%)**.
   - Điều này đảm bảo an toàn VRAM trên GPU NVIDIA GeForce RTX 3050 Laptop GPU (6GB VRAM) khi huấn luyện QLoRA ở Milestone 3.

---

## 3. Verified Claims

| Yêu cầu thẩm định | Kết quả thẩm định | Phương pháp xác minh | Trạng thái |
|---|---|---|---|
| Tách 6 store holdout (`biz_103, 104, 115, 120, 124, 128`) | 0.0% overlap giữa train và holdout | Script đối nghịch duyệt 100% mẫu train & holdout | **PASS** |
| Số lượng câu hỏi trong `holdout_questions.jsonl` | Đủ 710 câu hỏi, đúng 6 store | So khớp ID 100% với raw dataset | **PASS** |
| Nguyên tắc Engine-First | 142/142 mẫu trong train_sft là Engine Abstain | Chạy engine deterministic trên toàn bộ 142 câu | **PASS** |
| Thực thi SQL trên SQLite | 142/142 mẫu train và 49/49 mẫu val khớp Gold | Kết nối SQLite thực thi truy vấn và so khớp Gold | **PASS** |
| Khắc phục lỗi unclosed quotes | 0 lỗi unclosed quotes trong toàn bộ dataset | Regex audit trên thẻ `items_sample` và `staff_sample` | **PASS** |
| Ngân sách Sequence Length $\le 384$ tokens | Max train = 383 tokens, Max val = 371 tokens | Tokenize bằng AutoTokenizer Qwen 9B thực tế | **PASS** |
| Không rò rỉ Gold Answer / Gold SQL vào prompt | 0 SQL keyword trong User prompt, Assistant pure JSON | Kiểm tra cấu trúc `messages` từng mẫu | **PASS** |
| Toàn vẹn mã băm SHA256 | Khớp 100% với `sft_data_manifest.json` | Hashlib SHA256 độc lập | **PASS** |

---

## 4. Caveats (Các điểm lưu ý & Giả định)

1. **Ngưỡng Token 383/384:**
   - Mẫu dài nhất đạt 383 tokens, rất sát ngưỡng 384 tokens. Khi cấu hình SFT Trainer ở Milestone 3, bắt buộc phải đặt `max_seq_length = 384` (hoặc `model_max_length = 384`) để không làm mất phần đuôi câu lệnh SQL.
2. **Kích thước tập huấn luyện SFT:**
   - Tập huấn luyện SFT gồm 142 mẫu chất lượng cao, đã được execution-verified nghiêm ngặt. Đây là tập dữ liệu cô đọng dành riêng cho fallback domain. Cần thiết lập số epoch (ví dụ: 3 - 5 epochs) và learning rate phù hợp để mô hình thích nghi tốt mà không bị overfit.

---

## 5. Conclusion (Kết luận)

- **Quyết định thẩm định:** **APPROVE**.
- Toàn bộ các tiêu chí của Cổng Kiểm Tra 2A (Gate 2A) thuộc Milestone 2 đã hoàn thành trọn vẹn và đạt chuẩn chất lượng xuất sắc.
- Không phát hiện bất kỳ vi phạm liêm chính (integrity violation) nào.
- Bộ dữ liệu `train_sft.jsonl`, `holdout_val.jsonl`, `holdout_questions.jsonl` sẵn sàng 100% để chuyển giao sang Milestone 3 (Huấn luyện QLoRA trên RTX 3050).

---

## 6. Verification Method (Hướng dẫn tái kiểm chứng độc lập)

Bất kỳ thành viên hoặc Orchestrator nào cũng có thể kiểm chứng lại kết luận trên thông qua các lệnh sau:

```powershell
# 1. Chạy xác minh M2 outputs tiêu chuẩn
Set-Location "D:\Github\Zalo AI Challenge"
& "D:\Github\Zalo AI Challenge\.venv\Scripts\python.exe" scratch/verify_m2_outputs.py

# 2. Chạy thẩm định đối nghịch độc lập (100% mẫu)
& "D:\Github\Zalo AI Challenge\.venv\Scripts\python.exe" "D:\Github\Zalo AI Challenge\scratch\adversarial_audit_reviewer_m2_iter2.py"

# 3. Chạy script thẩm định Reviewer 2
& "D:\Github\Zalo AI Challenge\.venv\Scripts\python.exe" scratch/audit_m2_reviewer.py
```
Điều kiện vô hiệu hóa kết luận (Invalidation Conditions): Bất kỳ câu lệnh nào ở trên trả về exit code khác 0, hoặc phát hiện store overlap > 0.0%, hoặc token length > 384.
