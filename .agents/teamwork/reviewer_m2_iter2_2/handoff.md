# BÁO CÁO TÁI THẨM ĐỊNH VÀ PHẢN BIỆN ĐỘC LẬP (REVIEWER & ADVERSARIAL CRITIC) — MILESTONE 2 ITERATION 2

**Người thực hiện:** Reviewer & Adversarial Critic Milestone 2 Iteration 2 (`reviewer_m2_iter2_2`)  
**Người nhận báo cáo:** Sub-Orchestrator Milestone 2 (`03e15a8d-ca6a-43a5-8ac3-c478a1fe324e`)  
**Thời gian hoàn thành:** 2026-11-12T05:25:00+07:00  
**Thư mục làm việc:** `D:\Github\Zalo AI Challenge`  
**Thư mục state:** `D:\Github\Zalo AI Challenge\.agents\teamwork\reviewer_m2_iter2_2`  
**Kết quả thẩm định (Verdict):** 🟢 **APPROVE** (Đồng ý nghiệm thu Milestone 2 và chuyển tiếp sang Milestone 3)

---

## 1. Observation (Quan sát trực tiếp & Bằng chứng thực nghiệm)

Tôi đã thực hiện thẩm định độc lập và kiểm tra phản biện đối kháng (adversarial stress-testing) trên toàn bộ artifacts của Milestone 2 sau khi Worker Iteration 2 thực hiện khắc phục. Quá trình kiểm tra bao gồm chạy script audit của Reviewer Iteration 1 (`scratch/audit_m2_reviewer.py`), script kiểm thử toàn diện (`scratch/verify_m2_outputs.py`), và script kiểm tra đối kháng độc lập mới (`scratch/reviewer_deep_check.py`).

### 1.1. Kết quả kiểm tra việc khắc phục 3 lỗi từ Iteration 1

#### 1. Finding 1 (Sequence Length Budget Qwen 9B Tokenizer <= 384 tokens):
- **Công cụ đo đạc:** Nạp trực tiếp `AutoTokenizer` từ snapshot cục bộ `models/huggingface/hub/models--Qwen--Qwen3.5-9B/snapshots/c202236235762e1c871ad0ccb60c8ee5ba337b9a`.
- **Kết quả đo đạc trên 100% dữ liệu:**
  - **Tập Huấn Luyện Train SFT (`train_sft.jsonl` — 142 mẫu):**
    - Min: **256 tokens**
    - Trung bình (Mean): **303.4 tokens**
    - Trung vị (Median): **297 tokens**
    - Max: **383 tokens** ($\le 384$)
    - Phân bố: $\le 300$ tokens: 84 mẫu (59.2%); 301–330 tokens: 40 mẫu (28.2%); 331–360 tokens: 15 mẫu (10.6%); 361–380 tokens: 2 mẫu (1.4%); 381–384 tokens: đúng 1 mẫu (0.7%); $> 384$ tokens: **0 mẫu (0.0%)**.
  - **Tập Holdout Validation (`holdout_val.jsonl` — 49 mẫu):**
    - Min: **269 tokens**
    - Trung bình: **304.4 tokens**
    - Max: **371 tokens** ($\le 384$)
    - Tỷ lệ vi phạm $> 384$ tokens: **0 / 49 (0.0%)**.
  - **Mẫu dài nhất:** `q_0bfcbccec99e` (Store `biz_123`) dài đúng 383 tokens. Chuỗi kết thúc bằng `... "type": "number"}<|im_end|>\n` đã bao gồm đầy đủ token kết thúc `<|im_end|>` (token ID `248046`). Model Qwen 3.5 không có `bos_token` (`bos_token = None`), do đó chuỗi input hoàn chỉnh không bị phát sinh thêm token nào khác.
  - **Đánh giá:** **100% mẫu tuân thủ nghiêm ngặt ngân sách sequence length $\le 384$ tokens**.

#### 2. Finding 2 (Loại bỏ Unclosed Single Quotes trong `items_sample` & `staff_sample`):
- **Vị trí code:** `scratch/generate_sft_fallback.py:106-112`:
  - `top_items = sorted(raw_items, key=len)[:4]`
  - `items_str = ", ".join(f"'{it}'" for it in top_items)`
  - `staff = (card.get("staff") or [])[:2]`
  - `staff_str = ", ".join(f"'{st}'" for st in staff)`
  - Đã loại bỏ hoàn toàn việc cắt chuỗi thô `[:250]` và `[:100]`.
- **Dữ liệu thực nghiệm qua regex quét 100% mẫu (191 mẫu):**
  - Số lượng unclosed single quotes trong `items_sample`: **0**
  - Số lượng unclosed single quotes trong `staff_sample`: **0**
  - Cảnh báo (Warnings): **0**.
  - 100% chuỗi sản phẩm và nhân viên có cấu trúc cặp nháy đóng/mở `'...'` nguyên vẹn.

#### 3. Finding 3 (Đồng bộ Prompt Instruction và Assistant Output JSON):
- **Vị trí code:** `scratch/generate_sft_fallback.py:116`:
  `Output ONLY JSON: {"sql": "SELECT ... | WITH ...", "type": "number|date|string|percent"}.`
