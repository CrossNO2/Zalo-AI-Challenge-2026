# BÁO CÁO KHẢO SÁT EXPLORER 2: SINH DỮ LIỆU SFT LỌC ENGINE ABSTAIN & CHIẾN LƯỢC TÁCH HOLDOUT THEO STORE

## 1. Observation (Quan sát trực tiếp từ Codebase & Dữ liệu)

### 1.1. Deterministic Engine (`engine_v5/dm/engine.py` & `predict_hybrid.py`)
- **Hàm thực thi chính:** `answer(ds: Dataset, question: str, asof: _dt.date) -> tuple[Any, Evidence]` tại `engine_v5/dm/engine.py:1088`.
- **Cơ chế Abstain:**
  1. **Chu kỳ thời gian không xác định:** `parse_period(fq, asof)` tại line 1137 trả về `None` khi câu hỏi không có mốc thời gian rõ ràng $\to$ trả về `(None, Evidence("NO_PERIOD", (None, None)))` (line 1139).
  2. **Bộ chặn thực thể ngoài phạm vi (Out-of-Scope Guards):**
     - Chặn từ ngữ hỏi tiền mặt/chuyển khoản: `re.search(r"chuyen khoan|tien mat|tai quay|\bcod\b", fq)` (line 1373) $\to$ trả về `(None, ev)`.
     - Chặn từ ngữ nhập kho: `re.search(r"nhap vao|tien hang nhap|nhap hang", fq)` (line 1371) $\to$ trả về `(None, ev)`.
     - Chặn tỷ lệ huỷ đơn không có từ khóa hợp lệ: line 1308 $\to$ trả về `(None, ev)`.
  3. **Nguyên lý hợp đồng khe cắm triệt để (Exhaustive Slot Principle):** `is_clean_slot_contract(q, fq, metric, ev, ds)` tại line 643 kiểm tra các điều kiện bổ sung trong câu hỏi. Nếu câu hỏi có modifier chưa được xử lý trong evidence (`ev`), engine lập tức từ chối trả lời (`val = None`).
  4. **Tích hợp Hybrid trong `predict_hybrid.py`:**
     - Tại `predict_hybrid.py:270-360`: Khi engine trả về `val is not None`, câu hỏi được xếp vào `answers[q["id"]]` với `source = "engine"`. Các trường `code = ""` và `output = ""` được gán rỗng tuân thủ FAQ BTC.
     - Khi `val is None` hoặc bị gate/slot contract loại bỏ: câu hỏi được đánh dấu `source = "abstain"` và chuyển vào danh sách `qwen_questions` (line 368).

### 1.2. Tập dữ liệu Huấn Luyện 3,000 câu và Database SQLite
- **Tập câu hỏi & đáp án:**
  - `train/train/questions.jsonl`: đúng 3,000 dòng JSON (`q["id"]`, `q["business_id"]`, `q["question"]`, `q["as_of_date"]`).
  - `train/train/answers.jsonl`: đúng 3,000 dòng JSON (`a["id"]`, `a["type"]`, `a["answer"]`).
  - Phân bổ các kiểu đáp án trong 3,000 câu train:
    - `number`: 1,884 câu (62.8%)
    - `percent`: 578 câu (19.3%)
    - `list`: 193 câu (6.4%)
    - `date`: 145 câu (4.8%)
    - `string`: 88 câu (2.9%)
    - `unanswerable`: 70 câu (2.3%)
    - `boolean`: 23 câu (0.8%)
    - `table`: 19 câu (0.6%)
- **Cơ sở dữ liệu SQLite các Store:**
  - Thư mục chuẩn hóa: `engine_v5/reports/normalized/train/` chứa chính xác 30 file `.sqlite` (`biz_101.sqlite` đến `biz_130.sqlite`) và 30 file `.schema.json`.
  - Schema chuẩn hóa mỗi database gồm 2 bảng hạt nhân:
    - `orders(order_id TEXT, date TEXT 'YYYY-MM-DD', revenue REAL, status TEXT, staff TEXT, customer TEXT)`
    - `lines(order_id TEXT, date TEXT 'YYYY-MM-DD', item TEXT, qty_base REAL, qty_sold REAL, unit TEXT, revenue REAL, status TEXT, staff TEXT, note TEXT)`
    - Các bảng phụ: `extras(kind, date, money)` (trade-in/warranty), `item_categories(norm_item, category, item_code)`, `customer_groups(norm_cust, customer_group)`.

