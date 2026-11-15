# BÁO CÁO ĐỐI KHÁNG THỰC NGHIỆM MILESTONE 4 (CHALLENGER 1)
## KIỂM TRA ĐỐI KHÁNG CÔNG THỨC WILSON SCORE & CƠ CHẾ CHỐT AN TOÀN FALLBACK

- **Đơn vị thực hiện:** Challenger 1 Milestone 4 (`challenger_m4_1`)
- **Vai trò:** Empirical Challenger (Critic & Specialist)
- **Người nhận báo cáo:** Sub-Orchestrator Milestone 4 (`499625b8-4bd7-4612-8b82-1b7ec32259ed`)
- **Thời gian hoàn thành:** 2026-11-12T06:39:00Z
- **Thư mục làm việc:** `D:\Github\Zalo AI Challenge`
- **Thư mục state:** `D:\Github\Zalo AI Challenge\.agents\teamwork\challenger_m4_1`
- **Phán quyết chính thức:** 🟢 **APPROVE (CHẤP THUẬN KẾT QUẢ VÀ CƠ CHẾ CHỐT AN TOÀN WORKER M4)**

---

## 1. OBSERVATION (Quan Sát Thực Nghiệm Trực Tiếp & Dữ Liệu Kiểm Thử)

Tôi đã tự viết và thực thi độc lập bộ harness kiểm thử đối kháng `scratch/adversarial_test_m4_challenger1.py` bằng Python virtualenv của dự án (`D:\Github\Zalo AI Challenge\.venv\Scripts\python.exe`) và tái kiểm định thực nghiệm Gate 4 (`scratch/eval_zero_regression_m4.py`). Dưới đây là các quan sát thực nghiệm đo lường trực tiếp:

### 1.1. Kiểm Tra Biên Toán Học Công Thức Wilson Score Lower Bound (LB)
Công thức cài đặt tại `scratch/eval_holdout_m4.py` (dòng 28–41):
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
Kết quả kiểm thử đối kháng trên các trường hợp biên:
1. **$n = 0$ và $n < 0$:**
   - $n = 0, k = 0 \longrightarrow LB = 0.0000$ (không sinh lỗi ZeroDivisionError hay NaN).
   - $n = -10, k = 5 \longrightarrow LB = 0.0000$ (xử lý biên an toàn).
2. **$k = 0$ ($p = 0.0$):**
   - Với mọi $n \in [1, 1000]$, $center = spread = \frac{z^2}{2n}$, do đó $center - spread = 0 \longrightarrow LB = 0.0000$.
   - Tại mẫu holdout thực nghiệm của Worker ($n = 49, k = 0$): $LB = \mathbf{0.0000}$.
3. **$k = n$ ($p = 1.0$) - Độ chính xác tuyệt đối 100%:**
   - Dạng giải tích rút gọn: $LB(n, n) = \frac{n}{n + z^2} = \frac{n}{n + 3.8416}$.
   - Đo lường tại $n = 30, k = 30$:
     $$LB = \frac{30}{30 + 3.8416} = \frac{30}{33.8416} = \mathbf{0.886483} \approx 0.8865 < 0.9000$$
     *(Xác nhận: Dù mô hình đạt 100% chính xác trên 30 câu, Wilson LB vẫn KHÔNG THỂ đạt 0.90 do kích thước mẫu chưa đủ để thu hẹp khoảng tin cậy 95%).*
   - Đo lường tại $n = 34, k = 34$:
     $$LB = \frac{34}{34 + 3.8416} = \mathbf{0.898482} < 0.9000$$
   - Đo lường tại $n = 35, k = 35$:
     $$LB = \frac{35}{35 + 3.8416} = \frac{35}{38.8416} = \mathbf{0.901096} \approx 0.9011 \ge 0.9000$$
     *(Xác nhận: $n = 35$ là kích thước mẫu tối thiểu về mặt toán học để Wilson LB đạt $\ge 0.90$ khi tỷ lệ đúng là 100%).*
4. **Tính đơn điệu nghiêm ngặt (Strict Monotonicity):**
   - Với $n \in \{10, 30, 49, 100\}$ cố định: $\forall k \in [0, n-1], LB(k, n) < LB(k+1, n)$ (đơn điệu tăng nghiêm ngặt theo $k$).
   - Với $k = n$: $\forall n \in [1, 200], LB(n, n) < LB(n+1, n+1)$ (đơn điệu tăng nghiêm ngặt theo $n$).
5. **Hành vi tiệm cận và tính ổn định số học khi $n$ lớn:**
   - Kiểm tra tại $n = 10^4, 10^5, 10^6, 10^7$: Không tràn số (no overflow), không sinh NaN, thời gian thực thi $< 0.001$s.
   - Khi $k/n = 0.90$, với $n = 10^7 \longrightarrow LB = 0.899814 \approx 0.9000$ (khoảng tin cậy thu hẹp hội tụ về $p$).