- **Dữ liệu thực nghiệm:**
  - 100% mẫu system prompt chứa chính xác chỉ dẫn JSON trên (0 mẫu lỗi).
  - Phân bổ type thực tế trong assistant hoàn toàn nằm trong tập cho phép: `number`: 151, `string`: 20, `percent`: 19, `date`: 1.
  - 100% câu lệnh SQL bắt đầu bằng `SELECT` (191 mẫu) hoặc `WITH`, không có câu lệnh nào vi phạm cú pháp.

---

### 1.2. Kết quả chạy các công cụ kiểm thử tự động độc lập

1. **Script `scratch/audit_m2_reviewer.py`:**
   - Lệnh thực thi: `& "D:\Github\Zalo AI Challenge\.venv\Scripts\python.exe" "D:\Github\Zalo AI Challenge\scratch\audit_m2_reviewer.py"`
   - Kết quả: Mã thoát `0`.
   - `Total Errors: 0`
   - `Total Warnings: 0`
   - Prompt tokens: min=183, avg=213.8, max=262
   - Full sequence tokens: min=256, avg=303.4, max=383 (PASSED).

2. **Script `scratch/verify_m2_outputs.py`:**
   - Lệnh thực thi: `& "D:\Github\Zalo AI Challenge\.venv\Scripts\python.exe" "D:\Github\Zalo AI Challenge\scratch\verify_m2_outputs.py"`
   - Kết quả: In ra `ALL VERIFICATION CHECKS PASSED SUCCESSFULLY!`, mã thoát `0`.

3. **Script `scratch/reviewer_deep_check.py` (Adversarial stress-test độc lập):**
   - Lệnh thực thi: `& "D:\Github\Zalo AI Challenge\.venv\Scripts\python.exe" "D:\Github\Zalo AI Challenge\scratch\reviewer_deep_check.py"`
   - Kết quả: In ra `ALL ADVERSARIAL CHECKS PASSED WITH FLYING COLORS!`, mã thoát `0`.

---

### 1.3. Thẩm định Zero Data Leakage & Store Isolation

1. **Bảo vệ Zero Data Leakage:**
   - Quét 100% mẫu (142 train + 49 val):
     - Không có bất kỳ câu SQL nào xuất hiện trong system prompt hoặc user prompt (0 vi phạm).
     - Không có bất kỳ từ khóa SQL (`SELECT`, `FROM lines`, `FROM orders`, `WHERE`, `GROUP BY`, `ORDER BY`) nào xuất hiện trong user prompt (0 vi phạm).
     - User prompt khớp 100% nguyên bản với dữ liệu gốc: `Câu hỏi: {question}\nNgày neo (as-of): {as_of_date}`.
     - System prompt chỉ chứa DDL chuẩn hóa và metadata store, không chứa đáp án gold.
2. **Cô lập Store Holdout (Store Isolation):**
   - 6 Holdout stores: `biz_103`, `biz_104`, `biz_115`, `biz_120`, `biz_124`, `biz_128` (710 câu hỏi độc lập trong `holdout_questions.jsonl`).
   - 23 Train stores trong `train_sft.jsonl`.
   - Giao nhau giữa train stores và holdout stores: **ĐÚNG 0 store (0.0% overlap)**.
   - Giao nhau giữa ID câu hỏi train và holdout: **ĐÚNG 0 câu hỏi (0.0% overlap)**.
3. **Xác thực thực thi SQLite (SQLite Execution Verification):**
   - Thực thi lại 100% (191/191 câu SQL) trên SQLite read-only: **191/191 (100%) câu lệnh thực thi thành công và cho kết quả khớp chính xác tuyệt đối với Gold Answer**.

---

### 1.4. Thẩm định Tính Liêm chính (Integrity Mandate Check)

- **Không có hardcoding kết quả:** Quét mã nguồn `scratch/generate_sft_fallback.py` không phát hiện bất kỳ question ID, đáp án hardcoded hay danh sách kết quả giả lập nào.
- **Không có facade / dummy logic:** Toàn bộ quá trình sinh SQL dựa trên AST / slot extraction và template toán tử SQLite thực tế.
- **Xác thực độc lập:** Kết quả thực thi được chạy trực tiếp trên file database `.sqlite` cục bộ và đo lường trực tiếp qua `Qwen3_5Tokenizer`.
- **Mã băm SHA256:** Khớp chính xác 100% với manifest:
  - `train_sft.jsonl`: `194f986ee9a82cb224295dc8e62f6b4feb04e45b47cb9e79b5a12f71c03c0c95`
  - `holdout_val.jsonl`: `f1bb968544b59e2c98764c31cba4621ad5b21c6e747bee0f4d3b25ef8a2e95c1`
  - `holdout_questions.jsonl`: `da8a2df2b927fda6bdd1434e5d220333a903a312cd14f9048561814265049846`

---

## 2. Logic Chain (Chuỗi lập luận dẫn tới kết luận)

