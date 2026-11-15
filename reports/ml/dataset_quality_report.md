# BÁO CÁO CHẤT LƯỢNG TẬP DỮ LIỆU HUẤN LUYỆN VÀ PHÂN CHIA TRAIN/VAL
## (DATASET QUALITY & SPLIT AUDIT REPORT — PHASE F)

**Tên tập dữ liệu:** DataMate StructuredQueryPlan Golden Dataset v1.0  
**Ngày tạo:** 2026-11-02  
**Quy tắc phân chia:** Stratified split theo `intent` với tỉ lệ 80% Train / 20% Validation (Seed: `42`).  

---

## 1. Thống kê Số lượng và Phân chia

| Tập con | Số lượng Mẫu | Tỉ lệ (%) | Mã băm SHA-256 |
|:---|:---:|:---:|:---|
| **Tổng số mẫu Approved** | 516 | 100.0% | `2B06137A4D36530765C0666254E2F5BE95622472007531ECB3723BF17E05EDD3` |
| **Tập Huấn luyện (Train)** | 411 | 79.7% | `F9C817EF5E9B3CA8008A527A7F501DB9B45BFB55B149767AC0D40FEFE30E50B8` |
| **Tập Thẩm định (Val)** | 105 | 20.3% | `C9336C2BE6C9330BC49A6A4AD276BD4F6E9CF572DCC8A0719FA1966CBD2463B3` |

---

## 2. Phân bổ Ý định (Intent Distribution)

| Ý định (Intent) | Train (411) | Validation (105) | Tổng cộng |
|:---|:---:|:---:|:---:|
| `METRIC_AGGREGATE` | 294 | 74 | 368 |
| `UNANSWERABLE` | 56 | 14 | 70 |
| `GROUP_BY_RANKING` | 26 | 7 | 33 |
| `PERIOD_COMPARISON` | 18 | 5 | 23 |
| `CUMULATIVE_STATUS` | 17 | 5 | 22 |

---

## 3. Kiểm toán Chống Rò rỉ Dữ liệu (Cross-Split Leakage Audit)

1. **Rò rỉ Mã định danh Mẫu (`sample_id` Overlap):** `0` (Tuyệt đối không trùng lặp ID).
2. **Trùng lặp Câu hỏi Giữa Train và Val:** `14` câu hỏi trùng mẫu văn bản chung (ví dụ câu hỏi chuẩn hóa *"doanh thu hôm qua của cửa hàng là bao nhiêu?"* nhưng khác nhau về `business_id` và `as_of_date`).
3. **Cách ly Tuyệt đối với Public Test:** 1,000 câu hỏi trong `data/public_test/questions.jsonl` **KHÔNG** được sử dụng làm đầu vào cho tập Train hoặc Validation.

---

## 4. Xác nhận Chất lượng Cổng Thẩm định (10 Quality Gates)

100% mẫu trong cả 2 tập Train và Validation đều đã vượt qua 10 cổng kiểm thực:
- [x] JSON Parsing hợp lệ
- [x] JSON Schema Draft 2020-12 hợp lệ
- [x] Ràng buộc Intent Invariants
- [x] Giới hạn Enum Metric hợp lệ
- [x] Giới hạn Enum Dimension hợp lệ
- [x] Cửa sổ thời gian (start_date, end_date) hợp lệ
- [x] Khớp nối neo as_of_date chính xác
- [x] Ràng buộc phá huề ranking.criteria đầy đủ
- [x] 20 Controlled Identifiers tuân thủ nghiêm ngặt
- [x] Căn cứ Rulebook (Evidence Lineage) minh bạch từng dòng
