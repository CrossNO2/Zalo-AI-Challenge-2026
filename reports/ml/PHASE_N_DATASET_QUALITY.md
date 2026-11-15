# BÁO CÁO CHẤT LƯỢNG TẬP DỮ LIỆU SẠCH SFT — PHASE N
## (DATAMATE PHASE N SFT DATASET QUALITY AUDIT REPORT)

**Tổ chức thực hiện:** DataMate Dataset Quality Lead & ML Engineering Team  
**Mục tiêu:** Công bố phiên bản dữ liệu sạch `v1` phục vụ SFT Baseline cho `Qwen/Qwen3.5-9B`  
**Đường dẫn thư mục:** `data/ml/processed/v1/`  
**Ngày thực hiện:** 02/11/2026  
**Trạng thái kiểm thử:** **100% CÁC CỔNG KIỂM THỰC CHẤT LƯỢNG ĐÃ VƯỢT QUA (PASS)**  

---

## 1. THỐNG KÊ TỔNG QUAN TẬP DỮ LIỆU V1

- **Tổng số mẫu gốc đầu vào:** 516 mẫu (`data/ml/golden_dataset_approved.jsonl`).
- **Mẫu sạch nghiêm ngặt (`APPROVED_CLEAN`):** **443 mẫu** (loại bỏ toàn bộ 67 lỗi Phase L/M và 6 lỗi tiềm ẩn Phase M5).
- **Mẫu sửa chữa đạt chuẩn (`APPROVED_REPAIRED`):** **08 mẫu** (4 xếp hạng khách hàng + 4 thuốc kê đơn).
- **Mẫu cách ly an toàn (`QUARANTINED`):** **65 mẫu** (lưu tại `data/ml/processed/v1/quarantine.jsonl`).
- **Tổng số mẫu SFT hợp lệ (`Candidate Dataset`):** **451 mẫu** ($443 + 8 = 451$).

---

## 2. PHÂN CHIA TẬP HUẤN LUYỆN VÀ THẨM ĐỊNH (TRAIN/VAL SPLIT)

Quy tắc: Phân tầng theo `intent` với tỷ lệ 80% Train / 20% Validation (Seed ngẫu nhiên: `42`).

| Phân đoạn | Số lượng Mẫu | Tỷ lệ (%) | Mã băm SHA-256 |
|:---|:---:|:---:|:---|
| **Tập Huấn luyện (`train_sft.jsonl`)** | **360** | 79.82% | `603b13beaefb268e56495b147c64771aa3d3e6fa6f05d12f52fa7f7349a1b4af` |
| **Tập Thẩm định (`validation_sft.jsonl`)** | **91** | 20.18% | `81b24b60685f3444f623770bf20ff60754775f40394438af188972b53b12a3cc` |
| **Tập Cách ly (`quarantine.jsonl`)** | **65** | - | `8a718471df4c38199401991566eb56b69046bbb9e1c8ed41e04334d77f17bea6` |
| **Tổng cộng** | **516** | **100.0%** | |

---

## 3. PHÂN BỐ Ý ĐỊNH TRUY VẤN (INTENT DISTRIBUTION)

| Nhóm Intent | Train SFT (360) | Val SFT (91) | Tổng Candidate (451) | Tỷ lệ (%) |
|:---|:---:|:---:|:---:|:---:|
| **`METRIC_AGGREGATE`** | 254 | 64 | **318** | 70.51% |
| **`UNANSWERABLE`** | 56 | 14 | **70** | 15.52% |
| **`GROUP_BY_RANKING`** | 26 | 7 | **33** | 7.32% |
| **`PERIOD_COMPARISON`** | 18 | 5 | **23** | 5.10% |
| **`CUMULATIVE_STATUS`** | 6 | 2 | **8** | 1.77% |
| **Tổng cộng** | **360** | **91** | **451** | **100.0%** |

---

## 4. KẾT QUẢ KIỂM TOÁN CHỐNG RÒ RỈ VÀ CHẤT LƯỢNG (QUALITY GATES)

1. **Rò rỉ ID giữa Train và Validation:** **0 mẫu** (Trùng khớp = 0).
2. **Nhiễm bẩn tập Public Test (`public_test`):** **0 mẫu** (Trùng khớp = 0).
3. **Tính toàn vẹn Cú pháp JSON:** 100% (451/451) mẫu phân tích thành công.
4. **Kiểm tra JSON Schema Tier 1 (Draft 2020-12):** **451/451 PASS**.
5. **Kiểm tra Ngữ cảnh Kinh doanh Tier 2 (Context Validator):** **451/451 PASS**.
6. **Truy vết Nguồn gốc Nhãn (Provenance Completeness):** 100% mẫu được theo dõi tại `sample_provenance.csv`.
7. **Nhật ký Sửa chữa (Repair Traceability):** Toàn bộ 8 mẫu sửa chữa được ghi lại chi tiết trước/sau tại `repair_log.csv`.

---
*Báo cáo được khởi tạo và chứng nhận bởi:*  
**DataMate ML Infrastructure & Dataset Quality Team**