### 1.2. Kiểm Tra Đối Kháng Cơ Chế Kích Hoạt Fallback & Biến Môi Trường `ALLOW_QWEN_ACCEPT`
1. **Kiểm tra mã nguồn `qwen_pipeline/predict_hybrid.py` (dòng 365, 423–433):**
   - Dòng 365: `qwen_questions = [q for q in qs if q["id"] not in answers and q["business_id"] in cards]`
     -> Xác nhận: Qwen chỉ nhận các câu hỏi mà Engine đã abstain (`q["id"] not in answers`). Qwen không bao giờ được gọi cho câu hỏi Engine đã trả lời.
   - Dòng 427: `if os.environ.get("ALLOW_QWEN_ACCEPT", "0") == "1":`
     -> Xác nhận: Mặc định nếu biến không tồn tại hoặc bằng `"0"`, nhánh gán `rec = {"id": q["id"], "type": t1, "answer": v1}` KHÔNG ĐƯỢC CHẠY. Biến `rec` giữ nguyên trạng thái `{"id": q["id"], "type": "abstain"}`.
2. **Kịch bản tấn công đối kháng 1 (Accidental Override: `ALLOW_QWEN_ACCEPT=1` khi $LB < 0.90$):**
   - Do mô hình LoRA 3B gặp hiện tượng mode collapse lặp lại mệnh đề WHERE, cả 2 lần sinh greedy/sampling đều sinh ra cùng một câu SQL rút gọn trả về `37210`.
   - Nếu vô tình bật `ALLOW_QWEN_ACCEPT=1`, bước kiểm tra tự đồng thuận (`v1 == v2`) sẽ bị đánh lừa (vì cả hai cùng trả về 37210), khiến hệ thống chấp nhận câu trả lời sai `37210` cho các câu hỏi abstain.
   - Khi chạy script mô phỏng đối kháng trong harness:
     ```
     [CRITICAL OBSERVATION] If ALLOW_QWEN_ACCEPT=1 were enabled, collapsed Qwen would output 37210 for abstained questions!
     This confirms worker_m4_1's enforcement of ALLOW_QWEN_ACCEPT=0 is 100% NECESSARY and SAFE.
     ```
3. **Kịch bản kiểm tra an toàn 2 (Chốt an toàn Worker: `ALLOW_QWEN_ACCEPT=0`):**
   - Khi `ALLOW_QWEN_ACCEPT=0`, pipeline hoàn toàn bỏ qua đầu ra của Qwen đối với mọi câu hỏi abstain và trả về `abstain`.
   - Kết quả: `qwen_used = 0`, không có bất kỳ câu hỏi nào bị đầu ra rác của Qwen làm sai lệch.
4. **Kiểm tra tính bất biến Engine-First (Engine Answers Immutability):**
   - Ngay cả khi kẻ tấn công ép buộc `ALLOW_QWEN_ACCEPT=1`, các câu trả lời do Engine tạo ra vẫn không bao giờ bị ghi đè (`overwrites == 0`) vì cấu trúc `answers` được chốt chặn trước khi chuyển tiếp sang Qwen.

### 1.3. Tái Kiểm Định Độc Lập Cổng Kiểm Tra 4 (Zero-Regression Forensic Gate)
Thực thi lệnh độc lập:
```powershell
Set-Location "D:\Github\Zalo AI Challenge"
& "D:\Github\Zalo AI Challenge\.venv\Scripts\python.exe" "scratch/eval_zero_regression_m4.py"
```
Kết quả verbatim từ output thực nghiệm:
```
Total Verified Questions Evaluated : 93
Baseline Correct Questions         : 88
Hybrid Correct Questions           : 88
Engine-Answer Overwrites by Qwen   : 0 (Required: 0)
Engine-Answer Vetoes by Qwen       : 0 (Required: 0)
Total Regressions Detected         : 0 (Required: 0)
Gate 4 Verdict                     : 🟢 PASS (ZERO REGRESSION)
✅ ZERO REGRESSION CONFIRMED: 100% of baseline-correct engine answers are perfectly preserved.
```

---

## 2. LOGIC CHAIN (Chuỗi Lập Luận Kỹ Thuật Đối Kháng)

1. **Từ các kiểm tra biên toán học (Mục 1.1):**
   - Công thức tính Wilson Lower Bound trong `scratch/eval_holdout_m4.py` là hoàn toàn chính xác theo định nghĩa thống kê (Wilson, 1927) với $z=1.96$ tương ứng khoảng tin cậy hai phía 95%.
   - Công thức đã xử lý an toàn mẫu số và căn bậc hai, bảo đảm tính đơn điệu ngặt, không phân kỳ, và xử lý chính xác biên $n=0, k=0, k=n$.
   - Phân tích ngưỡng khẳng định rằng tại $n=49, k=0$, giá trị $LB = 0.0000$ là kết quả tất yếu.