### 1.3. Kết quả Chạy Thực Nghiệm Động Cơ Trên Toàn Bộ 3,000 Câu Train
- **Tổng số câu Engine Trả lời được:** 1,797 câu (59.9%).
  - Số câu đúng: 1,763 câu.
  - Số câu sai: 34 câu.
  - **Độ chính xác (Precision) của Engine:** **98.11%** (1,763 / 1,797).
- **Tổng số câu Engine Abstain:** 1,203 câu (40.1%).
  - Phân bổ kiểu đáp án của 1,203 câu abstain:
    - `number`: 646 câu (53.7%)
    - `percent`: 282 câu (23.4%)
    - `list`: 131 câu (10.9%)
    - `unanswerable`: 62 câu (5.2%)
    - `string`: 55 câu (4.6%)
    - `table`: 19 câu (1.6%)
    - `date`: 6 câu (0.5%)
    - `boolean`: 2 câu (0.2%)
- **Các dạng câu hỏi bị Engine Abstain điển hình:**
  1. *Tính đơn giá mặt hàng:* "xem giúp ngày 25/09/2025 cửa hàng bán Kẹo Alpenliebe 100g giá bao nhiêu một gói" $\to$ Gold `number = 12000`. (Engine không hỗ trợ tính toán đơn giá `revenue / qty`).
  2. *Truy vấn tên sản phẩm chuỗi:* "Mặt hàng bán chạy nhất tháng 6 năm 2026 là mặt hàng nào vậy?" $\to$ Gold `string = Mì Hảo Hảo tôm chua cay`. (Engine chủ yếu trả lời `ITEM_QTY` hoặc `ITEM_REVENUE`, không trả về tên chuỗi đơn lẻ).
  3. *Lỗi gõ Telex & sai chính tả:* "thangs 8/2025 bán Yakult 65ml dduwowcj bao nhiêu tiền", "thang 12/2025 ban tuong ot chinsu 250g duoc bao nhieu tien". (Engine regex bị trượt do gõ sai từ).
  4. *So sánh đa chiều hoặc nhóm khách hàng phức tạp.*

### 1.4. Phân loại 30 Store theo Lĩnh Vực Kinh Doanh (Domain Clustering)
Dựa trên `schema.json` và phân tích mặt hàng/dòng dữ liệu tại `scratch/survey_stores_catalog.py`:
- **Domain 1: Tạp hóa & Bách hóa (Grocery / Convenience)** — 10 stores:
  `biz_101` (40 q), `biz_102` (119 q), `biz_103` (119 q), `biz_107` (40 q), `biz_108` (119 q, có staff), `biz_109` (118 q, có staff), `biz_110` (40 q).
- **Domain 2: F&B Cà phê & Đồ uống (Cafe / Beverages)** — 5 stores:
  `biz_104` (119 q), `biz_105` (119 q), `biz_106` (119 q), `biz_111` (118 q), `biz_112` (118 q).
- **Domain 3: Vật liệu xây dựng & Nước khoáng (Building Supplies & Water)** — 6 stores:
  `biz_113` (40 q), `biz_114` (40 q), `biz_115` (118 q), `biz_116` (118 q), `biz_117` (118 q), `biz_118` (118 q).
- **Domain 4: Nhà thuốc & Dược phẩm (Pharmacy / Drugstore)** — 6 stores:
  `biz_119` (118 q), `biz_120` (118 q), `biz_121` (118 q), `biz_122` (118 q), `biz_123` (118 q, có staff), `biz_124` (118 q, có staff).
- **Domain 5: Nhà hàng, Quán ăn & Quán bia (Dining / Food & Beer)** — 6 stores:
  `biz_125` (40 q), `biz_126` (40 q), `biz_127` (118 q), `biz_128` (118 q), `biz_129` (118 q), `biz_130` (118 q).

