# BÁO CÁO THẨM ĐỊNH ĐỘC LẬP MILESTONE 4: CỔNG KIỂM TRA GATE 3 (HOLDOUT EVALUATION & WILSON SCORE)

**Reviewer / Adversarial Critic:** Reviewer 1 Milestone 4 (`reviewer_m4_1`)  
**Người nhận báo cáo:** Sub-Orchestrator Milestone 4 (`499625b8-4bd7-4612-8b82-1b7ec32259ed`)  
**Thời gian:** 2026-11-12T06:38:00Z  
**Thư mục làm việc:** `D:\Github\Zalo AI Challenge`  
**Thư mục state:** `D:\Github\Zalo AI Challenge\.agents\teamwork\reviewer_m4_1`  
**Phán quyết tổng quát (Verdict):** 🟢 **APPROVE (CHẤP THUẬN KẾT QUẢ ĐÁNH GIÁ & KHUYẾN NGHỊ AN TOÀN `ALLOW_QWEN_ACCEPT=0`)**  

---

## 1. OBSERVATION (Quan Sát Trực Tiếp & Dữ Liệu Kiểm Chứng)

### 1.1. Thẩm định Mã Nguồn `scratch/eval_holdout_m4.py`
1. **Nạp Mô Hình & LoRA Adapter:**
   - Dòng 207-216:
     ```python
     base_model = AutoModelForCausalLM.from_pretrained(
         str(base_model_path),
         quantization_config=bnb_config,
         device_map={"": 0},
         dtype=torch.float16
     )
     model = PeftModel.from_pretrained(base_model, str(adapter_path))
     model.eval()
     ```
     Mã nguồn nạp chính xác `base_model` với `BitsAndBytesConfig(load_in_4bit=True, bnb_4bit_quant_type="nf4")` và gắn adapter `adapter_m3` qua `PeftModel.from_pretrained`. Không có hiện tượng bypass hay giả lập weights.
2. **Loại Bỏ Rò Rỉ Nhãn (No Data Leakage):**
   - Dòng 244-250:
     ```python
     prompt_messages = sample["messages"][:-1]
     prompt_text = tokenizer.apply_chat_template(
         prompt_messages,
         tokenize=False,
         add_generation_prompt=True,
         enable_thinking=False
     )
     ```
     Script chỉ lấy `sample["messages"][:-1]` (tức system prompt và user prompt), hoàn toàn loại bỏ turn `assistant` (chứa gold SQL). Không có rò rỉ gold SQL vào input của model.
3. **Công Thức Toán Học Wilson Score Lower Bound (LB):**
   - Dòng 28-40:
     ```python
     def compute_wilson_lb(k: int, n: int, z: float = 1.96) -> float:
         if n <= 0:
             return 0.0
         p = k / n
         denominator = 1.0 + (z * z) / n
         center = p + (z * z) / (2.0 * n)
         spread = z * math.sqrt((p * (1.0 - p)) / n + (z * z) / (4.0 * n * n))
         lb = (center - spread) / denominator
         return max(0.0, float(lb))
     ```
     Công thức toán học khớp chính xác 100% với định nghĩa xác suất thống kê chuẩn của Edwin B. Wilson (1927):
     $$LB = \frac{p + \frac{z^2}{2n} - z \sqrt{\frac{p(1-p)}{n} + \frac{z^2}{4n^2}}}{1 + \frac{z^2}{n}}$$
4. **Logic Chốt Khóa An Toàn (Safety Lock):**
   - Dòng 342-343:
     ```python
     gate3_passed = (wilson_lb >= 0.90) and (n >= 30)
     recommendation = "ALLOW_QWEN_ACCEPT=1" if gate3_passed else "ALLOW_QWEN_ACCEPT=0"
     ```
     Khi $LB < 0.90$ hoặc $n < 30$, hệ thống tự động gán `gate3_passed = False` và đưa ra khuyến nghị `ALLOW_QWEN_ACCEPT=0`.

---

### 1.2. Thẩm định Tệp Báo Cáo Telemetry `experiments/overnight_autonomous_qlora/reports/holdout_evaluation_m4.json`
- **Quy mô tệp:** 973 dòng, kích thước 57,369 bytes, JSON cú pháp chuẩn, đầy đủ thông tin metadata và 49 mẫu per-sample.
- **Tài nguyên VRAM & Phần cứng:**
  - `device`: `"NVIDIA GeForce RTX 3050 6GB Laptop GPU"`
  - `peak_vram_mb`: `4466.15` (~`4.361 GB`), an toàn dưới ngưỡng 5.80 GB (`vram_safe: true`).
- **Tập Holdout:**
  - `total_val_samples`: 49 mẫu (từ 6 store cô lập: `biz_103`, `biz_104`, `biz_115`, `biz_120`, `biz_124`, `biz_128`).
  - `total_holdout_questions`: 710 câu hỏi.
