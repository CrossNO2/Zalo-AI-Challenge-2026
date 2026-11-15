# BÁO CÁO THẨM ĐỊNH LIÊM CHÍNH VÒNG LẶP 2 (FORENSIC INTEGRITY AUDIT REPORT) — MILESTONE 2

**Kiểm toán viên (Auditor):** Forensic Integrity Auditor Iteration 2 (`auditor_m2_iter2`)  
**Người nhận (Recipient):** Sub-Orchestrator Milestone 2 (`03e15a8d-ca6a-43a5-8ac3-c478a1fe324e`)  
**Thời gian hoàn thành:** 2026-11-12T05:25:30+07:00  
**Thư mục làm việc:** `D:\Github\Zalo AI Challenge`  
**Thư mục state:** `D:\Github\Zalo AI Challenge\.agents\teamwork\auditor_m2_iter2`  
**Chế độ liêm chính (Integrity Mode):** Development / Benchmark Strict  
**Phán quyết liêm chính (Verdict):** ✅ **CLEAN (0 Integrity Violations)**  

---

## 1. Observation (Quan sát trực tiếp & Bằng chứng thực nghiệm độc lập)

Kiểm toán viên đã trực tiếp chạy script kiểm toán pháp y toàn diện độc lập `scratch/forensic_audit_m2_iter2.py`, rà soát cú pháp AST, kiểm tra 100% census thực thi SQLite, đo đạc trực tiếp trên Tokenizer Qwen 9B thực tế, và đối soát mã băm SHA256.

### 1.1. Thẩm định Mã Nguồn (`scratch/generate_sft_fallback.py`)
- **AST Parsing:** Phân tích cây cú pháp Python (`ast.parse`) thành công 100%, không phát sinh lỗi cú pháp hay các cấu trúc mã độc.
- **Quét Hardcoded ID Mappings:** Tìm kiếm regex `['"](?:train_\d+|q_\d+|custom_\d+)['"]\s*:\s*['"].*?['"]` trả về **đúng 0 mẫu** (không có bất kỳ bảng tra cứu cứng nào từ ID câu hỏi sang đáp án hay SQL).
- **Quét Dummy / Facade / Mock Implementation:**
  - Không có mẫu bypass (`return True # bypass`, `skip_verification = True`, v.v.).
  - Không có hàm mock execute hay fake sqlite (`mock_execute`, `fake_sqlite`).
- **Xác thực Cơ chế Sinh Truy vấn:** Hàm `generate_candidates()` tổng hợp câu truy vấn SQL hoàn toàn động dựa trên quy tắc phân tích từ khóa câu hỏi, xử lý telex (`fix_telex_str`), bóc tách ngày tháng, đối chiếu thực thể `items` và `staff` trích xuất thực tế từ cơ sở dữ liệu SQLite của từng cửa hàng.
- **Bảo mật SQLite Read-Only:** Kết nối tới các file database SQLite tại dòng 521 và 608 được thực thi nghiêm ngặt qua URI: `sqlite3.connect(f"file:{db_path}?mode=ro", uri=True)`.

### 1.2. Thẩm định Xác Thực Thực Thi Trên SQLite (100% Census Execution Verification)
Kiểm toán viên đã độc lập nạp toàn bộ 191 mẫu dữ liệu đã sinh và thực thi trực tiếp trên các cơ sở dữ liệu `engine_v5/reports/normalized/train/*.sqlite`:
- **Tập Train SFT (142 mẫu):**
  - Thực thi thành công trên SQLite: **142 / 142 (100.0%)**, 0 lỗi cú pháp SQL.
  - So khớp với Gold Answer (`train/train/answers.jsonl`): **142 / 142 (100.0%)** khớp tuyệt đối (sai số số học < 0.5 cho number, < 0.05 cho percent, chuỗi không phân biệt hoa thường, ngày tháng chuẩn ISO).
- **Tập Holdout Val (49 mẫu):**
  - Thực thi thành công trên SQLite: **49 / 49 (100.0%)**, 0 lỗi cú pháp SQL.
  - So khớp với Gold Answer: **49 / 49 (100.0%)** khớp tuyệt đối.
- **Tổng cộng cả 2 tập:** **191 / 191 (100.0%)** mẫu đều là kết quả thực thi chân thực từ SQLite, không có bất kỳ kết quả giả mạo nào.

### 1.3. Thẩm định Chống Rò Rỉ Đáp Án (Zero Data Leakage & Prompt Integrity)
Kiểm tra từng trường dữ liệu trong `messages` của 100% các mẫu:
- **System Prompt:**
  - Không chứa câu lệnh target SQL của mẫu (`v_sql not in sys_prompt`).
  - Không chứa bất kỳ thẻ `<think>` hay `</think>`.
  - Toàn bộ dấu nháy đơn trong `items_sample=[...]` và `staff_sample=[...]` đều có cặp đóng/mở chuẩn xác: **0 unclosed single quotes** (loại bỏ triệt để cảnh báo unclosed quotes ở Iteration 1).