### 1.5. Prompt Template Chuẩn đã Debug trên Qwen 4B
Tại `scratch/forward_test.py:198-218`, `export_for_training/README.md:97-111` và `qwen_pipeline/predict_hybrid.py:380-395`:
- **Loại bỏ thẻ `<think>`:** Gọi `tokenizer.apply_chat_template(msgs, tokenize=False, add_generation_prompt=True, enable_thinking=False)` với cờ `enable_thinking=False` triệt tiêu hoàn toàn block sinh reasoning gây tràn sequence length và hỏng cú pháp JSON.
- **Cấu trúc DDL Schema:** Cung cấp định nghĩa bảng tường minh `orders(...)` và `lines(...)` kèm kiểu dữ liệu, các giá trị hợp lệ của cột `status`, `payment`, `channel`, và danh sách mặt hàng mẫu (`items_sample`), nhân viên mẫu (`staff_sample`). Mô hình không phải tự đoán tên bảng hay tên cột.
- **Định dạng Assistant:** Chuỗi JSON thuần túy `{"sql": "SELECT ...", "type": "number|date"}`.

---

## 2. Logic Chain (Chuỗi Lập Luận Từ Quan Sát Đến Kết Luận)

1. **Từ Quan sát 1.3:** Engine tự thân đạt độ chính xác cực cao (**98.11%** trên 1,797 câu).
   $\to$ *Suy luận:* Bất kỳ can thiệp nào của mô hình LLM vào các câu engine đã trả lời đều gây nguy cơ thoái lui (regression). Do đó, triết lý **Engine-First** là tối thượng: Engine luôn được ưu tiên xử lý trước; LLM chỉ đóng vai trò cứu hộ (fallback) cho tập các câu mà engine abstain.
2. **Từ Yêu cầu R1 & Quan sát 1.3:** Trong quá khứ, file `engine_v5/dm/build_sql_sft.py` trích xuất SQL từ các câu engine *đã trả lời* (`val is not None`), dẫn đến việc huấn luyện model học lại các bài toán dễ mà engine vốn dĩ đã giải quyết tốt.
   $\to$ *Suy luận:* Cần đảo ngược cơ chế trích xuất: Chỉ lọc các câu `val is None` (engine abstain) trong 1,203 câu. Với các câu này, sinh câu lệnh SQL ứng viên, chạy thực thi trên SQLite của store đó, và so khớp kết quả thực thi với Gold Answer (`gold["answer"]`).
3. **Từ Quan sát 1.1 & 1.3 về Rò Rỉ Dữ Liệu (Data Leakage):**
   Nếu đưa Gold SQL hoặc đáp án Gold vào prompt huấn luyện, model sẽ bị overfit hoặc hallucinate khi suy luận trên test (nơi không có Gold).
   $\to$ *Suy luận:* Gold Answer và SQLite Database chỉ được dùng trong vai trò **Execution Verifier** ở môi trường backend ngoại tuyến (offline filtering sandbox). Prompt đầu vào gửi cho model (cả lúc train và lúc predict) tuyệt đối chỉ chứa: System Schema DDL + User Question + as_of_date.
4. **Từ Quan sát 1.4 về Phân Bổ Ngành Nghề:**
   30 store phân bổ thành 5 cụm ngành nghề độc lập (Tạp hóa, Cafe, Vật liệu, Hiệu thuốc, Nhà hàng). Nếu tách holdout ngẫu nhiên theo câu hỏi, dữ liệu cùng store sẽ vừa có trong train vừa có trong val (data leakage). Nếu tách holdout theo khối liền kề (ví dụ Fold 5: `biz_125-biz_130`), tập train sẽ hoàn toàn mất trắng miền Nhà hàng/Quán ăn!
   $\to$ *Suy luận:* Phải áp dụng **Stratified Store Holdout** (khoảng 6 store) gồm 1 store tiêu biểu từ mỗi cụm ngành nghề, cộng thêm 1 store đại diện cho thuộc tính nhân viên/dịch vụ phức tạp.
5. **Từ Quan sát 1.5 về Prompt Formatter:**
   Kinh nghiệm thực nghiệm trên 4B cho thấy lỗi phổ biến nhất là `SCHEMA_HALLUCINATION` (17.6%) và `SQL_SYNTAX_ERROR` (17.2%) do model đoán tên bảng (`products`, `sales`) hoặc sinh thẻ `<think>...</think>` chiếm hết budget `max_new_tokens`.
   $\to$ *Suy luận:* Bắt buộc cấu trúc prompt SFT phải chuẩn hóa theo DDL orders/lines, có `enable_thinking=False`, và output schema định dạng JSON compact duy nhất.

---

## 3. Caveats (Các Giới Hạn & Vùng Cần Lưu Ý)

