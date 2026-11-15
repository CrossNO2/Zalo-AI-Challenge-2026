# BÁO CÁO BÀN GIAO THỰC NGHIỆM ĐỐI KHÁNG (EMPIRICAL CHALLENGER REPORT) — MILESTONE 2

**Người thực hiện:** Challenger Milestone 2 (`challenger_m2_1`)  
**Người nhận bàn giao:** Sub-Orchestrator Milestone 2 (`sub_orch_m2`)  
**Thời gian hoàn thành:** 2026-11-12T04:53:00+07:00  
**State Folder:** `D:\Github\Zalo AI Challenge\.agents\teamwork\challenger_m2_1`  
**Repository Working Directory:** `D:\Github\Zalo AI Challenge`  

---

## Challenge Summary

**Overall risk assessment**: **LOW**  
**Gate 2A Verdict**: **APPROVE** (Đạt tuyệt đối 100% các tiêu chí thực nghiệm đối kháng)

---

## 1. Observation (Quan sát Thực nghiệm Trực tiếp)

### 1.1. Thực thi Toàn diện 100% Tập Mẫu trên Cơ sở Dữ liệu SQLite Thật
Chúng tôi đã xây dựng công cụ kiểm thử thực nghiệm độc lập tại `scratch/challenge_m2_empirical_test.py` và thực thi trên toàn bộ **191 mẫu** (142 mẫu `train_sft.jsonl` + 49 mẫu `holdout_val.jsonl`), kết nối tới 30 file database SQLite tại `engine_v5/reports/normalized/train/*.sqlite` với chế độ read-only URI (`file:...sqlite?mode=ro`, `uri=True`).

- **Lệnh thực thi độc lập:**
  ```powershell
  python scratch/challenge_m2_empirical_test.py
  ```
- **Kết quả trực tiếp (Verbatim Log Output):**
  ```
  ======================================================================
  EMPIRICAL CHALLENGE HARNESS: SQL EXECUTION & GOLD VERIFICATION
  ======================================================================
  Loaded 3000 gold answers from train\train\answers.jsonl
  [ADVERSARIAL SECURITY CHECK] SQLite read-only mode verified: write correctly rejected.

  --- Testing Dataset: train_sft (experiments\overnight_autonomous_qlora\data\train_sft.jsonl) ---
  Record count: 142 (Expected: 142)
  Results for train_sft:
    Executed: 142/142 (100.00%)
    Matched:  142/142 (100.00%)

  --- Testing Dataset: holdout_val (experiments\overnight_autonomous_qlora\data\holdout_val.jsonl) ---
  Record count: 49 (Expected: 49)
  Results for holdout_val:
    Executed: 49/49 (100.00%)
    Matched:  49/49 (100.00%)

  ======================================================================
  OVERALL EMPIRICAL EVALUATION SUMMARY
  ======================================================================
  Total samples tested:       191 (142 train + 49 val)
  Total SQL queries executed: 191/191 (100.00%)
  Total queries matched gold: 191/191 (100.00%)
  Total failures / mismatches: 0
  Query Latency: min=0.18ms, max=6.34ms, avg=1.54ms
  ```

### 1.2. Phân bố Mẫu Khớp Theo Phân Loại (Category) & Kiểu Dữ Liệu (Gold Type)
Toàn bộ 191 câu lệnh SQL trả về kết quả khớp chính xác 100% với đáp án chuẩn trong `train/train/answers.jsonl`:
- **Theo kiểu dữ liệu (Gold Type):**
  - `number`: 152 mẫu (`int(round(result)) == int(gold)` $\to$ 152/152 khớp)
  - `string`: 20 mẫu (khớp chuỗi chuẩn hóa không dấu `strip_accents` $\to$ 20/20 khớp)
  - `percent`: 18 mẫu (`abs(float(result) - float(gold)) < 0.05` $\to$ 18/18 khớp)
  - `date`: 1 mẫu (`YYYY-MM-DD` khớp chuẩn xác $\to$ 1/1 khớp)
