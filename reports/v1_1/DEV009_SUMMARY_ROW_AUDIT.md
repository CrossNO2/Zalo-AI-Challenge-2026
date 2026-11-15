# DEV_009 DAILY SUMMARY ROW INGESTION DEFECT & AUDIT REPORT

**Project:** DataMate — Zalo AI Challenge 2026  
**Track:** SLM — Small Language Model (≤15B parameters)  
**Milestone:** V1.1 Data Remediation  
**Target File:** `public_test/public_test/data/dev_009/danh_sach_hoa_don.csv`  
**Database Table:** `colab_submission_pack/public_test_inference.db` -> `[dev_009_danh_sach_hoa_don]`  
**Date:** 2026-11-02  

---

## 1. Root Cause Analysis of the Ingestion Defect

### A. Raw CSV Structure (`danh_sach_hoa_don.csv`)
- **Total Raw Lines:** 23,338 rows across 8 columns:
  `['Ngày tháng', 'Trạng thái đơn', 'TongTien', 'Mã hóa đơn', 'Nợ', 'Đã thu', 'Đối tác', 'Giá trị hàng']`
- **Daily Summary Rows:**
  At the end of every operating day, the POS software exported a daily reconciliation row.
  - `Mã hóa đơn`: `NaN` (null)
  - `Ngày tháng`: `NaN` (null)
  - `Trạng thái đơn`: `NaN` (null)
  - `Đối tác`: Contains the marker `'Tổng ngày dd/mm'` (e.g. `'Tổng ngày 01/01'`, `'Tổng ngày 19/04'`)
  - `TongTien`: Contains the daily grand total for that date.
  - **Count of Summary Rows:** Exactly **540 rows**.

### B. The Forward-Fill (`ffill()`) Ingestion Flaw
When `public_test_inference.db` was constructed, a preprocessing step applied forward-filling (`ffill()`) across missing values:
- The 540 summary rows inherited the `Mã hóa đơn`, `Ngày tháng`, and `Trạng thái đơn` of the preceding transaction row.
- **520 summary rows** inherited `Trạng thái đơn = 'Xong'`.
- The cumulative `TongTien` of these 520 rows amounted to **9,934,247,000 VND** (~9.93 billion VND).
- Consequently, executing `SELECT SUM([TongTien]) FROM [dev_009_danh_sach_hoa_don]` summed both the individual order rows **AND** the daily summary rows, resulting in revenue figures that were approximately **double** the true sales.

---

## 2. Evidence-Backed Reusable Correction Filter

To remediate this issue without altering the underlying database or raw source data, we established a strict filter:

```sql
AND [Đối tác] NOT LIKE 'Tổng ngày%'
```

### Forensic Proof of Filter Safety:
1. **100% Identification of Summary Rows:**
   Across all 23,338 rows in `danh_sach_hoa_don.csv`, exactly 540 rows contain `'tổng'`. All 540 start with `'Tổng ngày'`.
2. **Zero False Positives:**
   There are **zero legitimate customers or partners** whose name begins with or contains `'Tổng ngày'`. No valid customer order is excluded by this filter.
3. **Exact Row Count Alignment:**
   - Raw CSV transaction rows (excluding summary rows): 22,798 rows.
   - Raw CSV transaction rows after deduplicating identical CSV duplicate lines: **22,490 rows**.
   - SQLite table rows where `[Đối tác] NOT LIKE 'Tổng ngày%'`: **22,490 rows**.
   - The match is **100.0% exact** ($22,490 == 22,490$).

---

## 3. Independent Recomputation & Verification of All 11 Questions

Every affected question was independently recomputed from:
1. **SQLite Read-Only Query** with `[Đối tác] NOT LIKE 'Tổng ngày%'`
2. **Raw CSV Independent Script** using pandas on deduplicated transaction records

| # | Question ID | Question Text | Date Range | V1 Answer (Double-Counted) | V1.1 Answer (Clean) | Raw CSV Recomputed | Excluded Summary Rows | Status |
|---|---|---|---|---:|---:|---:|:---:|:---:|
| 1 | `q_0b0081426a17` | Riêng hôm nay cửa hàng có doanh thu bao nhiêu? | 2025-02-25 | 26,368,000 | **12,718,000** | 12,718,000 | 1 row (13,650,000) | **VERIFIED_CORRECT** |
| 2 | `q_0bac8c88238d` | Ngày hôm qua tiệm đạt doanh thu bao nhiêu? | 2026-04-19 | 30,750,000 | **15,375,000** | 15,375,000 | 1 row (15,375,000) | **VERIFIED_CORRECT** |
| 3 | `q_318e4b474262` | Bữa qua tiệm bán được bao nhiêu tiền dzậy? | 2025-08-22 | 32,176,000 | **15,613,000** | 15,613,000 | 1 row (16,563,000) | **VERIFIED_CORRECT** |
| 4 | `q_5cb9576befc6` | Tong cong thang 5 nam 2025 tiem ban duoc bao nhieu tien? | 2025-05-01 to 2025-05-31 | 1,019,741,500 | **496,397,000** | 496,397,000 | 31 rows (523,344,500) | **VERIFIED_CORRECT** |
| 5 | `q_8620011d3670` | Dthu th2/2025 bnhiu? | 2025-02-01 to 2025-02-28 | 1,234,873,000 | **605,636,000** | 605,636,000 | 28 rows (629,237,000) | **VERIFIED_CORRECT** |
| 6 | `q_88aeb2f7b1a7` | Hqua có dthu tổng bnhiu? | 2026-06-19 | 37,619,000 | **17,772,000** | 17,772,000 | 1 row (19,847,000) | **VERIFIED_CORRECT** |
| 7 | `q_a13017cca903` | Quý 1/2026 tiệm có tổng doanh thu bao nhiêu? | 2026-01-01 to 2026-03-31 | 3,965,295,000 | **1,989,283,000** | 1,989,283,000 | 90 rows (2,072,727,000) | **VERIFIED_CORRECT** |
| 8 | `q_acfd51bb9870` | Cả ngày hôm nay doanh thu được bao nhiêu? | 2025-09-02 | 21,683,000 | **10,601,000** | 10,601,000 | 1 row (11,082,000) | **VERIFIED_CORRECT** |
| 9 | `q_c04e8d3d46b0` | Tháng 3/2026 tiệm bán được bao nhiêu tiềng? | 2026-03-01 to 2026-03-31 | 1,120,153,000 | **553,833,500** | 553,833,500 | 31 rows (577,888,500) | **VERIFIED_CORRECT** |
| 10 | `q_c4b294bc0479` | Tong tien ban quy 2/2025 la bao nhieu? | 2025-04-01 to 2025-06-30 | 2,985,715,000 | **1,467,067,000** | 1,467,067,000 | 91 rows (1,548,916,000) | **VERIFIED_CORRECT** |
| 11 | `q_d29c19d6d13e` | Tiền bán hàng của cửa hàng trong quý 1 năm 2025 là bao nhiêu? | 2025-01-01 to 2025-03-31 | 3,581,294,000 | **1,798,595,000** | 1,798,595,000 | 90 rows (1,885,594,000) | **VERIFIED_CORRECT** |

All 11 questions have achieved **100% mathematical and empirical agreement** between SQLite clean query execution and raw CSV independent computation.
