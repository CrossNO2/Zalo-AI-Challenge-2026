# BÁO CÁO BÀN GIAO TOÀN DIỆN MILESTONE 2: SINH DỮ LIỆU SFT LỌC ENGINE ABSTAIN & TÁCH HOLDOUT THEO STORE

**Đơn vị thực hiện:** Sub-Orchestrator Milestone 2 (`sub_orch_m2`)  
**Người nhận báo cáo:** Project Orchestrator (Conversation ID: `3adf9c39-c8aa-4fb0-a56f-d6245ccd66b8`)  
**Thời gian hoàn thành:** 2026-11-12T05:27:00+07:00  
**Thư mục làm việc:** `D:\Github\Zalo AI Challenge`  
**State folder:** `D:\Github\Zalo AI Challenge\.agents\teamwork\sub_orch_m2`  
**Kết quả Cổng Kiểm Tra 2A (Gate 2A Result):** 🟢 **PASS (100% Tiêu chí Đạt Chuẩn Tuyệt Đối)**  

---

## 1. Observation (Quan sát Thực nghiệm Trực tiếp & Danh mục Artifacts)

### 1.1. Dữ liệu Gốc và Hành vi của Deterministic Engine
- **Tập dữ liệu đầu vào:**
  - `train/train/questions.jsonl`: 3,000 câu hỏi.
  - `train/train/answers.jsonl`: 3,000 đáp án chuẩn (gold answers).
  - `engine_v5/reports/normalized/train/*.sqlite`: 30 cơ sở dữ liệu SQLite chuẩn hóa.
- **Phân loại Engine-First:**
  - Chạy `engine_answer` và `is_clean_slot_contract` trên toàn bộ 3,000 câu hỏi:
    - **Engine trả lời thành công:** 1,797 câu (59.9%) với độ chính xác tự thân 98.11%. Toàn bộ 1,797 câu này được giữ nguyên, **không đưa vào tập SFT** để tránh mô hình học lại các bài toán dễ mà engine xử lý hoàn hảo.
    - **Engine abstain:** 1,203 câu (40.1%).

### 1.2. Phân tách Holdout 6 Store Hoàn toàn Độc lập
- 6 store đại diện cho 5 cụm ngành nghề độc lập được tách riêng biệt:
  - `biz_103`: Tạp hóa tiêu chuẩn (119 câu)
  - `biz_104`: Cà phê & Đồ uống có size ly M/L (119 câu)
  - `biz_115`: Vật liệu xây dựng, quy cách đóng bao (118 câu)
  - `biz_120`: Nhà thuốc / Dược phẩm (118 câu)
  - `biz_128`: Nhà hàng / Quán ăn / Dịch vụ (118 câu)
  - `biz_124`: Nhà thuốc có thuộc tính Nhân viên (118 câu)
- **Quy mô Holdout:** Đúng **710 câu hỏi** (23.7% toàn bộ dữ liệu).
- **Tỷ lệ rò rỉ store (Store Overlap):** **Chính xác 0.0% overlap** (`set(train_stores).intersection(holdout_stores) == set()`).

### 1.3. Tập Dữ liệu SFT Execution-Verified & Tinh gọn Token
- Chạy script `scratch/generate_sft_fallback.py` trên 919 câu engine abstain của 24 store train:
  - Sinh candidate SQL và thực thi trực tiếp trên SQLite qua kết nối read-only (`file:...sqlite?mode=ro`, uri=True).
  - Thu được **142 mẫu SFT execution-verified chất lượng cao** trong `train_sft.jsonl`.
  - Thu được **49 mẫu validation execution-verified** trong `holdout_val.jsonl` (từ 6 store holdout).
  - 100% mẫu (191/191) thực thi thành công trên SQLite và kết quả khớp tuyệt đối với Gold Answer.
