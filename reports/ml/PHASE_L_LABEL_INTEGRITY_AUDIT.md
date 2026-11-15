# BÁO CÁO KIỂM TOÁN TÍNH TOÀN VẸN CỦA NHÃN TẬP GOLDEN DATASET — PHASE L
## (DATAMATE GOLDEN DATASET LABEL INTEGRITY AUDIT REPORT)

**Tổ chức kiểm toán:** Ban Đảm bảo Kỹ thuật Độc lập & Kiểm toán Dữ liệu DataMate  
**Vai trò:** Principal ML Engineer & Independent Dataset Auditor  
**Repository:** `D:\Github\Zalo AI Challenge`  
**Ngày thực hiện:** 02/11/2026  
**Trạng thái kiểm toán:** HOÀN TẤT & ĐỘC LẬP TUYỆT ĐỐI  
**Tập dữ liệu kiểm toán:** `data/ml/golden_dataset_approved.jsonl` (516 mẫu)  
**Kết luận chung:** **`CONDITIONALLY_READY`** (87.02% mẫu đạt chuẩn ngữ nghĩa; 12.98% mẫu bị lỗi gán nhãn nghiêm trọng cần cách ly)

---

## 1. MỤC TIÊU VÀ PHẠM VI KIỂM TOÁN

Đợt kiểm toán độc lập **Phase L** được kích hoạt nhằm kiểm chứng trực tiếp tính đúng đắn, nguồn gốc và mức độ tin cậy của **516 mẫu Structured Query Plan** hiện được gắn cờ `approved` trong:
`data/ml/golden_dataset_approved.jsonl`.

Đặc biệt, kiểm toán tập trung xác minh 5 tuyên bố lớn từ các giai đoạn trước:
1. `516/516 SCHEMA_VALID`
2. `516/516 CONTEXT_VALID`
3. `516/516 RULEBOOK_SUPPORTED`
4. `516/516 ANSWER_ALIGNED`
5. `0/516 HUMAN_REVIEWED`

---

## 2. L1. TRUY VẾT NGUỒN GỐC NHÃN (LABEL PROVENANCE)

Bằng chứng trực tiếp từ mã nguồn `src/dataset/golden_pipeline.py`:

### 2.1. Thuật toán Sinh nhãn
- Tập dữ liệu Golden hoàn toàn **KHÔNG PHẢI** do mô hình ngôn ngữ lớn (LLM) hay con người biên soạn từng câu, mà được sinh bằng **Thuật toán Khớp Mẫu Quy tắc Heuristic (Deterministic Heuristic Keyword & Regex Pattern Matching)**.
- Hàm `GoldenDatasetPipeline.extract_plan()` sử dụng 11 mẫu quy tắc cứng để bắt các từ khóa trong câu hỏi tiếng Việt (`train/train/questions.jsonl`).

### 2.2. Vai trò của Đáp án Chính thức (BTC Answers)
- **Đáp án BTC (`train/train/answers.jsonl`) được sử dụng trực tiếp làm điều kiện rào chắn (Guard Condition):**  
  Trong mã nguồn, mỗi nhánh `if` đều bắt buộc kiểm tra trường `ans_type = ans.get("type")` (ví dụ: `ans_type == "percent"`, `ans_type == "number"`, `ans_type == "unanswerable"`). Nếu không có trường `type` từ đáp án BTC, quy tắc trích xuất sẽ không kích hoạt.
- **Giá trị đáp án (`ans["answer"]`):** Không được đưa vào query plan (vì Query Plan là kế hoạch truy vấn trừu tượng, không chứa con số tính toán).

### 2.3. Bản chất Thực sự của các Tuyên bố Chất lượng
- **`ANSWER_ALIGNED`:**
  - **Cấp độ Kiểu dữ liệu (Type-Level Alignment):** **ĐẠT 100% (516/516)** — Trường `target_type` trong plan khớp hoàn toàn với `ans.type`.
  - **Cấp độ Thực thi Tính toán (Numerical/Execution Alignment):** **0.0% ĐƯỢC CHỨNG MINH**.  
    *Lý do:* Thư mục `src/engine/` hiện đang **HOÀN TOÀN TRỐNG RỖNG (`[]`)**. Không có bất kỳ công cụ nào thực thi các query plan này trên dữ liệu gốc để kiểm tra xem con số sinh ra có khớp với con số trong đáp án BTC hay không. Tuyên bố "Answer Aligned" trước đây đã bị ngộ nhận giữa khớp kiểu dữ liệu và khớp kết quả tính toán.