2. **Từ kịch bản đối kháng biến môi trường (Mục 1.2):**
   - Thử nghiệm đối kháng đã chứng minh một rủi ro thực tế: nếu không có chốt khóa `ALLOW_QWEN_ACCEPT=0`, hiện tượng mode collapse của Qwen sẽ vượt qua vòng kiểm tra self-consistency ($v1 == v2 == 37210$) và làm sai lệch dữ liệu submission của đội thi.
   - Do đó, quyết định của Worker M4 kích hoạt chốt khóa cứng **`ALLOW_QWEN_ACCEPT=0`** không chỉ là tuân thủ quy tắc cổng kiểm tra mà là **biện pháp bảo vệ phòng thủ thiết yếu (essential defense mechanism)**.
3. **Từ tính bất biến Engine-First và Zero-Regression (Mục 1.3):**
   - Cơ chế tách biệt luồng xử lý (`answers` cho Engine, chỉ gọi Qwen khi `q["id"] not in answers`) bảo đảm tính bất biến toán học của các câu trả lời đúng từ Engine.
   - Thực nghiệm xác nhận 88/88 câu đúng ở baseline được giữ nguyên vẹn 100%, 0 overwrites, 0 vetoes, và 0 regressions.
4. **Kết luận logic:**
   - Cổng 3 (Holdout Eval) FAIL là một phán quyết trung thực về mặt khoa học dữ liệu, và phản ứng kích hoạt Fallback `ALLOW_QWEN_ACCEPT=0` là hoàn hảo.
   - Cổng 4 (Zero-Regression) PASS đạt chuẩn tuyệt đối, bảo đảm an toàn cho các câu trả lời cốt lõi của hệ thống.

---

## 3. CAVEATS (Các Giới Hạn & Phạm Vi)

1. **Khả năng giải mã của mô hình nhỏ (3B NF4):** Hiện tượng mode collapse dưới greedy decoding phản ánh hạn chế về dung lượng của mô hình 3B 4-bit đối với các câu truy vấn phức tạp của tập holdout không có trong tập train. Các phương pháp sampling có thể tạo tính đa dạng nhưng không thích hợp cho môi trường thi đấu đòi hỏi tính xác định (determinism).
2. **Kỷ luật cấu hình Docker Milestone 5:** Milestone 5 khi viết `predict.sh` cho container nộp bài bắt buộc phải giữ nguyên `ALLOW_QWEN_ACCEPT=0` (hoặc để mặc định 0). Tuyệt đối không được gán `ALLOW_QWEN_ACCEPT=1` trong Dockerfile hay script khởi chạy.

---

## 4. CONCLUSION (Kết Luận & Phán Quyết)

- **Phán quyết của Challenger 1:** 🟢 **APPROVE (CHẤP THUẬN TOÀN BỘ)**
  - Công thức Wilson Score Lower Bound đạt chuẩn toán học, bảo đảm tính ổn định, đơn điệu và chính xác tại mọi trường hợp biên.
  - Cơ chế chốt an toàn fallback `ALLOW_QWEN_ACCEPT=0` đã được thử nghiệm đối kháng và chứng minh là lớp giáp bảo vệ bắt buộc, ngăn chặn triệt để rủi ro mô hình sinh ảo làm ô nhiễm kết quả nộp bài.
  - Cổng an toàn Zero-Regression đạt chuẩn tuyệt đối: 0 thoái lui trên toàn bộ 93 câu forensic.
- **Hành động tiếp theo cho Milestone 5:** Cho phép Sub-Orchestrator M4 đóng Milestone 4 và kích hoạt Milestone 5 để đóng gói Docker image (`datamate-gated:v15`) và xuất tệp nộp bài chính thức.

---

## 5. VERIFICATION METHOD (Phương Pháp Tái Kiểm Tra Độc Lập)

Bất kỳ reviewer hoặc auditor nào cũng có thể kiểm chứng lại toàn bộ kết luận trên thông qua 2 lệnh PowerShell độc lập:

1. **Chạy Harness Kiểm Thử Đối Kháng của Challenger 1:**
   ```powershell
   Set-Location "D:\Github\Zalo AI Challenge"
   & "D:\Github\Zalo AI Challenge\.venv\Scripts\python.exe" "scratch/adversarial_test_m4_challenger1.py"
   ```
   *Kết quả mong đợi:* Exit code 0, in ra `ALL ADVERSARIAL STRESS TESTS COMPLETED WITH 0 ERRORS. VERDICT: APPROVE WORKER M4 FINDINGS AND SAFE INTERLOCK ENFORCEMENT.`

2. **Chạy Kiểm Tra Cổng An Toàn Zero-Regression (Gate 4):**
   ```powershell
   Set-Location "D:\Github\Zalo AI Challenge"
   & "D:\Github\Zalo AI Challenge\.venv\Scripts\python.exe" "scratch/eval_zero_regression_m4.py"
   ```
   *Kết quả mong đợi:* Exit code 0, in ra `Total Regressions Detected: 0 (Required: 0)`, `Gate 4 Verdict: 🟢 PASS (ZERO REGRESSION)`.
