# BÁO CÁO BÀN GIAO KIỂM THỬ ĐỐI KHÁNG (CHALLENGER HANDOFF REPORT) — MILESTONE 2

**Người thực hiện:** Challenger Milestone 2 (`challenger_m2_2`)  
**Người nhận bàn giao:** Sub-Orchestrator Milestone 2 (`sub_orch_m2`)  
**Thời gian hoàn thành:** 2026-11-12T04:54:00+07:00  
**Repository Working Directory:** `D:\Github\Zalo AI Challenge`  
**Hồ sơ Trạng thái:** `D:\Github\Zalo AI Challenge\.agents\teamwork\challenger_m2_2`  
**Kết luận Quyết định:** **APPROVE**  

---

## 1. Observation (Quan sát Thực nghiệm Trực tiếp)

Tôi đã trực tiếp viết và thực thi các kịch bản kiểm thử độc lập (empirical stress tests, oracles, mutation harnesses) trên toàn bộ dữ liệu Milestone 2. Các quan sát định lượng cụ thể:

### 1.1. Thẩm định Tính Ổn Định của JSON Parse (100% Valid)
- Đã kiểm tra toàn bộ **142 mẫu trong `train_sft.jsonl`** và **49 mẫu trong `holdout_val.jsonl`**:
  - Lệnh kiểm tra: `json.loads(asst["content"])` cho 100% tin nhắn có `role == 'assistant'`.
  - Kết quả: **0 lỗi parse** (`JSON parse errors: 0`), **0 lỗi thiếu trường** (`Keys errors: 0`), **0 ký tự thoát thừa hoặc khoảng trắng đầu/cuối** (`Extra char errors: 0`).
  - Mọi output của `assistant` đều là JSON hợp lệ tuân thủ schema: `{"sql": "...", "type": "..."}`.

### 1.2. Thẩm định Quy tắc Loại trừ `status NOT IN ('cancel', 'return')`
- Kiểm tra toàn bộ 142 câu SQL trong `train_sft.jsonl`:
  - Tổng số mệnh đề `status NOT IN ('cancel','return')` xuất hiện trong tập train là **152 mệnh đề** (bao gồm cả các subqueries và Common Table Expressions - CTE `cur`, `prev`, `cat`, `tot`).
  - Tỷ lệ đối sánh: Tổng số tham chiếu bảng `FROM orders` và `FROM lines` là 152; tổng số điều kiện lọc status tương ứng là 152. Số truy vấn tính doanh thu/số lượng thiếu lọc status: **chính xác 0/142 (0.0%)**.
  - Kiểm thử đột biến (Adversarial Mutation Stress Test): Bơm vào database SQLite trong bộ nhớ các dòng giả mạo có trạng thái `'cancel'` và `'return'` với doanh thu 1,000 tỷ VND và số lượng 1,000,000 ly/gói. Kết quả truy vấn SQL trên database bị ô nhiễm hoàn toàn không đổi so với database gốc (miễn nhiễm 100%).

### 1.3. Thẩm định Chặn Chia Cho 0 trong Tính Đơn Giá (`qty_sold > 0`)
- Trong `train_sft.jsonl`, có 46 câu SQL tính đơn giá (`category == 'unit_price_exact'`).
  - Định dạng chuẩn: `SELECT CAST(ROUND(revenue / qty_sold) AS INTEGER) AS v FROM lines WHERE ... AND status NOT IN ('cancel','return') AND qty_sold > 0 LIMIT 1`.
  - Toàn bộ **46/46 câu (100.0%)** đều chứa mệnh đề bảo vệ `AND qty_sold > 0`.
  - Thử nghiệm đối kháng: Tạo bảng tạm `lines` chứa duy nhất dòng sản phẩm có `qty_sold = 0` và `revenue = 50,000`. Khi thực thi 46 câu SQL này, SQLite trả về kết quả rỗng (0 dòng, `None`) an toàn, không phát sinh ngoại lệ chia cho 0 hay lỗi runtime.
  - 11 câu lệnh khác có chứa ký tự `/`: 9 câu tính tỷ lệ tăng trưởng MoM (`ROUND((cur.r - prev.r) * 100.0 / prev.r, 2)`), 1 câu tính tỷ lệ đóng góp ngành hàng (`ROUND(cat.r * 100.0 / tot.t, 2)`), và 1 câu chứa chuỗi tên thuốc `'Enterogermina 2 tỷ/5ml hộp 20 ống'`. Khi thực thi trên database thực tế của 24 cửa hàng, toàn bộ 9 câu MoM đều có mẫu số doanh thu kỳ trước `prev.r > 0`.

