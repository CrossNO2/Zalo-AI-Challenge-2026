# BÁO CÁO THẨM ĐỊNH VÀ PHẢN BIỆN ĐỘC LẬP (REVIEWER & ADVERSARIAL CRITIC) MILESTONE 2

**Người thực hiện:** Reviewer & Adversarial Critic Milestone 2 (`reviewer_m2_2`)  
**Người nhận báo cáo:** Sub-Orchestrator Milestone 2 (`03e15a8d-ca6a-43a5-8ac3-c478a1fe324e`)  
**Thời gian hoàn thành:** 2026-11-12T04:55:00+07:00  
**Thư mục làm việc:** `D:\Github\Zalo AI Challenge`  
**Thư mục state:** `D:\Github\Zalo AI Challenge\.agents\teamwork\reviewer_m2_2`  
**Kết quả thẩm định (Verdict):** ⚠️ **REQUEST_CHANGES** (Yêu cầu hiệu chỉnh trước khi chuyển sang Milestone 3)

---

## 1. Observation (Quan sát trực tiếp & Bằng chứng thực nghiệm)

Tôi đã thiết lập kịch bản thẩm định độc lập `scratch/audit_m2_reviewer.py`, nạp trực tiếp Tokenizer thực tế của Qwen 9B từ snapshot cục bộ `models/huggingface/hub/models--Qwen--Qwen3.5-9B/snapshots/c202236235762e1c871ad0ccb60c8ee5ba337b9a`, kết nối SQLite chế độ read-only và thực thi kiểm tra 100% dữ liệu.

### 1.1. Các tiêu chí ĐẠT (Verified Claims)
1. **Phân tách Store Holdout (Store Isolation):**
   - 24 Train stores: `biz_101`, `biz_102`, `biz_105`... `biz_130` (142 mẫu trong `train_sft.jsonl`).
   - 6 Holdout stores: `biz_103`, `biz_104`, `biz_115`, `biz_120`, `biz_124`, `biz_128` (710 câu hỏi trong `holdout_questions.jsonl`, 49 mẫu verified trong `holdout_val.jsonl`).
   - `train_stores.intersection(holdout_stores) == set()` $\to$ **Chính xác 0.0% overlap store**.
   - `train_ids.intersection(holdout_q_ids) == set()` $\to$ **Chính xác 0 overlap câu hỏi**.
2. **Bộ lọc Engine Abstain (Engine-First Abstain Filtering):**
   - Chạy lại hàm `engine_answer(ds, question, asof)` và `is_clean_slot_contract` trên toàn bộ 142 câu hỏi trong `train_sft.jsonl`: **142/142 (100%) câu hỏi engine thực sự abstain (val is None)**. Không có câu nào engine đã làm đúng bị đưa nhầm vào tập huấn luyện.
3. **Bảo vệ Không Rò Rỉ Dữ Liệu (Zero Data Leakage):**
   - Quét 100% mẫu trong `train_sft.jsonl` và `holdout_val.jsonl`:
     - 0 trường hợp câu lệnh SQL xuất hiện trong `system` hoặc `user`.
     - 0 trường hợp từ khóa SQL (`SELECT`, `FROM lines`, `WHERE`) xuất hiện trong `user` prompt.
     - 100% `user` prompt khớp chính xác nguyên bản với `train/train/questions.jsonl`.
     - `system` prompt chỉ chứa thông tin meta của store (card schema DDL), không chứa đáp án gold của câu hỏi.
4. **Xác thực Thực thi SQLite (Execution Verification):**
   - Thực thi lại 100% SQL (142 mẫu train + 49 mẫu val = 191 mẫu) trên database SQLite chuẩn hóa: **191/191 (100%) câu lệnh thực thi thành công và cho ra kết quả khớp chính xác với Gold Answer**.
5. **Cấu trúc DDL Schema:**
   - 100% mẫu system prompt chứa đầy đủ DDL chuẩn hóa của cả 2 bảng `orders` và `lines`.
   - 100% mẫu không chứa bất kỳ thẻ `<think>` hoặc `</think>` nào (hoàn toàn tương thích `enable_thinking=False`).

---

### 1.2. Các vi phạm và lỗi nghiêm trọng phát hiện (Defects & Violations)

#### 🚨 FINDING 1 [CRITICAL] — VI PHẠM NGÂN SÁCH SEQUENCE LENGTH TRÊN PHẦN CỨNG THỰC TẾ
- **Vị trí quan sát:** Toàn bộ file `experiments/overnight_autonomous_qlora/data/train_sft.jsonl` (142 mẫu) và script sinh dữ liệu `scratch/generate_sft_fallback.py:101-122`.
- **Dữ liệu thực nghiệm bằng Qwen 9B Tokenizer:**
  - `prompt (system + user)`: Min = 253, Avg = **352.2**, Max = **390 tokens**.
  - `full sequence (system + user + assistant)`: Min = 326, Avg = **443.6**, Max = **529 tokens**.
  - **139 / 142 mẫu (97.9%) có độ dài sequence VƯỢT QUÁ ngân sách 384 tokens!**
  - Trung vị (Median): **437 tokens**.