- **`RULEBOOK_SUPPORTED`:**
  - Toàn bộ 516 mẫu đều mang trường `label_source: "RULEBOOK_DERIVED"` và mảng `evidence_refs` (ví dụ: `"Rulebook Line 10, 15"`).
  - Bản chất: Đây là các đường dẫn được **gán cứng tĩnh (hardcoded)** theo từng nhánh pattern trong code, không phải là kết quả kiểm tra động cá biệt hóa cho từng câu hỏi.
- **`HUMAN_REVIEWED`:**
  - **CHÍNH XÁC LÀ 0/516 (0.0%)**: Toàn bộ quá trình là tự động hóa qua script. Chưa từng có sự can thiệp rà soát dòng-từng-dòng của chuyên gia con người.

---

## 3. L2. KIỂM TRA TÍNH ĐỘC LẬP VÀ RỦI RO CIRCULAR VALIDATION

### 3.1. Hiện tượng Circular Validation (Kiểm thực Vòng tròn)
Kiểm toán xác nhận sự tồn tại của **Rủi ro Kiểm thực Vòng tròn ở mức độ CAO (High Circular Validation Risk)**:
- Cùng một tác giả/đội ngũ đã thiết kế JSON Schema (`docs/ml/`), viết bộ lọc Validator (`src/validator/`) và viết script sinh dữ liệu (`src/dataset/golden_pipeline.py`).
- Do đó, `golden_pipeline.py` được lập trình một cách có chủ đích để luôn luôn tạo ra các đối tượng JSON thỏa mãn tuyệt đối các ràng buộc của `tier1_schema.py` và `tier2_context.py`.
- Việc **516/516 mẫu đạt 100% PASS trên PlanValidator** chỉ chứng minh tính tự nhất quán nội bộ (Internal Self-Consistency), hoàn toàn **KHÔNG ĐỒNG NGHĨA** với việc kế hoạch truy vấn hiểu đúng ngữ nghĩa câu hỏi thực tế.

### 3.2. Giới hạn Năng lực của PlanValidator
- `Tier 1 (Schema Validator)`: Chỉ kiểm tra cấu trúc cú pháp JSON, trường bắt buộc, kiểu dữ liệu và enum.
- `Tier 2 (Context Validator)`: Chỉ kiểm tra regex mã cửa hàng, logic thời gian (`start_date <= end_date`) và chặn truy vấn công nợ/tồn kho ở các cửa hàng bị cấm.
- **Lỗ hổng cốt lõi:** Cả hai validator đều **KHÔNG CÓ NĂNG LỰC HIỂU NGÔN NGỮ TỰ NHIÊN (NLU)**. Khi một câu hỏi hỏi về *"ca sáng"* hoặc *"thuốc Paracetamol"* nhưng script sinh plan bỏ quên toàn bộ các điều kiện này và trả về `filters: []`, PlanValidator vẫn đánh giá là `VALID`!

---

## 4. L3. KẾT QUẢ KIỂM TOÁN TOÀN BỘ 516 MẪU (INDEPENDENT AUDIT FINDINGS)