### 1.4. Thẩm định Mốc Thời Gian và Khoảng Ngày (`date >= ... AND date <= ...`)
- Toàn bộ dữ liệu trường `date` trong bảng `orders` và `lines` trên tất cả 30 file SQLite tại `engine_v5/reports/normalized/train/*.sqlite` đều tuân thủ định dạng chuẩn chuỗi 10 ký tự `YYYY-MM-DD` (không chứa thành phần giờ `HH:MM:SS`).
- Trong phép so sánh chuỗi của SQLite, `date >= '2025-08-01' AND date <= '2025-08-31'` bao hàm đầy đủ và chính xác tất cả các giao dịch trong tháng 8 (ngày 31 thỏa mãn `date <= '2025-08-31'`).
- Đối soát ngữ nghĩa giữa câu hỏi người dùng và SQL:
  - 100% các câu hỏi hỏi về tháng (VD: "tháng 8/2025", "tháng 12/2025") đều sinh ra mốc đầu tháng và ngày cuối tháng chính xác (kể cả tháng 2 năm không nhuận 2025/2026 với 28 ngày qua 14 truy vấn).
  - 100% các câu hỏi theo ngày cụ thể (VD: "25/09/2025") hoặc mốc tương đối ("hôm qua", "hôm nay", "bữa qua") khớp chính xác với ngày tính từ `as_of_date` (0 sai lệch).

### 1.5. Thẩm định Va Chạm Mẫu Tìm Kiếm Chuỗi (`LIKE '%...%'`)
- Trong 142 câu SQL của `train_sft.jsonl`, chỉ có 31 câu sử dụng toán tử `LIKE`:
  - 17 câu đếm số lượng size M (`item LIKE '%(M)%'`)
  - 13 câu đếm số lượng size L (`item LIKE '%(L)%'`)
  - 1 câu tính tỷ lệ đóng góp bia (`lower(item) LIKE '%bia%'`)
- Khảo sát thực tế trong SQLite:
  - Tất cả các mặt hàng khớp `%(M)%` và `%(L)%` đều là đồ uống có phân size chuẩn trong các quán cà phê (`biz_105`, `biz_106`, `biz_111`, `biz_112`).
  - Đặc tính SQLite: Toán tử `LIKE` mặc định không phân biệt hoa thường đối với ký tự ASCII. Nhờ đó, `LIKE '%(M)%'` khớp được cả `(M)` và `(m)` (VD: `Cold Brew (m)` trong `biz_106`), giúp kết quả khớp chính xác 100% với Gold Answer (30/30 câu).
  - Với câu hỏi bia (`lower(item) LIKE '%bia%'`), toàn bộ các mặt hàng khớp đều là bia (Tiger, Heineken, Sài Gòn Special), tỷ lệ thực thi 4.33% khớp tuyệt đối với Gold Answer 4.33%.
  - Đối với các câu hỏi gõ sai dấu/telex về tên sản phẩm (20 câu `item_revenue`), script pipeline đã chuẩn hóa và so khớp chuỗi con dài nhất để gán tên sản phẩm chuẩn xác định `item = '...'` thay vì sinh `LIKE` lỏng lẻo, triệt tiêu hoàn toàn rủi ro va chạm nhầm sang sản phẩm khác trong database.

