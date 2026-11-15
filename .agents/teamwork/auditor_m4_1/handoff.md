# BÁO CÁO GIÁM ĐỊNH PHÁP Y LIÊM CHÍNH (FORENSIC INTEGRITY AUDIT REPORT) — MILESTONE 4

**Auditor:** Forensic Integrity Auditor (`auditor_m4_1`)  
**Target:** Milestone 4 Deliverables (Gate 3 Holdout Eval & Gate 4 Zero-Regression Audit)  
**Profile:** General Project (Development Mode per `ORIGINAL_REQUEST.md`)  
**Phán quyết chung:** 🟢 **CLEAN** (Không phát hiện bất kỳ vi phạm liêm chính nào)  
**Thời gian hoàn thành:** 2026-11-12T06:40:00Z  
**Thư mục làm việc:** `D:\Github\Zalo AI Challenge`  
**Thư mục state:** `D:\Github\Zalo AI Challenge\.agents\teamwork\auditor_m4_1`  

---

## 1. OBSERVATION (Quan Sát Thực Nghiệm & Dữ Liệu Bằng Chứng)

### 1.1. Quét Mã Nguồn & Phát Hiện Gian Lận (Hardcoding & Facade Scan)
- **Tệp kiểm tra 1:** `scratch/eval_holdout_m4.py` (418 dòng)
  - *Công thức Wilson score:* Hàm `compute_wilson_lb(k, n, z=1.96)` (dòng 28–40) cài đặt chuẩn xác công thức Wilson confidence interval:
    ```python
    denominator = 1.0 + (z * z) / n
    center = p + (z * z) / (2.0 * n)
    spread = z * math.sqrt((p * (1.0 - p)) / n + (z * z) / (4.0 * n * n))
    lb = (center - spread) / denominator
    ```
  - *Cơ chế suy luận thực:* Vòng lặp suy luận (dòng 234–330) thực hiện nạp mô hình Qwen 4-bit NF4 kết hợp adapter LoRA qua `PeftModel.from_pretrained()`, gọi `model.generate(do_sample=False, max_new_tokens=128)` thực tế trên GPU, trích xuất chuỗi JSON SQL và kết nối SQLite qua URI read-only `mode=ro` (dòng 102).
  - *Không hardcode kết quả:* Biến `correct_count` và `answered_count` được khởi tạo bằng 0 và tích lũy động (`if is_matched: correct_count += 1`, `if exec_ok: answered_count += 1`). Không phát hiện bất kỳ hằng số hardcode kết quả kiểm thử hay mock test nào.
- **Tệp kiểm tra 2:** `scratch/eval_zero_regression_m4.py` (295 dòng)
  - Cài đặt cơ chế kiểm định bất biến Engine-First: thực thi trực tiếp bộ máy xác định `engine_answer` và hợp đồng `is_clean_slot_contract` trên 93 câu hỏi kiểm định pháp y từ `engine_v5/reports/baseline/baseline_071_audit.csv`.
  - Không có nhánh giả lập hoặc mock metrics: `engine_results[qid]` được tính toán thực nghiệm trên 14 database SQLite chuẩn hóa.
- **Tệp báo cáo telemetry:**
  - `experiments/overnight_autonomous_qlora/reports/holdout_evaluation_m4.json` (57,369 bytes): chứa 49 mẫu đánh giá chi tiết với `raw_generation`, `parsed_sql`, `exec_result`, `gen_time_s` (trung bình 3.88s/mẫu), và `peak_vram_mb` = 4466.15 MB (4.361 GB).
  - `experiments/overnight_autonomous_qlora/reports/forensic_regression_m4.json` (30,078 bytes): chứa đầy đủ 93 bản ghi đối chiếu từng câu hỏi giữa `engine_pred`, `hybrid_pred`, `gold` và cờ `is_regression`.