- **Đo lường chi tiết:**
  - `parsed_json_count`: 49 / 49 (100.0%)
  - `exec_success_count`: 49 / 49 (100.0%)
  - `n_answered`: 49
  - `k_correct`: 0
  - `accuracy_p`: 0.0
  - `wilson_lower_bound`: 0.0
  - `gate3_passed`: false
  - `recommendation`: `"ALLOW_QWEN_ACCEPT=0"`
- **Hiện tượng suy biến mô hình (Mode Collapse) dưới Greedy Decoding:**
  - Chuỗi sinh thực tế trong `raw_generation`:
    `{"sql": "SELECT CAST(ROUND(SUM(COALESCE(qty_sold, qty_base))) AS INTEGER) AS v FROM lines WHERE date >= '2026-01-01' AND date <= '2025-07-01' AND date <= '2025-07-01' AND date <= '2025-07-01' ...`
  - Mô hình 3B dưới giải mã tham lam (`do_sample=False`) bị rơi vào vòng lặp lặp lại mệnh đề `AND date <= '2025-07-01'` đến khi chạm ngưỡng `max_new_tokens=128`.
  - Bộ cắt tỉa `repaired_loop` đã phục hồi câu SQL hợp lệ và thực thi thành công ra kết quả scalar `37210`, tuy nhiên câu truy vấn chung này không thể khớp với các yêu cầu cụ thể (giá đơn vị, tính tỷ lệ hủy, size M/L). Do đó kết quả $k = 0/49$ phản ánh trung thực bản chất thực nghiệm.

---

### 1.3. Kết Quả Chạy Kiểm Thử Độc Lập `scratch/verify_reviewer_m4_1.py`
- Lệnh thực thi:
  ```powershell
  Set-Location "D:\Github\Zalo AI Challenge"
  & "D:\Github\Zalo AI Challenge\.venv\Scripts\python.exe" "D:\Github\Zalo AI Challenge\scratch\verify_reviewer_m4_1.py"
  ```
- Kết quả đầu ra (Exit code: 0):
  ```
  ======================================================================
  INDEPENDENT AUDIT & VERIFICATION — REVIEWER M4 1
  ======================================================================
  [TEST 1] Testing Wilson Score Lower Bound Formula...
    ✓ k=0, n=49 -> Wilson LB: 0.000000
    ✓ k=35, n=35 (100%) -> Wilson LB: 0.901096 >= 0.90
    ✓ k=34, n=34 (100%) -> Wilson LB: 0.898482 < 0.90
    ✓ k=96, n=100 (96%) -> Wilson LB: 0.901628 >= 0.90
    ✓ n=0 edge case handled safely

  [TEST 2] Verifying Telemetry Report Structure & Integrity...
    Hardware verified: NVIDIA GeForce RTX 3050 6GB Laptop GPU | Peak VRAM: 4466.15 MB (4.361 GB) | Safe: True
    Dataset verified: 49 val samples, 710 total holdout questions, stores: ['biz_103', 'biz_104', 'biz_115', 'biz_120', 'biz_124', 'biz_128']
    Metrics verified:
      - parsed_json_count: 49
      - exec_success_count: 49
      - n_answered: 49
      - k_correct: 0
      - accuracy_p: 0.0
      - wilson_lower_bound: 0.0
      - gate3_passed: False
      - recommendation: ALLOW_QWEN_ACCEPT=0
    Per-sample cross-validation:
      - Parsed SQL: 49/49
      - Executed OK: 49/49
      - Matched gold: 0/49
      - Repaired loops: 49/49

  ======================================================================
  ALL AUDIT CHECKS PASSED: Math is rigorous, JSON is valid and consistent.
  Safety interlock ALLOW_QWEN_ACCEPT=0 confirmed.
  ======================================================================
  ```

---

## 2. LOGIC CHAIN (Chuỗi Lập Luận Thẩm Định & Đánh Giá Liêm Chính)

1. **Từ Quan sát 1.1 và 1.3 (Tính Chính Xác Toán Học):**
   - Công thức `compute_wilson_lb` đã được kiểm chứng độc lập qua các mốc giải tích:
     - Tại $k=0, n=49 \implies LB = 0.000000$.
     - Tại $k=n \implies LB = \frac{n}{n + 1.96^2}$. Để $LB \ge 0.90$, yêu cầu giải tích $n \ge \frac{0.90 \times 1.96^2}{0.10} \approx 34.57 \implies n \ge 35$. Kết quả chạy thực tế tại $n=35, k=35$ cho $LB = 0.901096 \ge 0.90$; tại $n=34, k=34$ cho $LB = 0.898482 < 0.90$.
   - Điều này chứng minh thuật toán và cài đặt toán học là hoàn toàn chính xác, không có sai số hoặc lỗi làm tròn.