1. **Khả năng sinh SQL cho các câu Abstain (Coverage of SQL Candidates):**
   Trong 1,203 câu engine abstain, có 646 câu `number` và 282 câu `percent`. Một số câu hỏi đòi hỏi logic SQL nâng cao (ví dụ: `GROUP BY item ORDER BY count DESC LIMIT 1`, hoặc tính toán đơn giá `revenue / qty`, hoặc so sánh `LAG() OVER (...)`). Bộ sinh SQL fallback cần có các template SQL linh hoạt hoặc dùng kỹ thuật synth SQL dựa trên AST để bao phủ các dạng này.
   *Lưu ý:* Có 70 câu unanswerable và 19 câu table trong train answers; đối với các câu unanswerable thực sự, nhãn hợp lệ là abstain (`"type": "abstain"`).
2. **Cân đối số lượng mẫu SFT sau lọc Execution-Verified:**
   Sau khi lọc các câu engine abstain khớp với Gold qua SQLite, số lượng mẫu SFT dự kiến sẽ dao động trong khoảng 250 - 500 mẫu chất lượng cao (golden pairs). Mẫu số lượng này là lý tưởng cho việc fine-tune QLoRA trên Qwen 9B với 3-5 epochs mà không gây over-fitting.
3. **Môi trường Thực thi RTX 3050 (6GB VRAM):**
   Sequence length cho prompt SFT phải được khống chế nghiêm ngặt: `max_seq_length <= 384` tokens. Do đó, phần `items_sample` và `staff_sample` trong prompt không được nhồi nhét quá dài (cắt tỉa `top_items[:15]` và `staff[:5]`).

---

## 4. Conclusion (Đề Xuất Hành Động Toàn Diện Cho Triển Khai)

### 4.1. Bộ lọc Sinh Dữ Liệu SFT Engine Abstain (`generate_sft_fallback.py`)
Quy trình trích xuất gồm 4 bước:
1. Duyệt qua 3,000 câu train với database chuẩn hóa của 30 store.
2. Chạy `val, ev = engine.answer(ds, q["question"], asof)`. Loại bỏ tất cả câu có `val is not None` và thỏa mãn `is_clean_slot_contract` (bỏ qua ~1,797 câu engine trả lời đúng).
3. Với ~1,203 câu abstain còn lại, áp dụng cơ chế sinh SQL ứng viên (SQL candidate templates / query synthesis) cho các dạng phổ biến: Đơn giá (`revenue / qty_sold`), Top mặt hàng theo doanh thu/số lượng, Doanh thu sản phẩm có lỗi chính tả, Tổng tiền theo danh mục/thương hiệu.
4. Chạy câu SQL ứng viên trên file SQLite tương ứng bằng SQLite read-only connection:
   $$\text{Output}_{\text{SQL}} == \text{Gold Answer} \pm \epsilon$$
   Nếu khớp: lưu mẫu vào tập SFT.
   Nếu không khớp hoặc lỗi SQL: loại bỏ.
   Tuyệt đối **không đưa Gold Answer hay Gold SQL** vào input messages của prompt.

### 4.2. Đề Xuất Danh Sách 6 Store Holdout Độc Lập
Đề xuất 6 store đại diện hoàn toàn độc lập với tập huấn luyện:
| STT | Store ID | Tên / Cụm Ngành Nghề | Số câu hỏi | Đặc điểm kiểm thử |
|---|---|---|:---:|---|
| 1 | `biz_103` | Tạp hóa / Tiện lợi | 119 | Tạp hóa tiêu chuẩn, không có nhân viên |
| 2 | `biz_104` | Cà phê & Đồ uống | 119 | Chuỗi đồ uống, có kích cỡ (M), nhiều loại đơn vị |
| 3 | `biz_115` | Vật liệu xây dựng | 118 | Hàng hóa có bao, kg, quy cách xây dựng |
| 4 | `biz_120` | Nhà thuốc / Dược phẩm | 118 | Thuốc theo vỉ, hộp, viên, khách lẻ |
| 5 | `biz_128` | Nhà hàng / Quán ăn | 118 | Dịch vụ, lẩu, món ăn, thức uống đi kèm |
| 6 | `biz_124` | Nhà thuốc có Nhân viên | 118 | Đánh giá trường `staff` và giao dịch theo ca |
- **Tổng quy mô Holdout:** **710 câu hỏi** (23.7% toàn tập).
- **Tập Train còn lại:** 24 store với **2,290 câu hỏi** (76.3% toàn tập).
- Đảm bảo tính phân lập 100%: Toàn bộ câu hỏi của 6 store trên tuyệt đối không xuất hiện trong tập huấn luyện SFT (`train_sft.jsonl`), chỉ dùng để đo lường tại Cổng Kiểm Tra 3 (Gate 3 - Wilson LB $\ge 0.9$).

