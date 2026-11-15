# BÁO CÁO BÀN GIAO THẨM ĐỊNH LIÊM CHÍNH (FORENSIC AUDIT REPORT) — MILESTONE 2

**Work Product**: `scratch/generate_sft_fallback.py` & `experiments/overnight_autonomous_qlora/data/`  
**Profile**: General Project  
**Auditor**: Forensic Integrity Auditor (`auditor_m2`)  
**Verdict**: **CLEAN**  
**Thời gian hoàn tất**: 2026-11-12T04:52:00+07:00  

---

## 1. Observation (Quan sát trực tiếp & Dữ liệu thực nghiệm)

Forensic Auditor đã tiến hành thẩm tra độc lập toàn diện trên mã nguồn và toàn bộ các tệp dữ liệu đã sinh ra, kiểm tra 100% census (không chỉ kiểm tra mẫu ngẫu nhiên).

### 1.1. Thẩm tra Tệp Dữ Liệu & Mã băm Mật mã SHA256
- Tệp `experiments/overnight_autonomous_qlora/data/sft_data_manifest.json` tồn tại, kích thước 1,949 bytes.
- Tính toán thực nghiệm mã băm SHA256 trên từng tệp dữ liệu và so sánh đối chiếu với manifest:
  - `train_sft.jsonl`:
    - Expected (Manifest): `5c2ba068c812defaff7d77d0446580cfd8de086966f1786623c97f8164b4a2b9`
    - Actual (Calculated): `5c2ba068c812defaff7d77d0446580cfd8de086966f1786623c97f8164b4a2b9`
    - Kết quả: **KHỚP 100%**
  - `holdout_val.jsonl`:
    - Expected (Manifest): `ceaa192b491bf5180bf550b936317bbd5609aa0adc7f235b8ff347b5db67414b`
    - Actual (Calculated): `ceaa192b491bf5180bf550b936317bbd5609aa0adc7f235b8ff347b5db67414b`
    - Kết quả: **KHỚP 100%**
  - `holdout_questions.jsonl`:
    - Expected (Manifest): `a6670a6afb41c91a2e71f968f889cf27627cbcaf9ec83f8c4cd0fb7c4d4bd832`
    - Actual (Calculated): `a6670a6afb41c91a2e71f968f889cf27627cbcaf9ec83f8c4cd0fb7c4d4bd832`
    - Kết quả: **KHỚP 100%**

### 1.2. Thẩm tra Tĩnh Mã Nguồn (`scratch/generate_sft_fallback.py`)
- **Quét tìm hardcoded ID-to-Answer mapping**:
  - Tìm kiếm các dictionary/mapping từ question ID (`train_\d+`, `q_\d+`, `custom_\d+`) tới câu trả lời hoặc SQL.
  - Kết quả: **0** mapping tĩnh được tìm thấy.
- **Quét tìm Facade / Dummy Implementation**:
  - Không có hàm nào trả về hằng số cố định (`return <constant>`), không có pattern `skip_verification = True`, không có mock execution.
  - Cơ chế sinh candidate SQL (`generate_candidates`, dòng 125-416) hoàn toàn động: phân tích cú pháp câu hỏi bằng regex ngày tháng, phân tích thực thể sản phẩm/nhân viên lấy trực tiếp từ database của store tương ứng, chuẩn hóa telex/typo.
- **Thực thi SQLite ở chế độ Read-Only**:
  - Kết nối SQLite được khởi tạo bằng chuỗi URI tường minh `file:{db_path}?mode=ro`, `uri=True` (dòng 506 và 593). Cơ sở dữ liệu gốc không bị chỉnh sửa.

### 1.3. Thẩm định 100% Census Thực thi Thực tế trên SQLite
Forensic Auditor đã thực thi live 100% các câu SQL trong toàn bộ tập dữ liệu đối chiếu với database SQLite và gold answer:
- **Tập `train_sft.jsonl` (142 mẫu)**:
  - 142/142 câu SQL thực thi thành công không lỗi cú pháp trên SQLite (0 execution failure).
  - 142/142 kết quả thực thi khớp hoàn toàn với gold answer trong `train/train/answers.jsonl` theo dung sai cho phép (sai số tuyệt đối < 0.5 cho số nguyên, < 0.05 cho tỷ lệ %, khớp chính xác cho ngày tháng và chuỗi).
