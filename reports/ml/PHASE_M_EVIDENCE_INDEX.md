# MỤC LỤC BẰNG CHỨNG KIỂM TOÁN VÀ ĐÁNH GIÁ PHƯƠNG ÁN KHẮC PHỤC — PHASE M
## (DATAMATE PHASE M EVIDENCE INDEX & AUDIT TRAIL)

**Tổ chức kiểm toán:** Ban Đảm bảo Kỹ thuật Độc lập & Kiểm toán Khắc phục Dữ liệu DataMate  
**Vai trò:** Principal ML Engineer & Independent Dataset Remediation Auditor  
**Repository:** `D:\Github\Zalo AI Challenge`  
**Ngày thực hiện:** 02/11/2026  

---

## 1. DANH MỤC CÁC TỆP TIN KIỂM ĐỊNH VẬT LÝ

| STT | Đường dẫn Tệp tin | Kích thước (bytes) | Mã băm SHA-256 | Vai trò & Thẩm quyền Dữ liệu |
|:---:|:---|:---:|:---:|:---|
| 1 | `data/ml/golden_dataset_approved.jsonl` | 536,483 | `2b06137a4d36530765c0666254e2f5be95622472007531ecb3723bf17e05edd3` | Tập dữ liệu Golden 516 mẫu gốc đang được thẩm định. |
| 2 | `reports/ml/PHASE_L_LABEL_INTEGRITY_AUDIT.md` | 15,478 | `3e37c1b6d1eb2ed1ce20fc575e5ad243fd8da686d82787bc1bbf11388cdb4914` | Báo cáo kiểm toán tính toàn vẹn nhãn Phase L. |
| 3 | `reports/ml/PHASE_L_SAMPLE_AUDIT.csv` | 81,093 | `ce9b752b8850dc192b2d909955095163590f9a33bbcccb36a5453be7ab127da5` | Bảng kết quả audit 516 mẫu của Phase L. |
| 4 | `reports/ml/PHASE_L_LABEL_PROVENANCE.json` | 3,592 | `adfba68137b4d23279c7fe769d8122a7d115bd05ed1fb204be8c32455f4ca5e5` | Hồ sơ nguồn gốc nhãn và phân loại lỗi Phase L. |
| 5 | `docs/ml/structured_query_plan_v1.schema.json` | 10,755 | `3d34943bdecc5c8ece3d6769b2903fa19893066e7ee8731c39e4129dffad50bf` | Chuẩn hợp đồng JSON Schema Draft 2020-12 (20 filter fields). |
| 6 | `docs/ml/structured_query_plan_v1.md` | 16,846 | `b34ec064d1c5e313cfe0c8df6a8ef158b88f58760ea662ecfb291f93db128386` | Tài liệu đặc tả StructuredQueryPlan v1.0. |
| 7 | `train/train/questions.jsonl` | 504,081 | `b258ebd978a6d51b3b0b431b26926f958e56522beeb7da2984fea8333e21cec1` | 3,000 câu hỏi huấn luyện tiếng Việt thô từ BTC. |
| 8 | `train/train/answers.jsonl` | 244,269 | `0b5fe9d13edf5fae306bda9cafaf699c06b639846c8e1d9e41c39a86d1160b3d` | 3,000 đáp án chuẩn tương ứng từ BTC. |
| 9 | `data/public_test/rulebook.md` | 23,816 | `141bcaec852c002c9dfdfa45ffc4dca166e4a2e5d76d494fe9b70868aeb1d7b3` | Quy chuẩn Nghiệp vụ Chính thức Duy nhất (MD5: `0A9E8FEB177A8DF5011C2C6902ADAFE2`). |
| 10 | `src/dataset/golden_pipeline.py` | 25,772 | `f3128b056157e3f4ae09aaae17ebbbd778d91b4ce63b9fec5a932b1309f4eb80` | Mã nguồn sinh nhãn heuristic ban đầu. |
| 11 | `src/validator/tier1_schema.py` | 1,835 | `7a17df1534063f6ebec1368fc97fe91c06201e74f331cf31ff6f05b10fb18a90` | Module kiểm tra cú pháp JSON Schema Draft 2020-12. |
| 12 | `src/validator/tier2_context.py` | 8,564 | `3ec0dfc82fae50669ea235bfd37e2898a9fae9a8f4c478a87b8098c199589d9e` | Module kiểm tra ngữ cảnh kinh doanh, mã cửa hàng, thời gian. |

---

## 2. BẰNG CHỨNG ĐỐI SOÁT VÀ NGUỒN GỐC KẾT LUẬN