- **User Prompt:**
  - Khớp 100% với format chuẩn: `Câu hỏi: {question}\nNgày neo (as-of): {as_of_date}`.
  - Tuyệt đối không chứa target SQL, không chứa từ khóa SQL (`SELECT`, `FROM lines`, `FROM orders`), không bị chèn đáp án gold.
- **Assistant Prompt:**
  - 100% định dạng JSON hợp lệ: `{"sql": "...", "type": "number|date|string|percent"}`.
  - Tuyệt đối không chứa thẻ suy nghĩ `<think>`.

### 1.4. Thẩm định Ngân Sách Sequence Length Dưới Tokenizer Qwen 9B Thực Tế
Nạp trực tiếp `AutoTokenizer` từ snapshot cục bộ `models/huggingface/hub/models--Qwen--Qwen3.5-9B/snapshots/c202236235762e1c871ad0ccb60c8ee5ba337b9a`:
- **Train SFT (142 mẫu):** Min = 256 tokens, Avg = 303.4 tokens, **Max = 383 tokens** ($\le 384$).
- **Holdout Val (49 mẫu):** Min = 269 tokens, Avg = 304.4 tokens, **Max = 371 tokens** ($\le 384$).
- **Số mẫu vi phạm ngưỡng 384 tokens:** **0 / 191 (0.0%)**.

### 1.5. Thẩm định Tính Chân Thực của Engine Abstain & Phân Lập Store Holdout
- **Engine Abstain Exclusivity:** Độc lập chạy lại `engine_v5/dm/engine.py:answer` trên 142 mẫu trong `train_sft.jsonl`. Kết quả: **142 / 142 mẫu** đều được xác nhận là Deterministic Engine thực sự abstain (`val is None` hoặc bị gate/slot contract từ chối). Tuyệt đối không đưa các câu engine đã trả lời đúng vào SFT.
- **Store Holdout Isolation (0% Overlap):**
  - Tập `train_sft.jsonl` chứa 23 cửa hàng thuộc danh sách 24 cửa hàng train.
  - 6 cửa hàng holdout (`biz_103`, `biz_104`, `biz_115`, `biz_120`, `biz_124`, `biz_128`) hoàn toàn không xuất hiện trong `train_sft.jsonl` (Overlap = 0).
  - Tập `holdout_questions.jsonl` chứa đúng 710 câu hỏi thuộc trọn vẹn 6 cửa hàng holdout.

### 1.6. Thẩm định Toàn Vẹn Tệp Dữ Liệu & Mã Băm SHA256
Đối soát mã băm tính toán trực tiếp với `sft_data_manifest.json`:
- `train_sft.jsonl`:
  - Expected: `194f986ee9a82cb224295dc8e62f6b4feb04e45b47cb9e79b5a12f71c03c0c95`
  - Actual:   `194f986ee9a82cb224295dc8e62f6b4feb04e45b47cb9e79b5a12f71c03c0c95` => **MATCH**
- `holdout_val.jsonl`:
  - Expected: `f1bb968544b59e2c98764c31cba4621ad5b21c6e747bee0f4d3b25ef8a2e95c1`
  - Actual:   `f1bb968544b59e2c98764c31cba4621ad5b21c6e747bee0f4d3b25ef8a2e95c1` => **MATCH**
- `holdout_questions.jsonl`:
  - Expected: `da8a2df2b927fda6bdd1434e5d220333a903a312cd14f9048561814265049846`
  - Actual:   `da8a2df2b927fda6bdd1434e5d220333a903a312cd14f9048561814265049846` => **MATCH**

---

## 2. Logic Chain (Chuỗi lập luận dẫn tới phán quyết)

1. **Từ Quan sát 1.1:** Mã nguồn không chứa bất kỳ cơ chế gian lận, không hardcode kết quả, không sử dụng facade return. Các truy vấn được tạo ra hoàn toàn dựa trên logic tổng hợp động và trích xuất thực thể từ database.
2. **Từ Quan sát 1.2:** Tất cả 191 câu lệnh SQL (142 train + 49 val) được kiểm toán viên thực thi độc lập trên cơ sở dữ liệu SQLite cục bộ và cho ra kết quả khớp 100% với Gold Answer. Điều này chứng minh tính xác thực thực thi (Authentic Execution Verification) là có thật và đáng tin cậy.
3. **Từ Quan sát 1.3:** Kiểm tra từng trường nội dung chứng minh không có sự rò rỉ target SQL hay đáp án gold vào System Prompt hoặc User Prompt. Dữ liệu huấn luyện hoàn toàn sạch (Zero Leakage).
4. **Từ Quan sát 1.4:** Đo đạc bằng Tokenizer chính thức của Qwen 9B chứng minh 100% mẫu đều $\le 384$ tokens (max = 383 tokens). Khắc phục triệt để lỗi vượt ngân sách 384 tokens ở Iteration 1 mà không làm mất tính toàn vẹn của DDL hay câu lệnh SQL.
5. **Từ Quan sát 1.5:** 100% mẫu train SFT đến từ các câu engine abstain thực tế. Phân lập cửa hàng đạt 0% overlap, bảo vệ tính toàn vẹn OOD cho tập holdout.
6. **Từ Quan sát 1.6:** Mã băm SHA256 trên đĩa khớp 100% với manifest, chứng minh không có sự can thiệp hay sửa đổi ngoài luồng sau khi pipeline hoàn tất.
7. **Kết luận suy ra:** Toàn bộ work product của Milestone 2 Iteration 2 đạt tiêu chuẩn liêm chính cao nhất, không vi phạm bất kỳ điều cấm nào trong quy tắc kiểm toán pháp y.