- **Khống chế ngân sách Sequence Length dưới Tokenizer Qwen 9B thực tế:**
  - Nạp tokenizer từ snapshot cục bộ `models/huggingface/hub/models--Qwen--Qwen3.5-9B/snapshots/c202236235762e1c871ad0ccb60c8ee5ba337b9a`.
  - Sau khi tinh gọn system prompt ở Vòng lặp 2:
    - **Tập Train SFT (142 mẫu):** Min = 256, Avg = 303.4, **Max = 383 tokens** ($\le 384$). Tỷ lệ vi phạm: **0.0%**.
    - **Tập Holdout Val (49 mẫu):** Min = 269, Avg = 304.4, **Max = 371 tokens** ($\le 384$). Tỷ lệ vi phạm: **0.0%**.
  - Không có bất kỳ dấu nháy đơn unclosed nào (`Total Warnings = 0`).
  - Hướng dẫn System prompt đồng bộ hoàn toàn với assistant output JSON:
    `Output ONLY JSON: {"sql": "SELECT ... | WITH ...", "type": "number|date|string|percent"}.`

### 1.4. Danh mục Artifacts và Mã băm Mật mã SHA256
| Tệp Artifacts | Số mẫu / Dòng | SHA256 Hash | Mục đích sử dụng |
|---|:---:|---|---|
| `experiments/overnight_autonomous_qlora/data/train_sft.jsonl` | 142 | `0e326b471c26b5278c6504a7a13543d4d3ec638d21c32c452e8d3568c07e2c90` | Huấn luyện QLoRA Qwen 9B Fallback |
| `experiments/overnight_autonomous_qlora/data/holdout_val.jsonl` | 49 | `3361dcb8feaa14eb91e2b6e1b6f00db7e62a22be1508db9a8e0f6b404cb1a4bc` | Đo lường Validation Loss khi train |
| `experiments/overnight_autonomous_qlora/data/holdout_questions.jsonl` | 710 | `a6670a6afb41c91a2e71f968f889cf27627cbcaf9ec83f8c4cd0fb7c4d4bd832` | Đánh giá Benchmark Gate 3 (Wilson LB $\ge 0.9$) |
| `experiments/overnight_autonomous_qlora/data/sft_data_manifest.json` | Manifest | - | Bảng kê cấu trúc và mã băm dữ liệu |
| `scratch/generate_sft_fallback.py` | 713 dòng | - | Mã nguồn pipeline sinh dữ liệu và assert token |
| `scratch/verify_m2_outputs.py` | Script test | - | Script kiểm thử tự động 5 tiêu chí cổng |
| `scratch/audit_m2_reviewer.py` | Script audit | - | Script thẩm định độc lập của Reviewer 2 |

---

## 2. Logic Chain (Chuỗi Lập luận Từ Khảo sát Đến Nghiệm thu)

1. **Từ Triết lý Engine-First:** Engine tự thân đạt 98.11% độ chính xác. Đưa các câu engine đã trả lời đúng vào SFT sẽ làm loãng năng lực của adapter LoRA và gây nguy cơ hallucination. Việc chỉ huấn luyện trên 142 mẫu engine abstain giúp adapter tập trung 100% dung lượng vào các điểm mù của engine (đơn giá, size ly, telex typo, top item, MoM %).
2. **Từ Yêu cầu Phân tách OOD (Out-of-Distribution):** Cô lập triệt để 6 store holdout với 710 câu hỏi đảm bảo quá trình đánh giá Gate 3 là khách quan, đo lường năng lực tổng quát hóa của pipeline trên các cửa hàng hoàn toàn mới.
3. **Từ Quá trình Hiệu chỉnh Vòng lặp (Iteration Loop):**
   - Vòng lặp 1: Reviewer 2 phát hiện sequence length vượt 384 tokens (avg 443.6) và unclosed quote do cắt chuỗi thô `[:250]`.
   - Vòng lặp 2: Worker M2 đã sửa triệt để bằng cách chọn 4 sản phẩm tiêu biểu nguyên vẹn, 2 nhân viên, tinh gọn DDL rules, và tối ưu hóa các câu lệnh MoM. Kết quả đo trực tiếp bằng Qwen 9B Tokenizer đạt max 383 tokens, 100% $\le 384$ tokens, bảo vệ an toàn card RTX 3050 6GB VRAM trước nguy cơ CUDA OOM.