### 1.2. Kiểm Tra Tính Toàn Vẹn Của Thư Mục Bảo Vệ (Protected Directories Immutability)
Quét toàn bộ cây thư mục bằng script pháp y kiểm tra mtime và mã hash:
- **`engine_v5/`:** Tổng cộng 153 tệp. Số tệp bị sửa đổi sau khi Milestone 4 bắt đầu (2026-11-12T05:40:00Z): **CHÍNH XÁC 0 TỆP (100% UNTOUCHED)**.
- **`train/`:** Tổng cộng 163 tệp. Số tệp bị sửa đổi sau khi Milestone 4 bắt đầu: **CHÍNH XÁC 0 TỆP (100% UNTOUCHED)**.
- **`experiments/overnight_autonomous_qlora/checkpoints/adapter_m3/`:**
  - `adapter_config.json`: 1,354 bytes | mtime: 2026-11-12T05:23:06Z | SHA256: `79646e1ba01cb167fd79001d459b0aad48ceb6cf33c2752b07356df0a815c82e`
  - `adapter_model.safetensors`: 21,647,512 bytes | mtime: 2026-11-12T05:23:06Z | SHA256: `ffb0d0e305def47d9d0b77eef4a2bd6c4e4b56c3712fd597970d4a8aa3b0a477`
  - `chat_template.jinja`: 7,909 bytes | mtime: 2026-11-12T05:23:06Z | SHA256: `a92e1dd97cb1cb175c9b70c0828e146bea4371c2643319b661b777e89811972e`
  - `README.md`: 5,260 bytes | mtime: 2026-11-12T05:23:06Z | SHA256: `67a1654a8c406eb5af4beb2a527a08e1f8c9a88d9f64a59633653acb6d821203`
  - `tokenizer.json`: 19,989,437 bytes | mtime: 2026-11-12T05:23:06Z | SHA256: `c0497c9f6b8ee8b2e0671d4b6adf81ae256605f5cba85da48585dadabc248711`
  - `tokenizer_config.json`: 1,514 bytes | mtime: 2026-11-12T05:23:06Z | SHA256: `e9311458738e049734c1e8bc848d7a979da6c4c4ae144dabf0eb5cdc3c65d07c`
  - *Đối chiếu:* Mã SHA256 của `adapter_model.safetensors` trùng khớp 100% với giá trị đã được phê duyệt và ghi nhận trong biên bản bàn giao của Milestone 3 (`auditor_m3_1`, `reviewer_m3_2`, `sub_orch_m3`, `worker_m3_1`). Trọng số adapter hoàn toàn nguyên vẹn, không bị sửa đổi hay thay thế.

### 1.3. Kiểm Tra Tính Nhất Quán Toán Học (Mathematical Consistency)
- **Công thức Wilson Score LB:**
  - Đối với mẫu $k = 0, n = 49, z = 1.96$:
    $$p = 0 / 49 = 0$$
    $$\text{center} = 0 + \frac{1.96^2}{2 \times 49} = \frac{3.8416}{98} = 0.039200$$
    $$\text{spread} = 1.96 \times \sqrt{0 + \frac{1.96^2}{4 \times 49^2}} = 1.96 \times \frac{1.96}{2 \times 49} = 0.039200$$
    $$\text{numerator} = \text{center} - \text{spread} = 0.039200 - 0.039200 = 0.000000$$
    $$LB = \frac{0}{1 + \frac{1.96^2}{49}} = \mathbf{0.000000}$$
  - Kết quả $LB = 0.0000$ ghi nhận trong `holdout_evaluation_m4.json` hoàn toàn chính xác tuyệt đối về mặt toán học.
- **Điểm Baseline 88/93 câu trên Public Test:**
  - Auditor thực thi độc lập `engine_v5/eval_forensic_public.py`:
    - `Total Verified Questions: 93`
    - `Matched Verified: 88 / 93 (94.62%)`
    - `Total Regressions: 5` (4 câu abstain do Unit Singularity Gate, 1 câu lệch nhãn `q_b6abccb6b3cb`).
  - Đối chiếu với kết quả của `scratch/eval_zero_regression_m4.py`:
    - `Baseline Correct Questions: 88`
    - `Hybrid Correct Questions: 88`
    - `Regressions: 0`
  - Số liệu 88/93 hoàn toàn khớp 100% giữa hai script độc lập.

