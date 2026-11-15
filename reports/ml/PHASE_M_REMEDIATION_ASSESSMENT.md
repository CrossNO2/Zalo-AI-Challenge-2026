# BÁO CÁO ĐÁNH GIÁ VÀ LẬP PHƯƠNG ÁN KHẮC PHỤC NHÃN GOLDEN DATASET — PHASE M
## (DATAMATE GOLDEN DATASET REMEDIATION ASSESSMENT REPORT)

**Tổ chức thực hiện:** Ban Đảm bảo Kỹ thuật Độc lập & Đánh giá Khắc phục Dữ liệu DataMate  
**Vai trò:** Principal ML Engineer & Independent Dataset Remediation Auditor  
**Repository:** `D:\Github\Zalo AI Challenge`  
**Ngày thực hiện:** 02/11/2026  
**Trạng thái nhiệm vụ:** HOÀN TẤT ĐÁNH GIÁ (ASSESSMENT & PLANNING COMPLETE)  
**Phạm vi hành động:** ĐÁNH GIÁ & LẬP PHƯƠNG ÁN — TUYỆT ĐỐI KHÔNG CHỈNH SỬA DATASET GỐC  
**Kết luận chung:** **`READY_FOR_DATASET_REMEDIATION`** (Đủ điều kiện chuyển tiếp sang Phase N để làm sạch dữ liệu)

---

## 1. TỔNG QUAN VÀ NGUYÊN TẮC THẨM ĐỊNH

Giai đoạn **Phase M** tập trung toàn bộ vào việc kiểm tra, đối soát độc lập và lập phương án khắc phục chi tiết cho danh mục các nhãn bị lỗi ngữ nghĩa đã được phát hiện trong Phase L.

### Nguyên tắc Kiểm toán Bất biến:
1. **Không chỉnh sửa hoặc ghi đè dataset gốc:** Tệp `data/ml/golden_dataset_approved.jsonl` được bảo vệ nguyên trạng 100%.
2. **Không sửa mã nguồn, schema hay validator:** Không can thiệp vào các tệp hệ thống.
3. **Phân biệt minh bạch 4 trạng thái thông tin:**
   - `VERIFIED`: Đã kiểm chứng trực tiếp bằng mã băm và dữ liệu trên đĩa.
   - `REPORTED`: Thông tin được ghi lại từ báo cáo trước đó.
   - `INFERRED`: Suy luận logic có căn cứ nhưng chưa có engine chạy thử.
   - `UNKNOWN`: Chưa đủ bằng chứng.

---

## 2. M1. XÁC MINH HIỆN TRẠNG VẬT LÝ VÀ ĐỐI SOÁT TẬP DỮ LIỆU

### 2.1. Kiểm định Mã băm và Kích thước Artifact
- `data/ml/golden_dataset_approved.jsonl`: 536,483 bytes — SHA-256: `2b06137a4d36530765c0666254e2f5be95622472007531ecb3723bf17e05edd3` [`VERIFIED`]
- `reports/ml/PHASE_L_LABEL_INTEGRITY_AUDIT.md`: 15,478 bytes — SHA-256: `3e37c1b6d1eb2ed1ce20fc575e5ad243fd8da686d82787bc1bbf11388cdb4914` [`VERIFIED`]
- `reports/ml/PHASE_L_SAMPLE_AUDIT.csv`: 81,093 bytes — SHA-256: `ce9b752b8850dc192b2d909955095163590f9a33bbcccb36a5453be7ab127da5` [`VERIFIED`]
- `reports/ml/PHASE_L_LABEL_PROVENANCE.json`: 3,592 bytes — SHA-256: `adfba68137b4d23279c7fe769d8122a7d115bd05ed1fb204be8c32455f4ca5e5` [`VERIFIED`]

### 2.2. Hòa giải Sai lệch 66 vs 67 Mẫu Defective
- **Hiện tượng:** Văn bản báo cáo Phase L ghi nhận 67 mẫu INCORRECT và 449 mẫu CORRECT, nhưng tệp `PHASE_L_SAMPLE_AUDIT.csv` ban đầu lại đếm 66 INCORRECT và 450 CORRECT.
- **Nguyên nhân cốt lõi:** Mẫu `s_q_e2a430b1feec` mang câu hỏi tiếng Việt không dấu:
  `"top 3 khach hang mua nhiu tien nhat thang 1/2026 la ai"`
  Do thiếu dấu, từ khóa lọc có dấu (`"khách"`) trong script sinh CSV không khớp, khiến mẫu này bị gán nhầm trạng thái `CORRECT`.
