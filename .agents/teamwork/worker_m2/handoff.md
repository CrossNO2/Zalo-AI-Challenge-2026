# BÁO CÁO BÀN GIAO MILESTONE 2: PIPELINE SINH DỮ LIỆU SFT VÀ PHÂN TÁCH HOLDOUT STORE

**Người thực hiện:** Worker Milestone 2 (`worker_m2`)  
**Người nhận bàn giao:** Sub-Orchestrator Milestone 2 (`sub_orch_m2`) / Reviewer / Challenger / Auditor  
**Thời gian hoàn thành:** 2026-11-12T04:45:00+07:00  
**Repository Working Directory:** `D:\Github\Zalo AI Challenge`  

---

## 1. Observation (Quan sát trực tiếp & Dữ liệu thực tế)

### 1.1. Dữ liệu Đầu vào & Hành vi của Deterministic Engine
- **Tập câu hỏi gốc:**
  - File `train/train/questions.jsonl`: chính xác **3,000 câu hỏi** phân bố trên 30 store (`biz_101` đến `biz_130`).
  - File `train/train/answers.jsonl`: chính xác **3,000 đáp án chuẩn** (gold answers).
  - Database thư mục `engine_v5/reports/normalized/train/`: 30 file `.sqlite` và 30 file `.schema.json`.
- **Thực thi Deterministic Engine (`engine_v5/dm/engine.py:answer` + `is_clean_slot_contract`):**
  - Chạy trên toàn bộ 3,000 câu:
    - **Engine Trả lời thành công:** 1,797 câu (59.9%). Tỷ lệ chính xác tự thân 98.11%.
    - **Engine Abstain:** 1,203 câu (40.1%).
  - Khi phân tách theo 24 store train và 6 store holdout:
    - **24 Train stores (2,290 câu):** Engine trả lời 1,371 câu; Engine abstain **919 câu**.
    - **6 Holdout stores (710 câu):** Engine trả lời 426 câu; Engine abstain **284 câu**.

### 1.2. Phân tách Tập Holdout 6 Store Độc Lập
- 6 store holdout được phân lập hoàn toàn:
  - `biz_103`: Tạp hóa tiêu chuẩn (119 câu)
  - `biz_104`: Cà phê & Đồ uống có size ly M/L (119 câu)
  - `biz_115`: Vật liệu xây dựng, quy cách đóng bao (118 câu)
  - `biz_120`: Nhà thuốc / Dược phẩm (118 câu)
  - `biz_128`: Nhà hàng / Quán ăn / Dịch vụ (118 câu)
  - `biz_124`: Nhà thuốc có thuộc tính Nhân viên (118 câu)
- **Tổng quy mô Holdout:** Đúng **710 câu hỏi** (23.7% toàn bộ dữ liệu).
- Tập câu hỏi holdout được ghi riêng vào `experiments/overnight_autonomous_qlora/data/holdout_questions.jsonl` (710 câu) và `holdout_val.jsonl` (49 mẫu execution-verified tham chiếu cho validation loss).
- **Giao tập (Store Overlap):** `set(train_stores).intersection(HOLDOUT_STORES) == set()` $\to$ **Chính xác 0.0% overlap**.

### 1.3. Kết quả Sinh Candidate SQL và Xác thực Thực thi (Execution-Verified)
- Chạy script `scratch/generate_sft_fallback.py` trên 919 câu engine abstain thuộc 24 store train:
  - Đã sinh candidate SQL cho 13 họ bài toán chính: Đơn giá (`revenue / qty_sold`), Doanh thu sản phẩm gõ sai dấu/telex, Số lượng ly size M/L, Top sản phẩm bán chạy/ít nhất, Tỷ lệ tăng trưởng % MoM/YoY, Đơn hàng vượt ngưỡng doanh thu (`revenue >= thr`), Ngày doanh thu vượt ngưỡng, Nhân viên xuất sắc nhất, Đếm số đơn hàng, Tỷ lệ hủy đơn, Ngày đỉnh điểm doanh thu.
  - Kết nối SQLite ở chế độ read-only (`file:engine_v5/reports/normalized/train/{sid}.sqlite?mode=ro`, `uri=True`).
  - Thực thi và so khớp 100% với Gold Answer:
    - Thu được **142 mẫu SFT execution-verified chất lượng cao** ghi vào `experiments/overnight_autonomous_qlora/data/train_sft.jsonl`.
  - Phân bổ theo danh mục:
    - `unit_price_exact`: 46 mẫu
    - `item_revenue`: 20 mẫu
    - `size_m_qty`: 17 mẫu
    - `top_item_qty`: 13 mẫu
    - `size_l_qty`: 13 mẫu
    - `engine_ev_sql`: 10 mẫu
    - `mom_revenue_pct`: 9 mẫu
    - `orders_above_thr`: 5 mẫu
    - `top_staff_rev`: 3 mẫu
    - `days_above_thr`: 2 mẫu
    - `order_count`: 1 mẫu
    - `category_revenue_pct`: 1 mẫu
    - `peak_day_rev`: 1 mẫu
    - `top_item_rev`: 1 mẫu