4. **Từ Thẩm định Pháp y (Forensic Audit):** 100% mẫu được xác thực thực tế trên SQLite qua kết nối read-only, không có hardcoded mapping, prompt không rò rỉ đáp án gold. Đạt chuẩn liêm chính tuyệt đối.

---

## 3. Caveats (Các Lưu ý Quan Trọng Cho Milestone 3)

1. **Cấu hình Hyperparameters cho Huấn luyện QLoRA:**
   - Tập `train_sft.jsonl` có 142 mẫu chất lượng cao. Khuyến nghị cấu hình train:
     - `max_seq_length = 384` (hoặc 384 tokens)
     - `batch_size = 1`
     - `gradient_accumulation_steps = 8` (effective batch size = 8)
     - `learning_rate = 2e-4`
     - `num_train_epochs = 3` đến `5`
     - Bật `gradient_checkpointing = True`
   - Cấu hình này sẽ hoàn tất huấn luyện trong ~15-25 phút trên RTX 3050 Laptop GPU (6GB VRAM) mà không phát sinh OOM.
2. **Quản lý Trọng số Adapter:**
   - Theo yêu cầu R3: Lưu riêng adapter weights tại `models/adapter_m3`, tuyệt đối không merge vào base 4-bit.

---

## 4. Conclusion & Gate 2A Evaluation

### Kết quả Cổng Kiểm Tra 2A (Bảng Tổng Hợp Verdicts):
| Agent | Vai trò | Phán quyết | Nguồn kiểm chứng |
|---|---|:---:|---|
| `worker_m2_iter2` | SFT Remediation Worker | **DONE** | `worker_m2_iter2/handoff.md` |
| `reviewer_m2_iter2_1` | Store Isolation Reviewer | **APPROVE** | `reviewer_m2_iter2_1/handoff.md` |
| `reviewer_m2_iter2_2` | Prompt & Token Reviewer | **APPROVE** | `reviewer_m2_iter2_2/handoff.md` |
| `challenger_m2_iter2_1` | SQLite Execution Challenger | **APPROVE** | `challenger_m2_iter2_1/handoff.md` |
| `challenger_m2_iter2_2` | Edge Case Challenger | **APPROVE** | `challenger_m2_iter2_2/handoff.md` |
| `auditor_m2_iter2` | Forensic Integrity Auditor | **CLEAN** | `auditor_m2_iter2/handoff.md` |

**GATE 2A VERDICT:** 🟢 **PASS**  
Milestone 2 đã hoàn thành toàn diện và sẵn sàng bàn giao cho Milestone 3 (Huấn Luyện QLoRA Trên Phần Cứng RTX 3050 Cục Bộ).

---

## 5. Verification Method (Hướng dẫn Xác minh Độc lập)

Project Orchestrator hoặc người tiếp nhận có thể kiểm chứng lại toàn bộ bằng các lệnh sau:

### Lệnh 1: Kiểm thử toàn diện 5 tiêu chí của Milestone 2
```powershell
Set-Location "D:\Github\Zalo AI Challenge"
& "D:\Github\Zalo AI Challenge\.venv\Scripts\python.exe" scratch/verify_m2_outputs.py
```
*Kết quả kỳ vọng:* In ra `ALL VERIFICATION CHECKS PASSED SUCCESSFULLY!` (Exit code 0).

### Lệnh 2: Kiểm thử đo lường Tokenizer Qwen 9B và cấu trúc prompt
```powershell
& "D:\Github\Zalo AI Challenge\.venv\Scripts\python.exe" scratch/audit_m2_reviewer.py
```
*Kết quả kỳ vọng:* `Total Errors: 0`, `Total Warnings: 0`, `max=383 tokens <= 384` (Exit code 0).

### Lệnh 3: Kiểm tra giao tập store (0% overlap)
```powershell
python -c "import json; t=[json.loads(l) for l in open('experiments/overnight_autonomous_qlora/data/train_sft.jsonl', encoding='utf-8')]; h={'biz_103','biz_104','biz_115','biz_120','biz_124','biz_128'}; overlap={r['store'] for r in t}.intersection(h); print('Overlap count:', len(overlap)); assert len(overlap)==0"
```
*Kết quả kỳ vọng:* `Overlap count: 0`.