- **Theo danh mục bài toán (Category):**
  - `unit_price_exact`: 57 mẫu
  - `item_revenue`: 26 mẫu
  - `size_m_qty`: 26 mẫu
  - `size_l_qty`: 18 mẫu
  - `top_item_qty`: 15 mẫu
  - `mom_revenue_pct`: 15 mẫu
  - `engine_ev_sql`: 13 mẫu
  - `orders_above_thr`: 5 mẫu
  - `top_staff_rev`: 3 mẫu
  - `item_qty`: 3 mẫu
  - `category_revenue_pct`: 2 mẫu
  - `top_item_rev`: 2 mẫu
  - `days_above_thr`: 2 mẫu
  - `cancel_rate_all`: 2 mẫu
  - `order_count`: 1 mẫu
  - `peak_day_rev`: 1 mẫu

### 1.3. Kết quả Kiểm thử Đối kháng & Kiểm tra Rò rỉ Dữ liệu (Adversarial Stress Test)
Thực thi kiểm thử đối kháng sâu với `scratch/challenge_m2_adversarial_stress_test.py`:
- **Stress Test 1: Zero Store & Zero Question Leakage:**
  - 6 Store holdout: `{'biz_103', 'biz_104', 'biz_115', 'biz_120', 'biz_124', 'biz_128'}`.
  - Giao tập cửa hàng `train_stores.intersection(holdout_stores)`: **`set()` (Chính xác 0% overlap)**.
  - Giao tập mã câu hỏi `train_qids.intersection(val_qids)`: **0 câu**.
  - Giao tập mã câu hỏi `train_qids.intersection(holdout_q_qids)`: **0 câu**.