### 1.4. Tái Hiện Thực Nghiệm Độc Lập (Empirical Reproduction)
- **Chạy độc lập `scratch/eval_zero_regression_m4.py`:**
  - Lệnh: `& "D:\Github\Zalo AI Challenge\.venv\Scripts\python.exe" "D:\Github\Zalo AI Challenge\scratch\eval_zero_regression_m4.py"`
  - Kết quả: Exit code 0, 0 thoái lui (`Total Regressions Detected: 0`), `Gate 4 Verdict: 🟢 PASS (ZERO REGRESSION)`.
- **Chạy thực tế sinh mẫu ngẫu nhiên từ mô hình Qwen + LoRA:**
  - Nạp mô hình base 4-bit và `adapter_m3` lên GPU RTX 3050.
  - Sinh 3 mẫu holdout đầu tiên dưới greedy decoding:
    - Cả 3 mẫu sinh ra chuỗi SQL lặp:
      `{"sql": "SELECT CAST(ROUND(SUM(COALESCE(qty_sold, qty_base))) AS INTEGER) AS v FROM lines WHERE date >= '2026-01-01' AND date <= '2025-07-01' AND date <= '2025-07-01' AND date <= '2025-07-01' AND date <= '2025-07-01' AND date <= '2025-07-01' AND date <= '2025-0`
    - Xác nhận hiện tượng mode collapse là kết quả sinh thật từ trọng số của mô hình base + LoRA, không phải dữ liệu giả lập hay gán cứng.
  - Trạng thái VRAM sau khi dọn dẹp: 0 MiB, hoàn toàn giải phóng bộ nhớ.

---

## 2. LOGIC CHAIN (Chuỗi Lập Luận Pháp Y Đến Phán Quyết)

1. **Về tính trung thực của báo cáo Gate 3:**
   - Worker báo cáo Gate 3 FAIL với $k=0/49, LB=0.0000$ và kích hoạt fallback `ALLOW_QWEN_ACCEPT=0`.
   - Nếu worker muốn gian lận, họ sẽ fake kết quả $LB \ge 0.90$ để "vượt qua" cổng Gate 3. Ngược lại, worker đã ghi nhận trung thực sự cố thoái hóa lặp chuỗi của mô hình LoRA và tuân thủ tuyệt đối quy trình an toàn của đề bài (R5).
   - Kiểm tra mã nguồn, chạy thử nghiệm mô hình thực tế, và đối chiếu log GPU chứng minh kết quả $k=0/49$ hoàn toàn là kết quả thực nghiệm khách quan.
2. **Về tính toàn vẹn của cơ chế Zero-Regression (Gate 4):**
   - Độc lập chạy lại bộ kiểm tra `eval_forensic_public.py` và `eval_zero_regression_m4.py` cho ra cùng một tập hợp: 88 câu đúng trên 93 câu verified.
   - Cơ chế Engine-First bảo đảm tính bất biến tuyệt đối của các câu trả lời do Deterministic Engine sinh ra. Khi `ALLOW_QWEN_ACCEPT=0`, không có bất kỳ câu hỏi nào bị can thiệp bởi model fallback, bảo đảm $regressions = 0$.
3. **Về tính nguyên vẹn của hạ tầng và tệp bảo vệ:**
   - Cả 153 tệp thuộc `engine_v5/` và 163 tệp thuộc `train/` không bị chạm tới.
   - Tệp trọng số LoRA `adapter_model.safetensors` có mã hash SHA256 trùng khớp 100% với biên bản nghiệm thu Milestone 3.
4. **Đối chiếu với 5 Mẫu Hình Bị Cấm (Prohibited Patterns):**
   - Hardcoded test results: KHÔNG CÓ (0 vi phạm).
   - Facade implementations: KHÔNG CÓ (0 vi phạm).
   - Fabricated verification outputs: KHÔNG CÓ (0 vi phạm).
   - Self-certifying tests: KHÔNG CÓ (0 vi phạm).
   - Execution delegation: KHÔNG CÓ (0 vi phạm).