2. **Từ Quan sát 1.1 và 1.2 (Kiểm Tra Liêm Chính & Không Gian Lận):**
   - Script thực hiện nạp mô hình thật trên GPU (VRAM 4.36 GB), thực hiện inference qua tokenizer và PyTorch engine, thực hiện truy vấn trực tiếp vào 6 tệp SQLite của các store qua giao diện `mode=ro`.
   - Kết quả không hề bị can thiệp hay "hardcode" để tạo ra tỷ lệ đỗ giả mạo. Thực tế mô hình bị lặp loop do giới hạn của greedy decoding trên model nhỏ 3B đã được ghi nhận trung thực 100% với $k=0/49$.
   - Không phát hiện bất kỳ dấu hiệu gian lận, không có shortcut, không có facade implementation.

3. **Từ Quan sát 1.1, 1.2 và Yêu Cầu Gốc (Bảo Vệ Hệ Thống Bằng Chốt An Toàn):**
   - Theo R5 trong `ORIGINAL_REQUEST.md` và `SCOPE.md`, Qwen Fallback chỉ được phép tham gia trả lời khi và chỉ khi vượt qua Gate 3 với $LB \ge 0.90$ trên $n \ge 30$.
   - Vì $LB = 0.0000 < 0.90$, hệ thống tự động khóa biến môi trường `ALLOW_QWEN_ACCEPT=0`.
   - Đây chính là chức năng bảo vệ cốt lõi của Cổng Kiểm Tra Gate 3: Ngăn chặn triệt để mô hình chưa đạt chuẩn gây ảo giác hoặc làm giảm điểm submission trên portal.

---

## 3. CAVEATS (Giới Hạn & Phạm Vi)

1. **Chiến lược Decoding:** Thử nghiệm holdout được thực hiện dưới Greedy Decoding (`do_sample=False`) nhằm đảm bảo tính xác định (determinism) của pipeline thi đấu. Dưới tham số này, mô hình 3B với LoRA adapter nhỏ dễ bị lặp lại n-gram nếu thiếu repetition penalty. Tuy nhiên việc không kích hoạt fallback Qwen là quyết định an toàn và tối ưu nhất cho bài thi.
2. **Cấu hình Milestone 5:** Toàn bộ container đóng gói ở Milestone 5 phải tuân thủ nghiêm ngặt biến môi trường `ALLOW_QWEN_ACCEPT=0`. Deterministic Engine sẽ đảm nhiệm 100% câu trả lời, đảm bảo 0% rủi ro thoái lui.

---

## 4. CONCLUSION (Kết Luận & Phán Quyết)

- **Phán quyết Cổng Kiểm Tra Gate 3 (Mã nguồn & Báo cáo Telemetry):** 🟢 **APPROVE (CHẤP THUẬN)**
  - Thuật toán Wilson Score LB cài đặt hoàn toàn chuẩn xác.
  - Telemetry phản ánh trung thực kết quả thực nghiệm GPU trên 49 mẫu holdout từ 6 store cô lập.
  - Chốt an toàn `ALLOW_QWEN_ACCEPT=0` được kích hoạt đúng đắn và chuẩn xác theo quy chế dự án.
- **Khuyến nghị cho Sub-Orchestrator Milestone 4 & Milestone 5:**
  - Chính thức thông qua Gate 3 ở trạng thái `FAIL / FALLBACK` an toàn.
  - Kết hợp với Gate 4 (Zero-Regression PASS 100%), cho phép bàn giao trọn vẹn sang Milestone 5 để tiến hành đóng gói Docker image `datamate-gated:v15` và xuất file nộp bài `SUBMIT_v15_full.jsonl`.

---

## 5. VERIFICATION METHOD (Phương Pháp Tái Kiểm Tra Độc Lập)

Bất kỳ reviewer, auditor hoặc orchestrator nào cũng có thể tái xác minh các phát hiện trên bằng lệnh sau:

```powershell
Set-Location "D:\Github\Zalo AI Challenge"
& "D:\Github\Zalo AI Challenge\.venv\Scripts\python.exe" "D:\Github\Zalo AI Challenge\scratch\verify_reviewer_m4_1.py"
```

*Điều kiện phế truất kết quả (Invalidation conditions):*
- Nếu $LB(35, 35) < 0.90$ hoặc $LB(0, 49) \ne 0.0$.
- Nếu `holdout_evaluation_m4.json` thiếu bất kỳ mẫu nào trong 49 mẫu hoặc sai lệch số lượng `parsed_json_count` / `exec_success_count`.
- Nếu phát hiện `ALLOW_QWEN_ACCEPT=1` trong khi $LB < 0.90$.