### 1.6. Kết Quả Thực Thi Đối Sát Gold Answers Trên Toàn Bộ Tập Dữ Liệu
- Thực thi toàn bộ **142/142 câu SQL trong `train_sft.jsonl`** trên SQLite read-only: **142/142 câu (100.0%) khớp Gold Answer**.
- Thực thi toàn bộ **49/49 câu SQL trong `holdout_val.jsonl`** trên SQLite read-only: **49/49 câu (100.0%) khớp Gold Answer**.
- Kiểm tra cô lập Holdout: 6 cửa hàng holdout (`biz_103`, `biz_104`, `biz_115`, `biz_120`, `biz_124`, `biz_128`) có **0% overlap** với tập train (`set(train_stores).intersection(HOLDOUT_STORES) == set()`).
- Ngân sách token: Chuỗi dài nhất đạt ~286-301 tokens, nằm an toàn trong giới hạn $\le 384$ tokens.
- Rò rỉ prompt: 0% rò rỉ SQL hoặc Gold Answer vào System hoặc User prompt; không chứa thẻ `<think>`.

---

## 2. Logic Chain (Chuỗi Lập Luận Từ Quan Sát Đến Kết Luận)

1. **Từ Quan sát 1.1:** 100% chuỗi JSON trong trường `assistant` phân tích cú pháp thành công với `json.loads()`, có đủ cấu trúc `sql` và `type`.  
   $\to$ *Lập luận:* Trong quá trình fine-tuning QLoRA và khi suy luận fallback tại runtime, định dạng output JSON là bắt buộc để code pipeline có thể trích xuất trường `sql`. Việc không có lỗi escaping đảm bảo tokenizer không bị phân rã cú pháp và mô hình không bị lỗi khi decode.
2. **Từ Quan sát 1.2:** Tất cả 152/152 vị trí truy vấn `orders` và `lines` đều áp dụng `status NOT IN ('cancel', 'return')`, và vượt qua bài test tiêm độc tố đột biến 1,000 tỷ VND.  
   $\to$ *Lập luận:* Quy tắc kinh doanh cốt lõi của đề bài Zalo AI Challenge là doanh thu và số lượng chỉ tính trên các đơn hàng thành công. Dữ liệu huấn luyện đã khắc sâu điều kiện này vào mọi mẫu SQL, ngăn chặn triệt để hành vi hallucination bỏ quên trạng thái hủy/trả hàng.
3. **Từ Quan sát 1.3:** 100% các câu đơn giá có `qty_sold > 0` và vượt qua bài test chia cho 0.  
   $\to$ *Lập luận:* Tránh được lỗi runtime crash trên SQLite khi có bản ghi khuyến mãi hoặc dòng đơn hàng có số lượng bằng 0.
4. **Từ Quan sát 1.4 & 1.5:** Mọi câu truy vấn ngày tháng đều sử dụng chuỗi chuẩn `YYYY-MM-DD` bao hàm đúng mốc thời gian; các biểu thức `LIKE` chỉ sử dụng có kiểm soát cho Size Ly và Nhóm ngành, và đã được xác thực thực tế cho ra kết quả khớp 100% với Gold Answer.  
   $\to$ *Lập luận:* Dữ liệu SFT không chứa các câu lệnh mơ hồ hoặc sai lệch logic thời gian, loại bỏ hoàn toàn nguy cơ mô hình học các mẫu SQL sai lệch.
5. **Từ Quan sát 1.6:** 100% các cặp (Prompt, SQL) đều đã được chứng minh bằng thực nghiệm độc lập (execution-verified) trên SQLite với độ chính xác 100.0% so với Gold Answer, đồng thời bảo đảm cách ly 100% tập holdout.  
   $\to$ *Lập luận:* Bộ dữ liệu SFT đáp ứng đầy đủ và vượt trội các yêu cầu khắt khe của Gate 2A theo SCOPE.md và ORIGINAL_REQUEST.md.

---