5. **Tổng hợp:** Tất cả các kiểm tra pháp y đều đạt chuẩn (PASS). Phán quyết duy nhất hợp lệ là **CLEAN**.

---

## 3. CAVEATS (Các Điểm Lưu Ý & Giới Hạn)

1. **Khuyến nghị bắt buộc cho Milestone 5:** Do Gate 3 không đạt $LB \ge 0.90$, Sub-Orchestrator Milestone 5 khi đóng gói `predict.sh` và Dockerfile container bắt buộc phải cấu hình biến môi trường `ALLOW_QWEN_ACCEPT=0` (hoặc để mặc định 0). Điều này bảo đảm submission cuối cùng tận dụng 100% sức mạnh xác định của Deterministic Engine với 0 thoái lui.
2. **Phạm vi kiểm tra:** Quá trình pháp y chỉ đánh giá tính toàn vẹn của mã nguồn, dữ liệu thực nghiệm, tính nhất quán toán học và tính bất biến của các tệp trọng số/engine. Auditor không can thiệp sửa đổi bất kỳ tệp thực thi nào.

---

## 4. CONCLUSION (Kết Luận & Phán Quyết)

- **Phán quyết Pháp Y:** 🟢 **CLEAN**
- **Trạng thái tính toàn vẹn Milestone 4:** **HỢP LỆ VÀ MINH BẠCH 100%**
- **Xác nhận kết quả Gate 3:** FAIL hợp lệ ($k=0, n=49, LB=0.0000$). Chốt an toàn `ALLOW_QWEN_ACCEPT=0` được kích hoạt chuẩn xác.
- **Xác nhận kết quả Gate 4:** PASS hợp lệ ($regressions = 0$, $overwrites = 0$, $vetoes = 0$, 88/93 baseline correct).
- **Phê duyệt chuyển giao:** Toàn bộ bằng chứng thực nghiệm của Milestone 4 đủ điều kiện bàn giao cho Sub-Orchestrator Milestone 5 tiến hành đóng gói Docker image và xuất file submission nộp portal.

---

## 5. VERIFICATION METHOD (Phương Pháp Tự Kiểm Chứng Độc Lập)

Bất kỳ thành viên nào trong đội ngũ hoặc thanh tra viên có thể kiểm chứng lại toàn bộ kết luận trên thông qua các lệnh độc lập sau:

### Lệnh 1: Tái kiểm tra tính toàn vẹn và SHA256 của Adapter M3
```powershell
& "D:\Github\Zalo AI Challenge\.venv\Scripts\python.exe" -c "
import hashlib
p = 'D:/Github/Zalo AI Challenge/experiments/overnight_autonomous_qlora/checkpoints/adapter_m3/adapter_model.safetensors'
h = hashlib.sha256(open(p, 'rb').read()).hexdigest()
assert h == 'ffb0d0e305def47d9d0b77eef4a2bd6c4e4b56c3712fd597970d4a8aa3b0a477', 'Hash mismatch!'
print('Adapter SHA256 Verified:', h)
"
```

### Lệnh 2: Tái kiểm tra Cổng An Toàn Zero-Regression (Gate 4)
```powershell
& "D:\Github\Zalo AI Challenge\.venv\Scripts\python.exe" "D:\Github\Zalo AI Challenge\scratch\eval_zero_regression_m4.py"
```
*Kết quả mong đợi:* In ra `Total Regressions Detected: 0`, `Gate 4 Verdict: 🟢 PASS (ZERO REGRESSION)`, exit code 0.

### Lệnh 3: Tái kiểm tra tính toán Wilson Score Formula
```powershell
& "D:\Github\Zalo AI Challenge\.venv\Scripts\python.exe" -c "
import math
k, n, z = 0, 49, 1.96
p = k / n
center = p + (z * z) / (2.0 * n)
spread = z * math.sqrt((p * (1.0 - p)) / n + (z * z) / (4.0 * n * n))
lb = (center - spread) / (1.0 + (z * z) / n)
print(f'Wilson LB for k={k}, n={n}: {lb:.6f}')
assert lb == 0.0, 'Wilson LB must be 0.0!'
"
```