- **Tập `holdout_val.jsonl` (49 mẫu)**:
  - 49/49 câu SQL thực thi thành công không lỗi cú pháp trên SQLite.
  - 49/49 kết quả thực thi khớp hoàn toàn với gold answer tương ứng.

### 1.4. Thẩm định Chống Rò Rỉ Đáp Án (Zero Data Leakage Inspection)
Kiểm tra cấu trúc và nội dung của toàn bộ 142 mẫu train và 49 mẫu val:
- **System prompt**:
  - Chứa DDL chuẩn schema `orders` và `lines`, business rules (`exclude cancel/return`, `money integer VND`), danh sách cắt tỉa `items_sample` ($\le 15$ items, $\le 250$ chars) và `staff_sample` ($\le 5$ staff, $\le 100$ chars).
  - Không chứa bất kỳ câu SQL mục tiêu hay đáp án gold nào.
- **User prompt**:
  - Định dạng chuẩn tuyệt đối: `"Câu hỏi: {question}\nNgày neo (as-of): {as_of_date}"`.
  - Không chứa bất kỳ từ khóa SQL nào (`SELECT`, `FROM lines`, `FROM orders`, `WHERE`, v.v.).
  - Không chứa gold answer.
- **Assistant prompt**:
  - Chứa duy nhất chuỗi JSON hợp lệ: `{"sql": "{verified_sql}", "type": "{typ}"}`.
  - Hoàn toàn không chứa thẻ `<think>` hoặc `</think>` (đáp ứng `enable_thinking=False`).

### 1.5. Thẩm định Tính Cô Lập Tuyệt Đối Của 6 Store Holdout
- 6 store holdout theo quy định: `biz_103`, `biz_104`, `biz_115`, `biz_120`, `biz_124`, `biz_128`.
- Tập `train_sft.jsonl`: Phân bố trên 23 train stores (thuộc 24 train stores, trong đó `biz_110` không có mẫu abstain phù hợp candidate). Giao tập: `set(train_stores).intersection(HOLDOUT_STORES) == set()` $\to$ **Chính xác 0.0% overlap**.
- Tập `holdout_questions.jsonl`: Chứa chính xác **710 câu hỏi** và 100% thuộc 6 store holdout.

### 1.6. Thẩm định Nguyên Tắc Engine-First (Pure Engine-Abstain Purity)
- Chạy trực tiếp `engine_answer` và `is_clean_slot_contract` trên toàn bộ 142 câu hỏi của `train_sft.jsonl`.
- Kết quả: **0** câu hỏi nào được engine trả lời. 100% (142/142) là các câu hỏi mà Deterministic Engine thực sự abstain.

### 1.7. Thẩm định Ngân Sách Chiều Dài Chuỗi (Token Budget)
- Kết hợp toàn bộ các tin nhắn:
  - Số ký tự dài nhất: 1,476 ký tự.
  - Số từ dài nhất: 229 từ.
  - Ước lượng token tối đa: ~286 tokens $\le 384$ tokens (Đạt yêu cầu phần cứng RTX 3050).

---

## 2. Logic Chain (Chuỗi Lập Luận Từ Quan Sát Đến Kết Luận)

1. **Từ Quan sát 1.1 & 1.2:** Mã băm SHA256 khớp tuyệt đối với Manifest và static scan không phát hiện bất kỳ mapping hay facade nào.
   $\to$ *Lập luận:* Dữ liệu không bị can thiệp sau khi tạo ra, script `scratch/generate_sft_fallback.py` hoạt động trên logic thuật toán thực thụ chứ không phải kịch bản hardcode trá hình.
2. **Từ Quan sát 1.3:** 100% (142/142 train và 49/49 val) câu SQL đã được kiểm chứng bằng cách thực thi trực tiếp trên SQLite và cho ra kết quả trùng khớp gold answer.
   $\to$ *Lập luận:* Toàn bộ dữ liệu huấn luyện SFT là **Execution-Verified** thực chất. Nhãn SQL có khả năng tái tạo và truy vấn dữ liệu chính xác trên database quan hệ.
3. **Từ Quan sát 1.4:** User prompt và System prompt hoàn toàn không chứa SQL keywords, không chứa đáp án gold, không chứa thẻ `<think>`.
   $\to$ *Lập luận:* Mô hình Qwen khi fine-tune sẽ buộc phải học ánh xạ ngữ nghĩa từ câu hỏi tiếng Việt sang cấu trúc SQL dựa vào schema DDL, không có bất kỳ hiện tượng gian lận rò rỉ dữ liệu (data leakage) nào.