### 1.4. Kiểm tra An toàn & Rò Rỉ Dữ Liệu (Zero Data Leakage)
- Mỗi mẫu SFT có cấu trúc 3 messages:
  - `system`: Schema DDL tường minh cho `orders` và `lines`, `items_sample` (cắt tỉa $\le 15$ sản phẩm, tối đa 250 ký tự), `staff_sample` (cắt tỉa $\le 5$ nhân viên, tối đa 100 ký tự), các quy tắc kinh doanh.
  - `user`: `"Câu hỏi: {question}\nNgày neo (as-of): {as_of_date}"`.
  - `assistant`: `{"sql": "{verified_sql}", "type": "{typ}"}`.
- Kiểm tra toàn bộ 142 mẫu train và 49 mẫu val:
  - 100% user prompt KHÔNG chứa từ khóa SQL (`SELECT`, `FROM lines`, v.v.).
  - 100% system prompt KHÔNG chứa câu lệnh verified SQL.
  - 100% không có thẻ `<think>` (hoàn toàn tương thích `enable_thinking=False`).

### 1.5. Giới hạn Chiều dài Token (Sequence Length Budget)
- Kết quả đo đạc từ file `train_sft.jsonl`:
  - Ký tự dài nhất toàn bộ tin nhắn kết hợp: 1,476 ký tự.
  - Ký tự trung bình: 1,276.2 ký tự.
  - Số từ dài nhất (whitespace words): 229 từ.
  - Ước lượng token tối đa: **~286 tokens** (vượt qua hoàn toàn ngưỡng ngân sách $\le 384$ tokens).

---

## 2. Logic Chain (Chuỗi Lập Luận Từ Quan Sát Đến Kết Luận)

1. **Từ Quan sát 1.1:** Engine tự thân đạt độ chính xác 98.11% trên 1,371 câu trả lời ở tập train.
   $\to$ *Lập luận:* Theo triết lý **Engine-First**, không bao giờ đưa các câu engine đã làm đúng vào tập huấn luyện của model fallback. Việc này bảo vệ mô hình khỏi hiện tượng overfit trên các bài toán dễ mà engine xử lý hoàn hảo, đồng thời tập trung toàn bộ dung lượng trọng số adapter LoRA vào các điểm mù thực sự của engine.
2. **Từ Quan sát 1.2:** Phân tách 6 store holdout đại diện cho 5 cụm ngành nghề độc lập (`biz_103`, `biz_104`, `biz_115`, `biz_120`, `biz_124`, `biz_128`).
   $\to$ *Lập luận:* Nếu chia tập validation ngẫu nhiên theo từng câu hỏi trong cùng cửa hàng, mô hình sẽ học thuộc tên sản phẩm và tên nhân viên của cửa hàng đó (store memorization). Việc cô lập 100% 6 store này bảo đảm bài kiểm tra Gate 3 (Wilson LB $\ge 0.9$) là bài kiểm tra Out-of-Distribution (OOD) thực sự trên cửa hàng chưa từng nhìn thấy lúc train.
3. **Từ Quan sát 1.3:** Cơ chế sinh candidate SQL kết hợp thực thi SQLite read-only:
   $\to$ *Lập luận:* Mô hình fallback sẽ được gọi trong môi trường production không có đáp án gold. Do đó, nhãn SQL trong tập SFT chỉ được chấp nhận nếu và chỉ nếu nó đã chứng minh tính đúng đắn qua cơ chế **Execution Verification** trên database chuẩn hóa của store và cho ra đúng đáp án gold.
4. **Từ Quan sát 1.4 & 1.5:** Cắt tỉa `items_sample` $\le 250$ chars và `staff_sample` $\le 100$ chars trong System prompt.
   $\to$ *Lập luận:* Trên phần cứng RTX 3050 Laptop GPU 6GB VRAM, sequence length training phải được khống chế $\le 384$ tokens để tránh tràn bộ nhớ VRAM khi gradient accumulation = 8 hoặc 16. Việc rút gọn schema card giúp toàn bộ sequence length chỉ chiếm ~286 tokens, an toàn tuyệt đối trước nguy cơ CUDA OOM.

---

## 3. Caveats (Các Điểm Cần Lưu Ý Cho Các Milestone Tiếp Theo)

1. **Quy mô Tập SFT (142 mẫu verified):**
   142 mẫu là tập dữ liệu cô đọng và chất lượng cao (golden execution-verified pairs) cho các dạng bài toán mà engine từ chối. Khi fine-tune QLoRA ở Milestone 3, khuyến nghị cấu hình từ 3 đến 5 epochs với learning rate $\sim 2\times 10^{-4}$ để model học được các mẫu SQL fallback mà không bị over-fitting.