1. **Từ Quan sát 1.1:** Cả 3 lỗi nghiêm trọng phát hiện ở Iteration 1 đã được khắc phục triệt để:
   - Ngân sách sequence length đã giảm từ cực đại 529 tokens xuống 383 tokens ($\le 384$).
   - 100% cảnh báo unclosed quotes đã bị triệt tiêu bằng cách chọn các sản phẩm hoàn chỉnh ngắn nhất thay vì cắt chuỗi thô.
   - Chỉ dẫn system prompt đã mở rộng đầy đủ các kiểu dữ liệu và cú pháp CTE `WITH ... SELECT`, hoàn toàn đồng bộ với nhãn assistant.
2. **Từ Quan sát 1.2 & 1.3:** Các cổng an toàn cốt lõi gồm: Store Isolation (0% overlap), Engine Abstain (100% mẫu train là engine abstain thực sự), SQLite Execution Verification (100% khớp gold), Zero Data Leakage (0% rò rỉ prompt) đều đạt 100%.
3. **Từ Quan sát 1.4:** Toàn bộ quy trình và kết quả đạt tính liêm chính cao nhất (Integrity Mandate Pass), không có hành vi gian lận hay bypass.
4. **Kết luận suy ra:** Tất cả các tiêu chí Gate 2A trong `SCOPE.md` và `ORIGINAL_REQUEST.md` đã được thỏa mãn đầy đủ và vững chắc trên dữ liệu thực tế. Milestone 2 hoàn toàn đủ điều kiện nghiệm thu để chuyển sang Milestone 3 (Huấn luyện QLoRA).

---

## 3. Caveats (Các điểm lưu ý & Khuyến nghị cho Milestone 3)

1. **Cấu hình `max_seq_length = 384` trong Milestone 3:**
   - Mẫu dài nhất trong tập train là `q_0bfcbccec99e` đạt 383 tokens (cách ngưỡng 384 đúng 1 token).
   - Khi cấu hình `SFTConfig` hoặc `TrainingArguments` trong Milestone 3, kỹ sư huấn luyện phải đặt cứng `max_seq_length = 384` (hoặc `model_max_length = 384`). Tuyệt đối không thêm prefix hoặc BOS token lạ ngoài ChatML template chuẩn để tránh làm mẫu này bị cắt cụt.
2. **Quy mô tập Train SFT (142 mẫu verified):**
   - Tập huấn luyện 142 mẫu là tập dữ liệu có độ tinh khiết và chính xác cực cao, nhắm đúng vào các mẫu engine abstain.
   - Với batch size = 1 và gradient accumulation = 8, 1 epoch huấn luyện tương đương khoảng 18 optimization steps. Huấn luyện 3 epochs sẽ tương đương ~54 steps (ước tính chỉ mất 10–15 phút trên GPU RTX 3050).

---

## 4. Conclusion (Kết luận)

**VERDICT: APPROVE**

Tất cả các phát hiện và yêu cầu hiệu chỉnh từ Iteration 1 đã được Worker Iteration 2 khắc phục hoàn hảo. Bộ dữ liệu SFT và holdout validation đạt chuẩn chất lượng cao nhất, an toàn cho phần cứng RTX 3050 (6GB VRAM), đảm bảo không rò rỉ dữ liệu và sẵn sàng 100% cho Milestone 3.

---

## 5. Verification Method (Phương pháp Kiểm chứng Độc lập)

Bất kỳ agent hoặc reviewer nào cũng có thể kiểm chứng lại kết luận trên thông qua các lệnh độc lập sau:

```powershell
Set-Location "D:\Github\Zalo AI Challenge"

# 1. Chạy audit script độc lập
& "D:\Github\Zalo AI Challenge\.venv\Scripts\python.exe" "scratch/audit_m2_reviewer.py"
# Kỳ vọng: Total Errors = 0, Total Warnings = 0, max token = 383.

# 2. Chạy deep adversarial verification script
& "D:\Github\Zalo AI Challenge\.venv\Scripts\python.exe" "scratch/reviewer_deep_check.py"
# Kỳ vọng: ALL ADVERSARIAL CHECKS PASSED WITH FLYING COLORS!

# 3. Kiểm tra mã băm SHA256
Get-FileHash -Algorithm SHA256 "D:\Github\Zalo AI Challenge\experiments\overnight_autonomous_qlora\data\*.jsonl"
```

**Điều kiện Invalidation:**
- Phát hiện bất kỳ mẫu nào có sequence length đo bằng Qwen 9B Tokenizer $> 384$ tokens.
- Phát hiện bất kỳ câu lệnh SQL hoặc đáp án gold nào rò rỉ vào `system` hoặc `user` prompt.
- Phát hiện bất kỳ store thuộc holdout xuất hiện trong `train_sft.jsonl`.
- Bất kỳ câu SQL nào trong dataset thực thi lỗi hoặc sai khác so với gold answer trên SQLite.
*(Toàn bộ các điều kiện invalidation trên đều đã được kiểm tra và KHÔNG xảy ra).*