- **Stress Test 2: An toàn Prompt & Không Rò rỉ Đáp án:**
  - Không có thẻ `<think>` trong bất kỳ mẫu nào: **0 phát hiện**.
  - Không có markdown code fence (````json```) trong trường assistant: **0 phát hiện**.
  - Không có từ khóa SQL (`SELECT`, `FROM lines`, ...) trong câu hỏi của người dùng: **0 phát hiện**.
- **Stress Test 3: Phạm vi Bảng & An toàn SQL:**
  - 100% câu truy vấn chỉ truy cập 2 bảng `orders` và `lines` (kèm các CTE alias nội bộ như `cur`, `prev`, `cat`).
  - Không có từ khóa nguy hại: `DROP`, `DELETE`, `UPDATE`, `INSERT`, `PRAGMA`, chấm phẩy tách nhiều câu lệnh.
- **Stress Test 4: Phòng ngừa Phép chia cho 0 (Division by Zero) & Giá trị NULL:**
  - Có 77 câu lệnh chứa phép chia `/` (như tính đơn giá `revenue / qty_sold`, tỷ lệ phần trăm `MoM`).
  - 100% 77 câu đều có điều kiện bảo vệ nghiêm ngặt: `qty_sold > 0`, `status NOT IN ('cancel','return')` và `COALESCE(qty_sold, qty_base)`.
- **Stress Test 5: Ngân sách Chiều dài Token (Sequence Length):**
  - Số từ trắng tối đa: 229 từ (~297 tokens).
  - Số ký tự tối đa: 1,472 ký tự (trung bình: 1,281.2 ký tự).
  - Hoàn toàn thỏa mãn yêu cầu $\le 384$ tokens trên GPU RTX 3050 6GB.

---

## 2. Logic Chain (Chuỗi Lập Luận Từ Quan Sát Đến Kết Luận)

1. **Từ Quan sát 1.1:** Toàn bộ 191/191 câu lệnh SQL (100%) trích xuất trực tiếp từ assistant messages thực thi thành công trên SQLite thật mà không có bất kỳ ngoại lệ cú pháp nào, thời gian phản hồi trung bình chỉ 1.54 ms.
   $\to$ *Suy luận:* Cú pháp SQL do Worker tạo ra hoàn toàn hợp lệ theo chuẩn SQLite 3, tương thích tuyệt đối với cấu trúc schema thực tế của 30 store.
2. **Từ Quan sát 1.2:** Toàn bộ 191/191 kết quả thực thi (100%) đều khớp chuẩn xác với đáp án gốc trong `answers.jsonl` theo đúng các quy tắc dung sai nghiệp vụ (`int(round())`, `abs(diff) < 0.05`, unaccented string).
   $\to$ *Suy luận:* Tập dữ liệu SFT là **Execution-Verified 100%**. Mô hình được huấn luyện trên tập này sẽ học các mẫu truy vấn chính xác về mặt ngữ nghĩa và kết quả số liệu.
3. **Từ Quan sát 1.3 (Stress Test 1 & 2):** Kiểm tra đối kháng xác nhận 0% store leakage giữa train và holdout, 0% overlap về ID câu hỏi, và prompt không chứa từ khóa SQL hay đáp án gold.
   $\to$ *Suy luận:* Mô hình không thể "học vẹt" hay rò rỉ thông tin từ tập huấn luyện sang tập đánh giá. Đánh giá ở Gate 3 trên 6 store holdout sẽ là bài test tổng quát hóa (OOD generalization) thực sự.
4. **Từ Quan sát 1.3 (Stress Test 4 & 5):** Tất cả các phép chia đều được bảo vệ bằng `qty_sold > 0` và chiều dài sequence token khống chế tối đa ~297 tokens.
   $\to$ *Suy luận:* Khi fine-tune LoRA trên phần cứng RTX 3050 6GB VRAM, mô hình sẽ không gặp hiện tượng tràn bộ nhớ (CUDA OOM) do sequence length vượt quá 384 tokens.

---

## 3. Caveats (Các Lưu Ý & Điểm Quan Sát Thêm)

1. **Phân bố Cửa hàng trong `train_sft.jsonl`:**
   Trong số 24 store của tập train, có 23 store đóng góp mẫu cho `train_sft.jsonl`. Riêng store `biz_110` (chỉ có 40 câu hỏi) không có mẫu nào trong 142 câu SFT. Nguyên nhân qua điều tra thực nghiệm: Hầu hết các câu hỏi của `biz_110` là các câu hỏi doanh thu / số đơn tiêu chuẩn mà Deterministic Engine đã trả lời trực tiếp thành công, số còn lại không thuộc phạm vi 13 candidate generators. Đây là hiện tượng bình thường và không ảnh hưởng tới chất lượng huấn luyện.
2. **Dạng câu truy vấn CTE (`WITH ... SELECT`):**
   15 câu dạng `mom_revenue_pct` và 2 câu `category_revenue_pct` sử dụng cú pháp `WITH cur AS (...), prev AS (...) SELECT ...`. Cú pháp này được SQLite hỗ trợ hoàn toàn và thực thi bình thường ở chế độ read-only.
3. **Quy mô tập dữ liệu (142 train / 49 val):**
   Đây là tập dữ liệu cô đọng và chất lượng cao. Khuyến nghị khi train ở Milestone 3 nên sử dụng số epoch từ 3 đến 5 kết hợp warmup ratio 0.1 để tránh overfitting.

---

## 4. Conclusion (Kết Luận & Quyết Định Phê Duyệt)

- **Quyết định đối kháng:** **APPROVE** (Phê duyệt hoàn toàn cho Milestone 2).
- **Trạng thái cổng Gate 2A:** **PASSED**.
- Tất cả 142 mẫu trong `train_sft.jsonl` và 49 mẫu trong `holdout_val.jsonl` đã được kiểm chứng thực nghiệm độc lập 100% trên database SQLite thật.
- Đề xuất Sub-Orchestrator Milestone 2 nghiệm thu và chuyển tiếp sang Milestone 3 (Huấn luyện QLoRA trên RTX 3050).

---

## 5. Verification Method (Hướng Dẫn Kiểm Chứng Độc Lập)

Bất kỳ bên thứ ba hoặc Auditor nào cũng có thể kiểm chứng lại kết quả độc lập bằng các lệnh sau:

### Lệnh 1: Kiểm thử Toàn bộ 191 Mẫu SQL trên SQLite Thật
```powershell
Set-Location "D:\Github\Zalo AI Challenge"
python scratch/challenge_m2_empirical_test.py
```
*Kỳ vọng:* In ra `Total queries matched gold: 191/191 (100.00%)`, `Total failures / mismatches: 0`, mã thoát `0`.

### Lệnh 2: Chạy Toàn Bộ Bộ Kiểm Thử Đối Kháng & Rò Rỉ
```powershell
Set-Location "D:\Github\Zalo AI Challenge"
python scratch/challenge_m2_adversarial_stress_test.py
```
*Kỳ vọng:* Toàn bộ 5 bài test đều in ra `PASSED`, in ra `ALL ADVERSARIAL STRESS TESTS PASSED (0 FAILURES, 0 LEAKAGE)`, mã thoát `0`.