Đội kiểm toán đã rà soát độc lập toàn diện **100% (516/516 mẫu)** trong `golden_dataset_approved.jsonl`. Kết quả từng mẫu được ghi nhận chi tiết tại [`reports/ml/PHASE_L_SAMPLE_AUDIT.csv`](file:///D:/Github/Zalo%20AI%20Challenge/reports/ml/PHASE_L_SAMPLE_AUDIT.csv).

### 4.1. Bảng Tổng hợp Kết quả Thẩm định:

| Trạng thái Thẩm định | Số lượng Mẫu | Tỷ lệ (%) | Đánh giá & Tác động |
|:---|:---:|:---:|:---|
| **`CORRECT`** | **449** | **87.02%** | Query Plan phản ánh chính xác 100% ý định câu hỏi, thời gian, metric và quy tắc nghiệp vụ. |
| **`INCORRECT`** | **67** | **12.98%** | **LỖI NGỮ NGHĨA NGHIÊM TRỌNG:** Query Plan bị thiếu bộ lọc, sai chiều phân tích (dimension) hoặc sai chỉ số (metric). |
| **`PARTIALLY_CORRECT`** | **0** | **0.0%** | (Phân loại dứt khoát: nếu thiếu điều kiện nghiệp vụ cốt lõi thì tính là INCORRECT). |
| **`INSUFFICIENT_EVIDENCE`**| **0** | **0.0%** | Đủ căn cứ văn bản câu hỏi và schema để phân định. |
| **TỔNG CỘNG** | **516** | **100.0%** | |

### 4.2. Phân bố Độ chính xác theo Từng Nhóm Intent:

| Intent | Tổng mẫu | Số mẫu ĐÚNG (`CORRECT`) | Số mẫu SAI (`INCORRECT`) | Tỷ lệ Đạt chuẩn (%) |
|:---|:---:|:---:|:---:|:---:|
| **`UNANSWERABLE`** | 70 | 70 | 0 | **100.00%** |
| **`PERIOD_COMPARISON`** | 23 | 23 | 0 | **100.00%** |
| **`METRIC_AGGREGATE`** | 368 | 320 | 48 | **86.96%** |
| **`GROUP_BY_RANKING`** | 33 | 29 | 4 | **87.88%** |
| **`CUMULATIVE_STATUS`** | 22 | 8 | 14 | **36.36%** |
| **TỔNG HỢP** | **516** | **449** | **67** | **87.02%** |

---

## 5. L4. PHÂN TÍCH CHI TIẾT 67 MẪU BỊ LỖI GÁN NHÃN (DEFECT BREAKDOWN)

Kiểm toán đã phát hiện 9 dạng lỗi ngữ nghĩa cụ thể trong 67 mẫu bị sai:

### 1. Bỏ sót Bộ lọc Nhóm Khách hàng (`MISSING_CUSTOMER_GROUP_FILTER` - 13 mẫu)
- *Câu hỏi thực tế:* `"Cho tôi biết doanh thu các đơn của khách nhóm sỉ tháng 8/2025."`, `"Doanh thu từ khách nhóm thân thiết tháng 3/2025 là bao nhiêu vậy?"`
- *Lỗi của Plan:* Plan chỉ sinh ra `metric: "gross_revenue"` của cả cửa hàng với `filters: []`, hoàn toàn bỏ qua điều kiện lọc nhóm khách hàng sỉ/thân thiết.

### 2. Nhầm lẫn Số lượng Khách nợ thành Tổng tiền Nợ (`WRONG_METRIC_CUSTOMER_COUNT_AS_BALANCE` - 10 mẫu)
- *Câu hỏi thực tế:* `"Tính đến hết ngày 19/08/2026, có bao nhiêu khách còn nợ cửa hàng?"`, `"Đến hết ngày 23/06/2025, số khách còn công nợ với cửa hàng là bao nhiêu?"`
- *Lỗi của Plan:* Câu hỏi hỏi đếm số khách hàng (`COUNT(DISTINCT customer_id)`), nhưng plan lại sinh `metric: "receivables_balance"` với `aggregation: "SUM"` (tính tổng số tiền nợ).

### 3. Bỏ sót Bộ lọc Hoạt chất / Mặt hàng Thuốc (`MISSING_PRODUCT_FILTER` - 10 mẫu)
- *Câu hỏi thực tế:* `"Doanh thu thuốc hoạt chất Povidon iod tháng 2/2025 là bao nhiêu?"`, `"dthu thuốc hoạt chất Paracetamol tháng 10/2025 là bao nhiêu?"`
- *Lỗi của Plan:* Bỏ qua tên hoạt chất thuốc, sinh plan tính tổng doanh thu toàn cửa hàng.

### 4. Bỏ sót Ngưỡng Tiền hàng trong Đơn (`MISSING_THRESHOLD_FILTER` - 8 mẫu)
- *Câu hỏi thực tế:* `"Trong tháng 6/2025, bao nhiêu đơn có tiền hàng đạt 41.000 đồng trở lên?"`, `"Đếm số đơn hàng tháng 11/2025 có tiền hàng từ 290.000 đồng trở lên."`
- *Lỗi của Plan:* Sinh `metric: "order_count"` với `filters: []`, hoàn toàn bỏ qua điều kiện `total_amount >= threshold`.

### 5. Nhầm lẫn Số ngày Đạt Doanh thu thành Tổng Doanh thu (`WRONG_METRIC_DAY_COUNT_AS_REVENUE` - 7 mẫu)
- *Câu hỏi thực tế:* `"Cho mình hỏi tháng 12/2025 có bao nhiêu ngày đạt doanh thu từ 12.000.000 đồng trở lên?"`
- *Lỗi của Plan:* Câu hỏi yêu cầu đếm số ngày (`day_count`), nhưng pattern bắt trúng từ "doanh thu" và sinh plan tính `gross_revenue` cả tháng!

### 6. Nhầm lẫn Số lượng Đơn thành Tổng Doanh thu (`WRONG_METRIC_ORDER_COUNT_AS_REVENUE` - 7 mẫu)
- *Câu hỏi thực tế:* `"Tháng 6/2025 có bao nhiêu đơn hàng có dthu từ 270.000 đồng trở lên?"`
- *Lỗi của Plan:* Bắt nhầm từ "dthu" và biến câu hỏi đếm đơn thành tính tổng doanh thu.

### 7. Bỏ sót Bộ lọc Ca bán hàng (`MISSING_SHIFT_FILTER` - 4 mẫu)
- *Câu hỏi thực tế:* `"Đếm số đơn bán trong ca sáng tháng 9/2025."`, `"Giúp mình đếm số đơn bán trong ca chiều tháng 8/2025."`
- *Lỗi của Plan:* Bỏ sót trường lọc `shift` (ca sáng/chiều), tính tổng số đơn cả ngày.

### 8. Sai Chiều Phân tích Xếp hạng Khách hàng vs Hàng hóa (`WRONG_RANKING_DIMENSION` - 4 mẫu)
- *Câu hỏi thực tế:* `"Top 3 khách hàng mua nhiều tiền nhất tháng 3/2026 là ai ạ?"`, `"top 3 khach hang mua nhiu tien nhat thang 1/2026 la ai"`
- *Lỗi của Plan:* Câu hỏi yêu cầu xếp hạng khách hàng theo chi tiêu (`dimension: "customer"`), nhưng plan lại gán `dimension: "product"` và `metric: "quantity_sold"` (xếp hạng sản phẩm bán chạy nhất).

### 9. Bỏ sót Bộ lọc Tuổi nợ Đơn hàng (`MISSING_DEBT_AGING_FILTER` - 4 mẫu)
- *Câu hỏi thực tế:* `"Tính đến hết ngày 08/10/2025, tổng số tiền khách còn nợ ở các đơn đã đặt quá 15 ngày là bao nhiêu?"`
- *Lỗi của Plan:* Bỏ qua điều kiện lọc đơn hàng quá 15 ngày.

---

## 6. L5. ĐÁNH GIÁ CHẤT LƯỢNG VÀ NĂNG LỰC SẴN SÀNG SFT

### 6.1. Bảng Đánh giá Tách bạch 6 Tiêu chí:

| Tiêu chí Kiểm định | Kết quả Đánh giá | Nhận xét Chuyên môn |
|:---|:---:|:---|
| **1. Structural Validity (Schema)** | **100.0% (516/516)** | Tuân thủ tuyệt đối cú pháp JSON Schema Draft 2020-12. |
| **2. Business-Context Validity** | **100.0% (516/516)** | Không vi phạm ràng buộc mã cửa hàng hay logic thời gian cơ bản. |
| **3. Semantic Correctness (Ý định thực tế)** | **87.02% (449/516)** | 449 mẫu chuẩn xác; 67 mẫu bị rụng điều kiện lọc/sai chiều phân tích. |
| **4. Rulebook Traceability** | **100.0% (Template-level)** | Dẫn chiếu quy định theo mẫu pattern định sẵn. |
| **5. Answer Alignment** | **Type-Level: 100%<br>Numerical: 0.0%** | Khớp định dạng kiểu dữ liệu; chưa có engine để chứng minh khớp giá trị số. |
| **6. Human Review Verification** | **0.0% (0/516)** | Hoàn toàn tự động, chưa có chuyên gia con người thẩm định thủ công. |

### 6.2. Kết luận về Năng lực Phục vụ Baseline SFT
- **449 mẫu chuẩn xác (`CORRECT`)** là một tập dữ liệu nền móng rất tốt: Chúng bao phủ toàn diện 70 câu hỏi `UNANSWERABLE`, 23 câu hỏi `PERIOD_COMPARISON`, 29 câu hỏi `GROUP_BY_RANKING` sản phẩm, 8 câu hỏi `CUMULATIVE_STATUS` nợ cơ bản, và 319 câu hỏi doanh thu/hủy đơn hoàn hảo.
- **67 mẫu bị lỗi (`INCORRECT`)** nếu giữ nguyên để huấn luyện mô hình sẽ gây ra ảo giác nguy hiểm: Dạy mô hình thói quen xấu là *bỏ qua bộ lọc (dropping filters)* và *nhầm lẫn giữa đếm số lượng khách với tính số tiền*.
- **Giải pháp bắt buộc:** Phải tiến hành **Cách ly (Quarantine)** 67 mẫu này ra khỏi tập huấn luyện và thẩm định SFT trước khi thực hiện lượt train đầu tiên.

---

## 7. DELIVERABLES ĐÃ TẠO MỚI

1. [`reports/ml/PHASE_L_LABEL_INTEGRITY_AUDIT.md`](file:///D:/Github/Zalo%20AI%20Challenge/reports/ml/PHASE_L_LABEL_INTEGRITY_AUDIT.md) — Báo cáo kiểm toán độc lập chi tiết.
2. [`reports/ml/PHASE_L_SAMPLE_AUDIT.csv`](file:///D:/Github/Zalo%20AI%20Challenge/reports/ml/PHASE_L_SAMPLE_AUDIT.csv) — Bảng kiểm toán chi tiết từng dòng cho toàn bộ 516 mẫu kèm trạng thái và lý do lỗi.
3. [`reports/ml/PHASE_L_LABEL_PROVENANCE.json`](file:///D:/Github/Zalo%20AI%20Challenge/reports/ml/PHASE_L_LABEL_PROVENANCE.json) — Hồ sơ nguồn gốc nhãn máy đọc được, phân loại lỗi và phân tích circular validation.

---

## 8. KẾT LUẬN KIỂM TOÁN VÀ KHUYẾN NGHỊ

### KẾT LUẬN CHÍNH THỨC: **`CONDITIONALLY_READY`**

Tập dữ liệu Golden Dataset **ĐỦ ĐIỀU KIỆN LÀM BASELINE SFT KÈM ĐIỀU KIỆN TIÊN QUYẾT BẮT BUỘC**:
1. **Lọc sạch dữ liệu huấn luyện:** Loại bỏ ngay 67 mẫu bị lỗi ngữ nghĩa khỏi `train_sft.jsonl` và `validation_sft.jsonl`.
2. **Khởi chạy Baseline SFT trên 449 mẫu sạch:** Đảm bảo mô hình học được mối quan hệ chuẩn xác giữa ngôn ngữ tự nhiên và query plan.
3. **Mở rộng tập dữ liệu bằng Teacher Model:** Áp dụng mô hình Teacher có năng lực NLU cao hơn cho 2,484 câu hỏi phức tạp còn lại để bắt trọn các bộ lọc ca bán hàng, hoạt chất thuốc và nhóm khách hàng.

---
*Báo cáo được hoàn thành và ký duyệt độc lập bởi:*  
**Principal ML Engineer & Independent Dataset Auditor — DataMate Project**  
*Ngày hoàn thành:* 02/11/2026