- **Thẩm định ngữ nghĩa độc lập:** Câu hỏi yêu cầu xếp hạng **Khách hàng** theo chi tiêu, nhưng plan thực tế lại gán `dimension: "product"` và `metric: "quantity_sold"`. Đây là lỗi gán nhãn nghiêm trọng 100%.
- **Kết luận:** Tổng số mẫu bị lỗi chính xác là **67 mẫu**; 449 mẫu còn lại là tập mẫu sạch ban đầu. 100% 67 ID này đều tồn tại thực tế và duy nhất trong `golden_dataset_approved.jsonl`.

---

## 3. M2 & M3. CHẨN ĐOÁN NGỮ NGHĨA VÀ BẢN GHI KHẮC PHỤC 67 MẪU

Toàn bộ 67 mẫu lỗi đã được chẩn đoán sâu và đưa vào tệp đăng ký độc lập tại [`reports/ml/PHASE_M_REMEDIATION_REGISTER.csv`](file:///D:/Github/Zalo%20AI%20Challenge/reports/ml/PHASE_M_REMEDIATION_REGISTER.csv).

### 3.1. Phân loại Lỗi Đa chiều (Multi-label Defect Diagnosis)
Phân tích cho thấy nguyên nhân không đơn thuần là lỗi gõ máy, mà là sự xung đột giữa **Nhu cầu Ngữ nghĩa của Câu hỏi** và **Rào cản Cấu trúc Schema**:

| Nhóm Lỗi Cốt lõi | Số lượng | Bản chất Lỗi Kỹ thuật |
|:---|:---:|:---|
| `MISSING_CUSTOMER_GROUP_FILTER` | 13 | Bỏ qua điều kiện khách nhóm sỉ / nhóm thân thiết, biến thành tổng doanh thu toàn shop. |
| `WRONG_METRIC_CUSTOMER_COUNT_AS_BALANCE` | 10 | Câu hỏi hỏi đếm số lượng khách nợ (`COUNT DISTINCT`), plan gán tính tổng tiền nợ (`receivables_balance SUM`). |
| `MISSING_PRODUCT_FILTER` | 10 | Bỏ qua tên hoạt chất thuốc hoặc thuộc tính kê đơn/không kê đơn. |
| `MISSING_THRESHOLD_FILTER` | 8 | Bỏ qua ngưỡng tiền đơn hàng (ví dụ: đạt từ 41.000đ trở lên). |
| `WRONG_METRIC_DAY_COUNT_AS_REVENUE` | 7 | Câu hỏi đếm số ngày đạt mốc doanh thu, plan biến thành tính tổng doanh thu cả tháng. |
| `WRONG_METRIC_ORDER_COUNT_AS_REVENUE` | 7 | Câu hỏi đếm số lượng đơn hàng, plan bắt nhầm từ "dthu" và biến thành tính tổng doanh thu. |
| `MISSING_SHIFT_FILTER` | 4 | Bỏ qua điều kiện ca bán hàng (ca sáng / ca chiều). |
| `WRONG_RANKING_DIMENSION` | 4 | Xếp hạng chi tiêu khách hàng nhưng plan lại gán xếp hạng sản phẩm bán chạy nhất. |
| `MISSING_DEBT_AGING_FILTER` | 4 | Bỏ qua điều kiện đơn nợ quá 7 ngày hoặc 15 ngày. |

### 3.2. Cội nguồn Kiến trúc: Giới hạn của 20 Controlled Fields (`ISS-PH6-006`)
Kiểm toán phát hiện một phát hiện mang tính bản lề:
Trong `docs/ml/structured_query_plan_v1.schema.json`, trường `filters.field` bị giới hạn ngặt nghèo trong đúng **20 định danh chuẩn**:
`order_id`, `order_date`, `order_status`, `payment_method`, `note`, `product_id`, `product_name`, `category`, `unit`, `customer_id`, `customer_name`, `customer_group`, `customer_phone`, `staff_id`, `staff_name`, `supplier_name`, `expiry_date`, `prescription_required`, `delivery_date`, `channel`.

**Hậu quả:** Schema v1.0 hiện tại **hoàn toàn không có trường** cho:
- `shift` (Ca bán hàng — chỉ có trong enum dimension, không có trong filter fields).
- `order_amount` / `total_amount` (Ngưỡng tiền đơn hàng).
- `active_ingredient` (Hoạt chất thuốc).
- `aging_days` (Tuổi nợ quá X ngày).
- `day_count` (Metric đếm ngày).

Khi gặp các câu hỏi này, pipeline sinh nhãn heuristic cũ (`golden_pipeline.py`) đã tự ý **cắt bỏ toàn bộ các bộ lọc không được hỗ trợ** để ép đối tượng JSON vượt qua được `PlanValidator`.

---

## 4. M4. ĐÁNH GIÁ TÍNH KHẢ THI KHẮC PHỤC (REMEDIATION FEASIBILITY)

67 mẫu lỗi được phân định dứt khoát vào 4 trạng thái xử lý:

```text
┌─────────────────────────────────────────────────────────────┐
│                 67 INCORRECT SAMPLES IN AUDIT               │
└──────────────────────────────┬──────────────────────────────┘
                               │
         ┌─────────────────────┼─────────────────────┐
         ▼                     ▼                     ▼
┌──────────────────┐  ┌──────────────────┐  ┌──────────────────┐
│  REPAIRABLE FROM │  │  NEEDS BUSINESS  │  │   NEEDS SCHEMA   │
│EXISTING EVIDENCE │  │RULE CLARIFICATION│  │     MAPPING      │
│    (8 MẪU)       │  │    (23 MẪU)      │  │    (29 MẪU)      │
└──────────────────┘  └──────────────────┘  └──────────────────┘
                               │
                               ▼
                      ┌──────────────────┐
                      │    QUARANTINE    │
                      │    CANDIDATE     │
                      │     (7 MẪU)      │
                      └──────────────────┘
```

### 4.1. Nhóm 1: `REPAIRABLE_FROM_EXISTING_EVIDENCE` (08 Mẫu — Có thể sửa ngay)
Các mẫu này có đầy đủ căn cứ trong Rulebook và thuộc tính tương ứng đã có sẵn trong JSON Schema v1.0:

1. **04 mẫu Xếp hạng Khách hàng (`s_q_151d139d77ca`, `s_q_2e8a1220169c`, `s_q_d55269aa2f36`, `s_q_e2a430b1feec`):**
   - *Hiện tại:* `dimension: "product"`, `metric: "quantity_sold"`.
   - *Đề xuất sửa:* Đổi `dimension: "customer"`, đổi `metric: "gross_revenue"`. Giữ nguyên `ranking.limit` (3 hoặc 5) và tiêu chí sắp xếp.
   - *Căn cứ:* Schema v1.0 đã có sẵn enum `dimension: "customer"` và `metric: "gross_revenue"`.
2. **04 mẫu Thuốc kê đơn / không kê đơn (`s_q_076dfb541ac4`, `s_q_29503ba420d0`, `s_q_b9b3bd170cef`, `s_q_750852ede10a`):**
   - *Hiện tại:* `filters: []`.
   - *Đề xuất sửa:* Thêm bộ lọc `{"field": "prescription_required", "operator": "EQUALS", "value": true/false}`.
   - *Căn cứ:* Thuộc tính `prescription_required` (kiểu boolean) là 1 trong 20 controlled fields chính thức của Schema.

### 4.2. Nhóm 2: `NEEDS_BUSINESS_RULE_CLARIFICATION` (23 Mẫu — Cần chốt quy chuẩn)
- **13 mẫu Nhóm Khách hàng (`sỉ`, `thân thiết`):**
  - *Vấn đề:* Trường `customer_group` có trong schema, nhưng giá trị chuỗi lưu trong database (`"sỉ"`, `"Bán sỉ"`, `"VIP"`) chưa được ban hành danh mục chuẩn hóa.
- **10 mẫu Đếm số khách nợ (`customer count`):**
  - *Vấn đề:* Cần văn bản phê duyệt của Project Owner quy định cách biểu diễn: sử dụng `dimension: "customer"`, `aggregation: "COUNT"` trên `receivables_balance`, hay bổ sung metric `customer_count`.

### 4.3. Nhóm 3: `NEEDS_SCHEMA_MAPPING` (29 Mẫu — Cần mở rộng Schema)
- Bao gồm 7 mẫu đơn hàng theo doanh thu, 8 mẫu đơn hàng theo tiền hàng, 6 mẫu hoạt chất thuốc, 4 mẫu ca bán hàng, 4 mẫu tuổi nợ.
- *Hướng giải quyết:* Cần bổ sung các trường điều khiển vào Schema v1.1 hoặc cho phép ánh xạ sang các trường thay thế (như dùng `LIKE` trên `product_name` cho hoạt chất, hoặc ánh xạ `shift` sang khoảng giờ trong ngày).

### 4.4. Nhóm 4: `QUARANTINE_CANDIDATE` (07 Mẫu — Bắt buộc cách ly)
- 7 câu hỏi đếm số ngày đạt doanh thu (`s_q_052517924e03`, `s_q_179b70dee72f`, `s_q_39698eb3a76b`, `s_q_7ba70c40a68b`, `s_q_7c0a4b5f5196`, `s_q_bf2a0fe75b1e`, `s_q_da442271d416`).
- *Nguyên nhân:* Schema StructuredQueryPlan v1.0 hoàn toàn không hỗ trợ toán tử đếm ngày hoặc subquery theo ngày. Bắt buộc cách ly khỏi tập SFT.

---

## 5. M5. TÁI ĐÁNH GIÁ CHUYÊN SÂU TẬP 449 MẪU "SẠCH" (LATENT DEFECTS)

Thực hiện rà soát độc lập có đối chiếu trên 449 mẫu còn lại, kiểm toán phát hiện **06 mẫu lỗi tiềm ẩn mới** mà Phase L đã bỏ sót:

### Danh mục 6 Mẫu Lỗi Tiềm ẩn Phát hiện Mới:
1. `s_q_5258a06d7513`: *"ca sáng tháng 5/2025 doanh thu được bao nhiêu vậy?"* $\rightarrow$ gán `gross_revenue`, `filters: []`.
2. `s_q_7acbbee1cad3`: *"dthu ca sáng tháng 5/2026 là bao nhiêu?"* $\rightarrow$ gán `gross_revenue`, `filters: []`.
3. `s_q_c8a0338cf101`: *"ca sáng tháng 12/2025 doanh thu được bao nhiêu?"* $\rightarrow$ gán `gross_revenue`, `filters: []`.
4. `s_q_e6a9f4af23f7`: *"dthu ca sáng tháng 12/2025 là bao nhiêu?"* $\rightarrow$ gán `gross_revenue`, `filters: []`.
5. `s_q_fc39150ef084`: *"dthu ca chiều tháng 7/2026 là bao nhiêu?"* $\rightarrow$ gán `gross_revenue`, `filters: []`.
6. `s_q_e69a268b201f`: *"tháng 12/2025 có bao nhiu đơn có doanh thu từ 290.000 đồng trở lên hả"* $\rightarrow$ gán `gross_revenue`, `filters: []` (bỏ sót do viết chữ *"bao nhiu"*).

> **Đánh giá Trọng yếu:** Tập mẫu thực sự sạch 100% trong Golden Dataset hiện tại là **`449 - 6 = 443 mẫu`**.

---

## 6. M6. TÁC ĐỘNG ĐẾN TẬP DỮ LIỆU VÀ CÁC KỊCH BẢN KHẮC PHỤC

Chi tiết kịch bản và phân bố được lưu trữ tại [`reports/ml/PHASE_M_DATASET_IMPACT.json`](file:///D:/Github/Zalo AI Challenge/reports/ml/PHASE_M_DATASET_IMPACT.json).

### 6.1. Cảnh báo Mất cân bằng Nghiêm trọng đối với `CUMULATIVE_STATUS`
- Ban đầu tập Golden có 22 mẫu `CUMULATIVE_STATUS`.
- Đợt kiểm toán xác nhận **14/22 mẫu (63.64%) bị sai** (10 mẫu nhầm đếm khách nợ thành tiền nợ, 4 mẫu bỏ quên tuổi nợ).
- Nếu cách ly toàn bộ mẫu lỗi, tập dữ liệu chỉ còn lại **đúng 08 mẫu `CUMULATIVE_STATUS`** (chiếm vỏn vẹn **1.81%** tổng tập huấn luyện).
- **Rủi ro:** Mô hình sẽ bị bỏ đói dữ liệu (data starvation) và suy giảm nghiêm trọng khả năng trả lời các câu hỏi công nợ.

### 6.2. Ma trận So sánh 4 Kịch bản Tương lai:

| Kịch bản | Quy mô (Mẫu) | CUMULATIVE_STATUS | GROUP_BY_RANKING | METRIC_AGGREGATE | Đánh giá & Rủi ro |
|:---|:---:|:---:|:---:|:---:|:---|
| **Kịch bản 1 (Clean Phase L)** | 449 | 8 (1.78%) | 29 (6.46%) | 320 (71.27%) | Mất cân bằng công nợ nghiêm trọng; còn 6 mẫu lỗi tiềm ẩn. |
| **Kịch bản 1b (Strict Clean)** | **443** | **8 (1.81%)** | **29 (6.55%)** | **314 (70.88%)** | **100% SẠCH TUYỆT ĐỐI**, an toàn tuyệt đối cho Baseline SFT. |
| **Kịch bản 2 (Clean + Repaired)** | 451 | 8 (1.77%) | 33 (7.32%) | 318 (70.51%) | Khôi phục 100% năng lực cho `GROUP_BY_RANKING`. |
| **Kịch bản 3 (Full Remediation)** | 474 | 18 (3.80%) | 33 (6.96%) | 331 (69.83%) | Khôi phục công nợ lên 18 mẫu (cần phê duyệt quy tắc kinh doanh). |

---

## 7. M7. KHUYẾN NGHỊ VÀ LỘ TRÌNH THỰC THI (ACTIONABLE ROADMAP)

### 7.1. Trả lời các Câu hỏi Cốt lõi của Project Owner:
1. **Có thể dùng tập dữ liệu hiện tại làm High-Precision SFT Seed hay chưa?**  
   $\rightarrow$ **CÓ THỂ, NHƯNG CHỈ ĐƯỢC DÙNG 443 MẪU SẠCH (Kịch bản 1b)**. Tuyệt đối không nạp cả 516 mẫu vào quá trình train.
2. **Có cần Human Review trước khi chốt không?**  
   $\rightarrow$ **BẮT BUỘC ĐỐI VỚI 23 MẪU NHÓM 2**: Cần Project Owner xác nhận chuỗi giá trị khách nhóm sỉ/thân thiết và cách biểu diễn đếm khách nợ.
3. **Có cần bổ sung dữ liệu cho intent ít mẫu không?**  
   $\rightarrow$ **RẤT CẦN THIẾT**: Sau lượt Baseline SFT trên 443 mẫu, cần triển khai ngay Teacher Model Distillation trên 2,484 câu hỏi thô còn lại để tăng số lượng mẫu `CUMULATIVE_STATUS` từ 8 lên tối thiểu 50 mẫu.
4. **Có cần Semantic Engine trước khi bắt đầu SFT không?**  
   $\rightarrow$ **KHÔNG CẦN CHO HUẤN LUYỆN SFT NLU**: LLM chỉ học ánh xạ ngôn ngữ tự nhiên $\rightarrow$ StructuredQueryPlan. Nhưng **BẮT BUỘC PHẢI CÓ CHO ĐÁNH GIÁ END-TO-END**: Không thể đo lường độ chính xác bài thi nếu thiếu Semantic Engine.

---

## 8. DELIVERABLES ĐÃ TẠO MỚI TRONG PHASE M

1. [`reports/ml/PHASE_M_REMEDIATION_ASSESSMENT.md`](file:///D:/Github/Zalo%20AI%20Challenge/reports/ml/PHASE_M_REMEDIATION_ASSESSMENT.md) — Báo cáo tổng hợp đánh giá khắc phục (Tệp này).
2. [`reports/ml/PHASE_M_REMEDIATION_REGISTER.csv`](file:///D:/Github/Zalo%20AI%20Challenge/reports/ml/PHASE_M_REMEDIATION_REGISTER.csv) — Bảng đăng ký chi tiết toàn bộ 67 mẫu lỗi kèm chẩn đoán và khuyến nghị.
3. [`reports/ml/PHASE_M_DATASET_IMPACT.json`](file:///D:/Github/Zalo%20AI%20Challenge/reports/ml/PHASE_M_DATASET_IMPACT.json) — Thống kê phân phối, kịch bản dataset tương lai và phân tích rủi ro mất cân bằng.
4. [`reports/ml/PHASE_M_EVIDENCE_INDEX.md`](file:///D:/Github/Zalo%20AI%20Challenge/reports/ml/PHASE_M_EVIDENCE_INDEX.md) — Mục lục bằng chứng đối soát, mã băm SHA-256 và giới hạn kiểm toán.

---

### KẾT LUẬN CUỐI CÙNG

# **`READY_FOR_DATASET_REMEDIATION`**

*(Hệ thống đã hoàn tất đánh giá toàn diện, phân loại triệt để 67 mẫu lỗi, phát hiện thêm 6 mẫu tiềm ẩn, và thiết lập các kịch bản khắc phục rõ ràng. Đã sẵn sàng chuyển sang giai đoạn tạo các tệp dữ liệu sạch để phục vụ huấn luyện khi có quyết định từ Project Owner).*

---
**HARD STOP: Toàn bộ công việc của Phase M đã kết thúc. Hệ thống dừng thực thi ngay lập tức; không tự ý chỉnh sửa dataset, không tạo tệp SFT clean, không tải mô hình hay tiến hành huấn luyện.**