- **Nguyên nhân upstream:**
  - Trong `worker_m2/handoff.md` và `scratch/verify_m2_outputs.py:126-128`, Worker sử dụng công thức giả định:  
    `est_tokens_by_words = int(max_words * 1.25) -> ~286 tokens`.
  - Công thức này hoàn toàn sai lệch đối với tiếng Việt có dấu, ký tự DDL schema, dấu nháy, và cú pháp ChatML (`<|im_start|>...<|im_end|>`).
- **Hậu quả (Blast Radius):**
  - Yêu cầu R2 trong `ORIGINAL_REQUEST.md` quy định cứng: Huấn luyện QLoRA trên **RTX 3050 Laptop GPU (6GB VRAM)** với `max_seq_length <= 384`.
  - Nếu áp dụng `max_seq_length = 384` khi train SFT, cơ chế truncation bên phải của HuggingFace sẽ **CẮT CỤT 97.9% phần completion của assistant** (câu lệnh SQL bị cắt ngang giữa chừng). Mô hình sẽ bị huấn luyện trên cú pháp JSON hỏng và SQL gãy vụn!
  - Nếu cố tình nâng `max_seq_length = 512` trên model Qwen 9B, card đồ họa 6GB VRAM sẽ bị **CUDA Out-of-Memory (OOM)** ngay từ bước backward đầu tiên.

---

#### ⚠️ FINDING 2 [MAJOR] — LỖI CẮT CHUỖI TẠO RA DẤU NHÁY ĐƠN CHƯA ĐÓNG TRONG `items_sample`
- **Vị trí quan sát:** `scratch/generate_sft_fallback.py`, dòng 107:
  ```python
  items_str = ", ".join(f"'{it}'" for it in top_items)[:250]
  ```
- **Dữ liệu thực nghiệm:**
  - Việc cắt chuỗi thô bạo ở ký tự thứ 250 (`[:250]`) đã chém ngang giữa tên sản phẩm tiếng Việt và để lại dấu nháy đơn mở không có nháy đóng.
  - Ví dụ trực tiếp từ mẫu 0, 1, 2 của `train_sft.jsonl`:
    `items_sample=['Mì Hảo Hảo tôm chua cay', 'Trứng gà so', ..., 'Pepsi 330ml', 'Thuốc]`
    Kết thúc bằng `'Thuốc]` (dấu nháy mở `'` trước chữ `Thuốc`, không có dấu nháy đóng, theo sau ngay là dấu ngoặc vuông `]`).
  - **184 / 191 mẫu (96.3%)** trong dataset train và val bị lỗi cú pháp nháy đơn chưa đóng này!
- **Hậu quả:** Prompt cung cấp cho mô hình ngữ cảnh bị lỗi cú pháp, làm tăng nguy cơ mô hình sinh ra SQL chứa chuỗi string hỏng.

---

#### ⚠️ FINDING 3 [MAJOR] — MÂU THUẪN GIỮA CHỈ DẪN SYSTEM PROMPT VÀ DỮ LIỆU ĐÍCH ASSISTANT
- **Vị trí quan sát:** `scratch/generate_sft_fallback.py:113-114`:
  ```
  Convert the question into ONE read-only SQLite SELECT query over the normalized schema.
  Output ONLY JSON: {"sql": "SELECT ...", "type": "number|date"}.
  ```
- **Dữ liệu thực nghiệm từ assistant completion:**
  - Phân bổ type thực tế: `number`: 151, `string`: 20, `percent`: 19, `date`: 1.
  - Có tới **39 mẫu (20.4%)** có type là `"string"` hoặc `"percent"`, trong khi system prompt lại bắt buộc chỉ được ra `"number|date"`.
  - Có **17 mẫu** câu lệnh SQL bắt đầu bằng `WITH cur AS (...) SELECT ...` (dùng CTE để tính tỷ lệ % MoM hoặc doanh thu danh mục), trong khi system prompt yêu cầu `"sql": "SELECT ..."`.
- **Hậu quả:** Mô hình bị phạt loss (loss penalty) hoặc sinh ra output không nhất quán vì chỉ dẫn hệ thống mâu thuẫn trực tiếp với ground-truth completion.

---

## 2. Logic Chain (Chuỗi lập luận dẫn tới kết luận)