---

## 3. Caveats (Các điểm lưu ý & Giới hạn phạm vi)

1. **Cận trên Token Budget:** Mẫu dài nhất đạt 383 tokens (rất sát ngưỡng trần 384 tokens). Sub-Orchestrator và Worker phụ trách huấn luyện QLoRA ở Milestone 3 cần thiết lập tham số `max_seq_length = 384` trong cấu hình Trainer để tránh bị cắt cụt (truncate) 1-2 token cuối.
2. **Không chỉnh sửa mã nguồn:** Đúng theo vai trò kiểm toán viên (Auditor-only), kiểm toán viên không chỉnh sửa bất kỳ dòng mã nào trong mã nguồn dự án, chỉ tạo script kiểm toán độc lập `scratch/forensic_audit_m2_iter2.py` để thẩm định và xuất báo cáo.

---

## 4. Conclusion (Báo cáo Thẩm định Pháp y & Phán quyết Cuối cùng)

```markdown
## Forensic Audit Report

**Work Product**: SFT Data Generation Pipeline & Artifacts (Milestone 2 Iteration 2)
  - `scratch/generate_sft_fallback.py`
  - `experiments/overnight_autonomous_qlora/data/train_sft.jsonl`
  - `experiments/overnight_autonomous_qlora/data/holdout_val.jsonl`
  - `experiments/overnight_autonomous_qlora/data/holdout_questions.jsonl`
  - `experiments/overnight_autonomous_qlora/data/sft_data_manifest.json`
**Profile**: General Project
**Verdict**: CLEAN

### Phase Results
- [Phase 1: Source AST & Anti-Cheating Analysis]: PASS — 0 hardcoded maps, 0 facades, mode=ro enforced
- [Phase 2: 100% Census SQLite Execution]: PASS — 191/191 executed and matched Gold Answers (100.0%)
- [Phase 3: Zero Data Leakage & Prompt Purity]: PASS — 0 SQL/answer leakage, 0 unclosed quotes, 0 <think> tags
- [Phase 4: Tokenizer Sequence Budget]: PASS — Max 383 tokens <= 384 under actual Qwen 9B Tokenizer
- [Phase 5: Data Manifest & Cryptographic Hashes]: PASS — 100% SHA256 match
- [Phase 6: Engine Abstain Exclusivity]: PASS — 142/142 verified engine abstain queries
- [Phase 7: Store Holdout Isolation]: PASS — 0% store overlap, 710 pure holdout questions
```

**Phán quyết Nhị phân:** **CLEAN** — Đề xuất Sub-Orchestrator phê duyệt hoàn tất Cổng kiểm tra Gate 2A và cho phép chuyển tiếp sang Milestone 3 (Huấn luyện QLoRA trên phần cứng RTX 3050).

---

## 5. Verification Method (Phương pháp Tái Kiểm tra Độc lập)

Để tái kiểm tra độc lập các kết luận trên, thực hiện lệnh sau trong PowerShell:

```powershell
# Chạy script kiểm toán pháp y độc lập của Auditor Iteration 2
& "D:\Github\Zalo AI Challenge\.venv\Scripts\python.exe" "D:\Github\Zalo AI Challenge\scratch\forensic_audit_m2_iter2.py"

# Kiểm tra mã băm SHA256 của các tệp dữ liệu SFT
Get-FileHash -Algorithm SHA256 "D:\Github\Zalo AI Challenge\experiments\overnight_autonomous_qlora\data\*.jsonl"
```

**Điều kiện vô hiệu hóa phán quyết (Invalidation Conditions):**
- Phát hiện bất kỳ mẫu nào trong `train_sft.jsonl` có token length > 384 dưới Tokenizer Qwen 9B.
- Phát hiện bất kỳ câu truy vấn nào thực thi trên SQLite không khớp với Gold Answer.
- Phát hiện mã băm của `train_sft.jsonl` hoặc `holdout_val.jsonl` thay đổi so với `sft_data_manifest.json`.