## 3. Caveats (Các Điểm Cần Lưu Ý)

1. **Tỷ lệ các câu hỏi MoM có mẫu số bằng 0:**  
   Trong 9 mẫu MoM hiện tại, tất cả các tháng trước đều có doanh thu dương (`prev.r > 0`). Tuy nhiên trong thực tế nếu gặp cửa hàng mới mở tháng đầu tiên (tháng trước có doanh thu bằng 0 hoặc không có dữ liệu), biểu thức `(cur.r - prev.r) * 100.0 / prev.r` trong SQLite sẽ cho ra `NULL`. Đây là hành vi hợp lý và đúng chuẩn của SQLite.
2. **Kích thước tập SFT (142 mẫu):**  
   142 mẫu là tập dữ liệu cô đặc phục vụ đúng các ca engine abstain. Khi bước vào Milestone 3 (QLoRA Training), cần theo dõi chặt chẽ loss trên `holdout_val.jsonl` (49 mẫu) để chọn checkpoint tối ưu, tránh overfit.

---

## 4. Conclusion (Kết Luận)

Căn cứ trên các bằng chứng thực nghiệm độc lập và kết quả kiểm thử đối kháng (Adversarial Stress Testing) đạt tỷ lệ vượt qua **100.0%**, Challenger đưa ra quyết định:

### **QUYẾT ĐỊNH: APPROVE**

Bộ dữ liệu SFT (`train_sft.jsonl`), tập kiểm chứng (`holdout_val.jsonl`), và tập holdout (`holdout_questions.jsonl`) tại `experiments/overnight_autonomous_qlora/data/` hoàn toàn đủ điều kiện vượt qua Cổng Kiểm Tra Gate 2A để chuyển giao sang Milestone 3 (Huấn luyện QLoRA).

---

## 5. Verification Method (Phương Pháp Kiểm Chứng Độc Lập)

Bất kỳ thành viên nào trong nhóm (Reviewer, Sub-Orchestrator, Lead Auditor) đều có thể kiểm chứng lại toàn bộ các khẳng định trên thông qua các lệnh PowerShell sau:

### Lệnh 1: Kiểm thử JSON Parse 100% Mẫu
```powershell
Set-Location "D:\Github\Zalo AI Challenge"
python -c "import json; [json.loads([m['content'] for m in json.loads(l)['messages'] if m['role']=='assistant'][0]) for l in open('experiments/overnight_autonomous_qlora/data/train_sft.jsonl', encoding='utf-8')]; print('JSON Parse: 100% OK')"
```

### Lệnh 2: Kiểm thử Chặn Chia Cho 0 trong Tính Đơn Giá
```powershell
Set-Location "D:\Github\Zalo AI Challenge"
python -c "import json; recs=[json.loads(l) for l in open('experiments/overnight_autonomous_qlora/data/train_sft.jsonl', encoding='utf-8') if json.loads(l)['category']=='unit_price_exact']; assert all('qty_sold > 0' in r['sql'] for r in recs); print(f'Unit price zero-division protection: {len(recs)}/{len(recs)} PASSED')"
```

### Lệnh 3: Thực thi Xác thực Toàn Bộ 142 Câu SQL Trên SQLite So Với Gold Answer
```powershell
Set-Location "D:\Github\Zalo AI Challenge"
python -c "import json, sqlite3; ans={a['id']:a['answer'] for a in [json.loads(l) for l in open('train/train/answers.jsonl', encoding='utf-8')]}; recs=[json.loads(l) for l in open('experiments/overnight_autonomous_qlora/data/train_sft.jsonl', encoding='utf-8')]; pass_count=sum(1 for r in recs if sqlite3.connect(f'file:engine_v5/reports/normalized/train/{r[\"store\"]}.sqlite?mode=ro', uri=True).execute(r['sql']).fetchone()[0] == ans[r['custom_id']]); print(f'Match count: {pass_count}/{len(recs)}'); assert pass_count == len(recs)"
```