### 2.1. Bằng chứng Xác minh 67 Mẫu Defective (M1 & M2)
- **Tệp bằng chứng:** [`reports/ml/PHASE_M_REMEDIATION_REGISTER.csv`](file:///D:/Github/Zalo%20AI%20Challenge/reports/ml/PHASE_M_REMEDIATION_REGISTER.csv).
- **Hòa giải số liệu 66 vs 67:**
  - Báo cáo văn bản Phase L ghi nhận 67 mẫu lỗi và 449 mẫu đúng.
  - Tệp `PHASE_L_SAMPLE_AUDIT.csv` ban đầu gắn nhãn 66 mẫu `INCORRECT` và 450 mẫu `CORRECT`.
  - Mẫu số 67 bị phân loại nhầm trong CSV Phase L là `s_q_e2a430b1feec` (`"top 3 khach hang mua nhiu tien nhat thang 1/2026 la ai"`). Do câu hỏi viết tiếng Việt không dấu (`khach hang`), từ khóa regex có dấu (`khách`) không khớp nên bị gán nhầm là `CORRECT`.
  - Khi phân tích ngữ nghĩa, `s_q_e2a430b1feec` yêu cầu xếp hạng **Khách hàng** theo chi tiêu, nhưng plan lại gán `dimension: "product"` và `metric: "quantity_sold"`. Đây là lỗi bản chất 100%.
  - Phase M đã chính thức đưa `s_q_e2a430b1feec` vào danh mục lỗi, nâng tổng số mẫu trong Register lên **đúng 67 mẫu**.

### 2.2. Bằng chứng Phân loại 4 Nhóm Khả thi Khắc phục (M4)

1. **Nhóm `REPAIRABLE_FROM_EXISTING_EVIDENCE` (8 mẫu):**
   - **4 mẫu Xếp hạng Khách hàng:** `s_q_151d139d77ca`, `s_q_2e8a1220169c`, `s_q_d55269aa2f36`, `s_q_e2a430b1feec`.
     - *Căn cứ Rulebook:* Mục xếp hạng chi tiêu khách hàng.
     - *Căn cứ Schema:* `dimension: "customer"` và `metric: "gross_revenue"` đã có sẵn trong enum của `structured_query_plan_v1.schema.json`.
     - *Phương án sửa:* Đổi `dimension: "product"` $\rightarrow$ `"customer"`, đổi `metric: "quantity_sold"` $\rightarrow$ `"gross_revenue"`.
   - **4 mẫu Thuốc Kê đơn / Không kê đơn:** `s_q_076dfb541ac4`, `s_q_29503ba420d0`, `s_q_b9b3bd170cef`, `s_q_750852ede10a`.
     - *Căn cứ Schema:* Trường `prescription_required` (kiểu boolean) là 1 trong 20 controlled fields chính thức.
     - *Phương án sửa:* Thêm bộ lọc `field: "prescription_required"`, `operator: "EQUALS"`, `value: true/false`.

2. **Nhóm `NEEDS_BUSINESS_RULE_CLARIFICATION` (23 mẫu):**
   - **13 mẫu Nhóm Khách hàng (`sỉ`, `thân thiết`):** `s_q_0beba71e5fd7`, `s_q_116e55aef197`, `s_q_348e083e71aa`, `s_q_3a42c85e7dac`, `s_q_406dd570776d`, `s_q_70212b454018`, `s_q_8af586388813`, `s_q_9c0bf93dab16`, `s_q_d361c00c6829`, `s_q_da99d9648ae3`, `s_q_e2a62a50df81`, `s_q_e93f1acf5f58`, `s_q_f415de68f9a3`.
     - *Nguyên nhân:* Trường `customer_group` có trong schema, nhưng chuỗi giá trị thực tế trong cơ sở dữ liệu (`"sỉ"`, `"Bán sỉ"`, `"VIP"`, `"Thân thiết"`) chưa được chuẩn hóa bằng văn bản.
   - **10 mẫu Đếm số khách nợ (`customer count`):** `s_q_0194d8d10f17`, `s_q_08c12a0fd506`, `s_q_14693fd38657`, `s_q_3b5c9002b013`, `s_q_56724d89c623`, `s_q_7c22e1b7a383`, `s_q_831658029945`, `s_q_b36894458481`, `s_q_cc43ea1f6dcc`, `s_q_f6451c2549ca`.
     - *Nguyên nhân:* Schema không có metric riêng cho `customer_count`. Cần quyết định dùng `aggregation: "COUNT"` trên `receivables_balance` hay bổ sung metric.

3. **Nhóm `NEEDS_SCHEMA_MAPPING` (29 mẫu):**
   - 7 mẫu Đơn hàng với ngưỡng doanh thu (`s_q_1360a4b30c2c`, v.v.).
   - 8 mẫu Đơn hàng có ngưỡng tiền hàng (`s_q_250cc0cd8ae0`, v.v.).
   - 6 mẫu Hoạt chất thuốc (`s_q_29237cfd9d01`, v.v.).
   - 4 mẫu Ca bán hàng sáng/chiều (`s_q_082e5f45ee37`, v.v.).
   - 4 mẫu Tuổi nợ đơn hàng quá 7/15 ngày (`s_q_18e8c7f00fce`, v.v.).
   - *Nguyên nhân cốt lõi:* Ràng buộc nghiêm ngặt của 20 Controlled Filter Fields (theo Open Decision `ISS-PH6-006`) không chứa các trường: `active_ingredient`, `shift`, `order_amount`, `aging_days`.

4. **Nhóm `QUARANTINE_CANDIDATE` (7 mẫu):**
   - Các mẫu hỏi số ngày đạt doanh thu (`s_q_052517924e03`, `s_q_179b70dee72f`, `s_q_39698eb3a76b`, `s_q_7ba70c40a68b`, `s_q_7c0a4b5f5196`, `s_q_bf2a0fe75b1e`, `s_q_da442271d416`).
   - *Nguyên nhân:* Schema StructuredQueryPlan v1.0 hoàn toàn không hỗ trợ metric đếm ngày (`day_count`) hoặc subquery group by ngày rồi filter ngưỡng. Bắt buộc quarantine.

### 2.3. Bằng chứng Phát hiện Rủi ro Tiềm ẩn trong Tập 449 Mẫu (M5)
Kiểm tra mở rộng chuyên sâu trên 449 mẫu "sạch" phát hiện **06 mẫu lỗi tiềm ẩn bổ sung**:
1. **05 mẫu Doanh thu theo Ca bán hàng bị rụng filter:**
   - `s_q_5258a06d7513`: *"ca sáng tháng 5/2025 doanh thu được bao nhiêu vậy?"* $\rightarrow$ gán `gross_revenue`, `filters: []`.
   - `s_q_7acbbee1cad3`: *"dthu ca sáng tháng 5/2026 là bao nhiêu?"* $\rightarrow$ gán `gross_revenue`, `filters: []`.
   - `s_q_c8a0338cf101`: *"ca sáng tháng 12/2025 doanh thu được bao nhiêu?"* $\rightarrow$ gán `gross_revenue`, `filters: []`.
   - `s_q_e6a9f4af23f7`: *"dthu ca sáng tháng 12/2025 là bao nhiêu?"* $\rightarrow$ gán `gross_revenue`, `filters: []`.
   - `s_q_fc39150ef084`: *"dthu ca chiều tháng 7/2026 là bao nhiêu?"* $\rightarrow$ gán `gross_revenue`, `filters: []`.
2. **01 mẫu Đếm số đơn với ngưỡng tiền hàng viết tắt:**
   - `s_q_e69a268b201f`: *"tháng 12/2025 có bao nhiu đơn có doanh thu từ 290.000 đồng trở lên hả"* $\rightarrow$ gán `metric: "gross_revenue"`, `filters: []`. Do viết chữ `"bao nhiu đơn"`, pattern Phase L đã bỏ sót.
- **Tác động:** Số mẫu thực sự sạch 100% trong Golden Dataset hiện tại là **`449 - 6 = 443 mẫu`**.

---

## 3. GIỚI HẠN CỦA CUỘC KIỂM TOÁN PHASE M

1. **Giới hạn Read-Only:** Cuộc kiểm toán chỉ đánh giá tính khả thi và lập phương án khắc phục, **tuyệt đối không chỉnh sửa dataset hay mã nguồn**.
2. **Giới hạn Engine Thực thi:** Do `src/engine/` chưa được triển khai mã nguồn, không thể chạy tính toán đối chiếu giá trị số học của đáp án BTC. Toàn bộ đánh giá ngữ nghĩa dựa trên phân tích suy luận logic giữa Câu hỏi $\leftrightarrow$ Query Plan $\leftrightarrow$ Rulebook.
3. **Giới hạn Thẩm quyền Schema:** Mọi đề xuất mở rộng schema hoặc chuẩn hóa giá trị chuỗi lọc bắt buộc phải chờ phê duyệt chính thức từ Project Owner.