1. **Từ Quan sát 1.1:** Dữ liệu hoàn toàn sạch về rò rỉ (Zero Leakage), 100% câu SQL thực thi đúng trên SQLite và engine thực sự abstain trên 100% mẫu. Điều này chứng minh quy trình trích xuất và verify SQL của Worker là chân thực, không có vi phạm integrity.
2. **Từ Quan sát 1.2 (Finding 1):** Khi đo đạc bằng tokenizer chuẩn của `Qwen3.5-9B`, độ dài chuỗi trung bình là 443.6 tokens, cực đại 529 tokens, và 97.9% mẫu vượt quá 384 tokens.
3. **Liên hệ với Ràng buộc Phần cứng:** Phần cứng là RTX 3050 6GB VRAM. Huấn luyện LoRA trên model 9B (dù 4-bit) với sequence length > 384 trên 6GB VRAM là bất khả thi (chắc chắn OOM).
4. **Hệ quả Logic:** Nếu giữ nguyên dữ liệu hiện tại, Milestone 3 (Huấn luyện QLoRA) sẽ thất bại ngay lập tức: hoặc OOM (nếu set seq_len 512), hoặc model bị tàn phá do bị truncate mất phần SQL output (nếu set seq_len 384).
5. **Từ Quan sát 1.2 (Finding 2 & 3):** Lỗi unclosed quote do `[:250]` và mâu thuẫn schema type `"number|date"` là những khiếm khuyết chất lượng cần được chuẩn hóa đồng thời để đảm bảo mô hình học được phân phối chuẩn xác nhất.
6. **Kết luận suy ra:** Cần yêu cầu **REQUEST_CHANGES** để Worker thu gọn prompt, xử lý triệt để budget <= 384 tokens trước khi chuyển sang bước huấn luyện.

---

## 3. Caveats (Các điểm lưu ý & Giả định)

1. **Về giải pháp thu gọn Sequence Length:**
   - Qua thử nghiệm thực tế của Reviewer, phần System Prompt đang chiếm trung bình **291.2 tokens** (trong đó `items_sample` chiếm ~110-130 tokens).
   - Nếu rút gọn `items_sample` xuống tối đa 4-5 sản phẩm tiêu biểu (và cắt gọn danh sách theo từng item hoàn chỉnh thay vì cắt chuỗi thô), đồng thời tinh gọn chỉ dẫn DDL, System Prompt hoàn toàn có thể giảm xuống ~160-180 tokens.
   - Khi đó, tổng độ dài `System (170) + User (46) + Assistant (87) + ChatML (19) = ~322 tokens`, đảm bảo **100% mẫu đều $\le 360$ tokens**, nằm an toàn trong ngân sách 384 tokens của RTX 3050.
2. **Về 17 câu SQL dạng `WITH ... SELECT`:**
   - SQLite hỗ trợ đầy đủ cú pháp CTE `WITH ... SELECT`. Bản thân các câu lệnh này hoàn toàn hợp lệ và execute ra đúng đáp án. Chỉ cần sửa hướng dẫn trong System prompt thành:  
     `Output ONLY JSON: {"sql": "SELECT ... | WITH ...", "type": "number|date|string|percent"}.`

---

## 4. Conclusion (Kết luận & Yêu cầu Hiệu chỉnh)

**VERDICT: REQUEST_CHANGES**

Worker Milestone 2 cần thực hiện các điều chỉnh cụ thể sau trong `scratch/generate_sft_fallback.py` và tái tạo lại các file dataset:

### Kế hoạch hành động chi tiết cho Worker M2:
1. **Sửa hàm `format_system_prompt(card)`:**
   - Giảm `top_items` xuống còn **4 đến 5 sản phẩm** (hoặc chọn các sản phẩm sao cho tổng chuỗi $\le 80$ ký tự mà không cắt cụt giữa chừng). Không dùng cắt chuỗi thô `[:250]` làm rách nháy đơn.
   - Giảm `staff` xuống còn tối đa **2 nhân viên** (tổng chuỗi $\le 40$ ký tự).
   - Cập nhật hướng dẫn output JSON:
     `Output ONLY JSON: {"sql": "SELECT ...", "type": "number|date|string|percent"}.`
2. **Kiểm tra Tokenizer thực tế bằng code:**
   - Nạp trực tiếp `AutoTokenizer` từ `models/huggingface/hub/models--Qwen--Qwen3.5-9B/snapshots/c202236235762e1c871ad0ccb60c8ee5ba337b9a`.
   - Đảm bảo hàm assertion: `assert max(seq_lengths) <= 384` chạy qua 100% mẫu.
3. **Cập nhật lại các file:**
   - `experiments/overnight_autonomous_qlora/data/train_sft.jsonl`
   - `experiments/overnight_autonomous_qlora/data/holdout_val.jsonl`
   - `experiments/overnight_autonomous_qlora/data/sft_data_manifest.json`
   - Cập nhật script `scratch/verify_m2_outputs.py` để đo token bằng Qwen Tokenizer thực tế.

---

## 5. Verification Method (Phương pháp Kiểm chứng Độc lập)

Người nhận báo cáo hoặc Worker có thể chạy script thẩm định độc lập của Reviewer để kiểm tra lại toàn bộ:

```powershell
Set-Location "D:\Github\Zalo AI Challenge"
& "D:\Github\Zalo AI Challenge\.venv\Scripts\python.exe" "scratch/audit_m2_reviewer.py"
```

**Điều kiện Invalidation (Điều kiện để APPROVE):**
- Số lỗi (Total Errors) trong `audit_results.json` phải về đúng **0**.
- Số cảnh báo (Total Warnings) phải về đúng **0**.
- `max_full_tokens` phải $\le 384$ tokens khi chạy qua Tokenizer Qwen 9B.