### 4.3. Cấu Trúc Prompt Template Chuẩn
Mẫu format chuẩn cho mỗi mẫu SFT JSONL (`messages` list):
```json
{
  "custom_id": "q_xxxxxxxxxxxx",
  "store": "biz_103",
  "split": "train",
  "messages": [
    {
      "role": "system",
      "content": "You are DataMate, a Vietnamese tabular QA planner. Convert the question into ONE read-only SQLite SELECT query over the normalized schema.\nOutput ONLY JSON: {\"sql\": \"SELECT ...\", \"type\": \"number|date\"}.\n\nNORMALIZED SQLITE SCHEMA:\norders(order_id TEXT, date TEXT 'YYYY-MM-DD', revenue REAL, status TEXT, staff TEXT, customer TEXT)\nlines(order_id TEXT, date TEXT 'YYYY-MM-DD', item TEXT, qty_base REAL, qty_sold REAL, unit TEXT, revenue REAL, status TEXT, staff TEXT)\nRules: revenue is after discount; exclude status 'cancel' and 'return' for revenue and order counts; dates are inclusive; money is integer VND.\nbusiness={biz_id} range={date_min}..{date_max}\nitems_sample=[{sample_items_15}]\nstaff_sample=[{sample_staff_5}]"
    },
    {
      "role": "user",
      "content": "Câu hỏi: {question}\nNgày neo (as-of): {as_of_date}"
    },
    {
      "role": "assistant",
      "content": "{\"sql\": \"{verified_sql}\", \"type\": \"{typ}\"}"
    }
  ]
}
```
*Lưu ý khi tokenize:* Luôn gọi `enable_thinking=False` để mô hình trả lời trực tiếp JSON không chứa thẻ `<think>`.

---

## 5. Verification Method (Phương Pháp Kiểm Chứng Độc Lập)

Người nhận bàn giao hoặc kiểm thử viên độc lập có thể kiểm chứng toàn bộ các kết luận trên bằng các bước cụ thể:

1. **Kiểm tra tính đúng đắn của Engine và số lượng Abstain trên toàn bộ 3,000 câu:**
   Chạy lệnh:
   ```bash
   python scratch/survey_engine_train.py
   ```
   *Kết quả xác minh:* In ra `Total questions: 3000`, `Engine Answered: 1797 (59.9%)`, `Engine Abstained: 1203 (40.1%)`, `Accuracy: 98.11%`.

2. **Kiểm tra tính phân lập không rò rỉ của 6 Store Holdout:**
   Chạy lệnh PowerShell / Python kiểm tra giao tập:
   ```bash
   python -c "import json; holdout={'biz_103','biz_104','biz_115','biz_120','biz_128','biz_124'}; qs=[json.loads(l) for l in open('train/train/questions.jsonl', encoding='utf-8')]; print('Holdout Qs:', sum(1 for q in qs if q['business_id'] in holdout)); print('Train Qs:', sum(1 for q in qs if q['business_id'] not in holdout))"
   ```
   *Kết quả xác minh:* In ra `Holdout Qs: 710`, `Train Qs: 2290`, tổng đúng bằng 3000 và không có bất kỳ store ID nào thuộc holdout xuất hiện trong train.

3. **Kiểm tra cơ chế Execution-Verified trên SQLite:**
   Chọn ngẫu nhiên một câu hỏi trong tập đã sinh, trích xuất chuỗi `sql`, kết nối tới `engine_v5/reports/normalized/train/{store}.sqlite` ở chế độ read-only và thực thi:
   ```python
   import sqlite3
   con = sqlite3.connect("file:engine_v5/reports/normalized/train/biz_101.sqlite?mode=ro", uri=True)
   res = con.execute("SELECT ...").fetchone()[0]
   ```
   Xác nhận `res == gold_answer`.

4. **Kiểm tra Prompt không rò rỉ Gold:**
   Kiểm tra toàn bộ file JSONL sinh ra:
   - Các trường `messages[0]['content']` (system) và `messages[1]['content']` (user) không chứa từ khóa SQL, câu lệnh SQL hoặc số đáp án gold.