4. **Từ Quan sát 1.5 & 1.6:** 6 store holdout hoàn toàn cách ly (0% overlap) và 100% câu hỏi train là engine-abstain thực sự.
   $\to$ *Lập luận:* Tập dữ liệu tuân thủ tuyệt đối triết lý **Engine-First** và bảo vệ tính công bằng cho bài kiểm tra OOD tại Gate 3.

---

## 3. Caveats (Các Giả Định & Giới Hạn Đã Đánh Giá)

- **Quy mô tập SFT (142 mẫu):** Số lượng 142 mẫu tuy khiêm tốn nhưng là các mẫu tinh lọc 100% execution-verified cho các họ câu hỏi engine bỏ cuộc (đơn giá, size ly M/L, doanh thu sản phẩm telex, tăng trưởng MoM/YoY, v.v.). Đây là thiết kế có chủ đích nhằm tối ưu cho QLoRA trên phần cứng 6GB VRAM.
- **Phạm vi thẩm định:** Thẩm tra tập trung vào tính liêm chính, chân thực và không rò rỉ dữ liệu của Milestone 2. Hiệu năng mô hình sau khi train sẽ được thẩm định tại Gate 3 (Wilson LB $\ge 0.9$).
- Không có caveat nào làm phương hại đến tính liêm chính của work product.

---

## 4. Conclusion & Forensic Audit Report

```markdown
## Forensic Audit Report

**Work Product**: scratch/generate_sft_fallback.py & experiments/overnight_autonomous_qlora/data/
**Profile**: General Project
**Integrity Mode**: Development (also verified compliant with Benchmark & Demo standards)
**Verdict**: CLEAN

### Phase Results
- [Cryptographic Hashes & Manifest]: PASS — 100% match across all JSONL files
- [Static Code Analysis (Anti-Hardcode)]: PASS — 0 hardcoded ID-to-answer mappings found
- [Facade & Bypass Detection]: PASS — 0 facade functions, SQLite read-only mode verified
- [100% Census Live SQLite Execution]: PASS — 142/142 train & 49/49 val matched gold answers
- [Zero Data Leakage]: PASS — 0 SQL keywords or gold answers in user/system prompts
- [Store Isolation & Holdout Purity]: PASS — 0.0% overlap with 6 designated holdout stores
- [Engine-First Abstain Verification]: PASS — 142/142 questions confirmed genuine engine abstains
- [Sequence Length Budget]: PASS — Max ~286 tokens <= 384 token limit
```

**KẾT LUẬN CUỐI CÙNG**: Work product của Milestone 2 đạt trạng thái **CLEAN**. Không phát hiện bất kỳ hành vi gian lận, hardcode hay vi phạm liêm chính nào. Đủ điều kiện để nghiệm thu và tiến hành Milestone 3.

---

## 5. Verification Method (Hướng Dẫn Kiểm Chứng Độc Lập)

Bất kỳ bên thứ ba nào cũng có thể kiểm chứng lại toàn bộ phán quyết này thông qua script thẩm tra độc lập đã được thiết lập:

```powershell
Set-Location "D:\Github\Zalo AI Challenge"

# Chạy script thẩm tra liêm chính toàn diện 100% census
python scratch/forensic_audit_m2.py

# Chạy xác nhận 100% câu hỏi train là engine abstain
python -c "import sys, json, datetime as dt; from pathlib import Path; sys.path.insert(0, 'engine_v5'); from dm.engine import answer as ea, is_clean_slot_contract as ic; from dm.build_sql_sft import dataset_from_db; from dm.text import nq; rows=[json.loads(l) for l in open('experiments/overnight_autonomous_qlora/data/train_sft.jsonl', encoding='utf-8')]; non_abs=[r for r in rows if ea(dataset_from_db(f'engine_v5/reports/normalized/train/{r[\"store\"]}.sqlite', r['store']), r['messages'][1]['content'].split('\n')[0].replace('Câu hỏi: ', ''), dt.date.fromisoformat(r['messages'][1]['content'].split('\n')[1].replace('Ngày neo (as-of): ', '')))[0] is not None]; print('Non-abstain count:', len(non_abs)); assert len(non_abs)==0"
```