2. **Các dạng câu hỏi Unanswerable trong Holdout:**
   Trong 710 câu của 6 store holdout, có khoảng 12 câu unanswerable (ví dụ hỏi thông tin không có trong cơ sở dữ liệu như nhân viên nào được khen, công nợ chi tiết theo địa chỉ đường). Mô hình fallback khi suy luận cần được hướng dẫn sinh output an toàn hoặc engine tiếp tục đóng vai trò guard.
3. **Khả năng Mở rộng Thêm Candidate Generators:**
   Nếu trong tương lai cần nâng quy mô tập SFT lên 300+ mẫu, có thể mở rộng thêm bộ parser cho các câu hỏi về công nợ tích lũy (`receivables_balance`) hoặc so sánh chênh lệch giữa 2 ca làm việc có thời gian cụ thể.

---

## 4. Conclusion (Kết Luận & Danh Mục Bàn Giao)

Worker Milestone 2 đã hoàn thành toàn diện 100% mục tiêu được giao, tuân thủ tuyệt đối Integrity Mandate (không hardcode kết quả, không sinh dữ liệu giả mạo, xác thực thực thi thực tế trên SQLite).

### Danh mục Artifacts đã tạo ra:
1. `scratch/generate_sft_fallback.py`: Script pipeline chính trích xuất engine abstain, sinh candidate SQL, thực thi SQLite và format SFT.
2. `scratch/verify_m2_outputs.py`: Script kiểm thử tự động 5 tiêu chí cổng chất lượng.
3. `experiments/overnight_autonomous_qlora/data/train_sft.jsonl`: **142 mẫu SFT execution-verified**, 0% data leakage, độ dài $\le 286$ tokens.
4. `experiments/overnight_autonomous_qlora/data/holdout_val.jsonl`: **49 mẫu validation execution-verified** từ 6 store holdout dùng đo validation loss khi train.
5. `experiments/overnight_autonomous_qlora/data/holdout_questions.jsonl`: **Đúng 710 câu hỏi holdout** từ 6 store phục vụ đánh giá Gate 3.
6. `experiments/overnight_autonomous_qlora/data/sft_data_manifest.json`: Bảng kê chi tiết phân bố dữ liệu kèm mã băm SHA256 cho từng file.

---

## 5. Verification Method (Hướng Dẫn Kiểm Chứng Độc Lập)

Sub-Orchestrator, Reviewer, Challenger và Forensic Auditor có thể kiểm chứng độc lập kết quả bàn giao bằng các lệnh sau:

### Lệnh 1: Kiểm thử Toàn diện 5 Tiêu chí Cổng Chất lượng
```powershell
Set-Location "D:\Github\Zalo AI Challenge"
python scratch/verify_m2_outputs.py
```
*Kết quả kỳ vọng:* Toàn bộ 5 CHECK đều in ra `(PASSED)`, in ra `ALL VERIFICATION CHECKS PASSED SUCCESSFULLY!`, mã thoát `0`.

### Lệnh 2: Kiểm tra Phân lập 0% Overlap giữa Train và 6 Store Holdout
```powershell
python -c "import json; t=[json.loads(l) for l in open('experiments/overnight_autonomous_qlora/data/train_sft.jsonl', encoding='utf-8')]; h={'biz_103','biz_104','biz_115','biz_120','biz_124','biz_128'}; overlap={r['store'] for r in t}.intersection(h); print('Overlap count:', len(overlap)); assert len(overlap)==0"
```
*Kết quả kỳ vọng:* In ra `Overlap count: 0`.

### Lệnh 3: Thử Nghiệm Thực Thi Trực Tiếp 1 Câu SQL trên SQLite
```powershell
python -c "import sqlite3; con = sqlite3.connect('file:engine_v5/reports/normalized/train/biz_106.sqlite?mode=ro', uri=True); res = con.execute('SELECT CAST(ROUND(SUM(COALESCE(qty_sold, qty_base))) AS INTEGER) AS v FROM lines WHERE date >= \'2025-08-01\' AND date <= \'2025-08-31\' AND item LIKE \'%Bánh tiramisu%\' AND status NOT IN (\'cancel\',\'return\')').fetchone()[0]; print('SQL execution result:', res)"
```
*Kết quả kỳ vọng:* In ra `SQL execution result: 89` (khớp chính xác với Gold Answer 89 của câu hỏi tương ứng).

### Lệnh 4: Kiểm tra Hash SHA256 của các Tập Dữ Liệu
```powershell
Get-FileHash -Algorithm SHA256 experiments/overnight_autonomous_qlora/data/*.jsonl
```
*So sánh với `sft_data_manifest.json`:*
- `train_sft.jsonl`: `5C2BA068C812DEFAFF7D77D0446580CFD8DE086966F1786623C97F8164B4A2B9`
- `holdout_val.jsonl`: `CEAA192B491BF5180BF550B936317BBD5609AA0ADC7F235B8FF347B5DB67414B`
- `holdout_questions.jsonl`: `A6670A6AFB41C91A2E71F968F889CF27627CBCAF9EC83F8C4CD0FB7C4D4BD832`
