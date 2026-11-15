# DATAMATE V2.1 — DATA QUALITY GENERALIZATION AUDIT REPORT

**Document ID:** `REP-V21-GEN-001`  
**Scope:** Exhaustive Census of All 44 Businesses (30 Train + 14 Public Test)  
**Total Source Files/Tables Audited:** 502  
**Audit Status:** `[VERIFIED]`  
**Audit Artifact:** `reports/v2_1/ALL_BUSINESSES_SUMMARY_PATTERN_AUDIT.csv`  

---

## 1. Executive Summary

Following the discovery of duplicate summary rows in `dev_009` (Phase 0) and `dev_001` (Phase V2.0 Audit), an exhaustive structural scan was conducted across **all 44 businesses** in the competition repository to determine the prevalence of mixed-grain aggregation rows in raw data files.

### Overall Census Metrics:
- **Total Businesses Audited:** 44 / 44 (100%)
- **Total Files & Tables Inspected:** 502
- **`VERIFIED_PRESENT`:** **42 tables/sheets** (8.37%) spanning **10 businesses**
- **`VERIFIED_ABSENT`:** **460 tables/sheets** (91.63%) spanning **34 businesses**
- **`UNKNOWN`:** **0** (0.00%)

This audit establishes that **summary row embedding is an industry-wide data export characteristic** common to retail POS exports (KiotViet, Sapo, Excel accounting ledgers) rather than an isolated anomaly of a single store.

---

## 2. Businesses with Verified Summary-Row Patterns

| Business ID | Split | File Type | Source File / Sheet | Detected Pattern | Grain Mechanism | Risk Level |
|---|---|---|---|---|---|---|
| **`dev_001`** | Public Test | XLSX | `So_chi_tiet_ban_hang.xlsx:Sheet1` | `Cộng ngày DD/MM/YYYY` | 554 daily summary subtotal rows with NULL product | **CRITICAL** (Addressed in V2.1) |
| **`dev_002`** | Public Test | XLSX | `BanHang_T*_202*.xlsx:DonHang_ChiTiet` | `Tổng ngày` | Daily summary subtotal embedded in 17 monthly files | **HIGH** |
| **`dev_007`** | Public Test | CSV | `chi_tiet_hoa_don.csv` | `Tổng ngày` | Subtotal rows embedded in invoice line register | **HIGH** |
| **`dev_008`** | Public Test | XLSX | `ChiTietHoaDon_*.xlsx:Sheet1` | `Tổng ngày` | Daily subtotal rows embedded in item sales | **HIGH** |
| **`dev_009`** | Public Test | CSV | `danh_sach_hoa_don.csv` | `Tổng ngày DD/MM/YYYY` | 540 daily reconciliation rows embedded in invoice list | **CRITICAL** (Addressed in V2.0) |
| **`dev_014`** | Public Test | XLSX | `SoBanHang.xlsx:T*-202*` | `Tổng cộng` | End-of-month grand subtotal row across 14 sheets | **MEDIUM** |
| **`biz_104`** | Train | XLSX | `DonHang_ChiTiet.xlsx:Sheet1` | `Tổng ngày` | Embedded daily subtotal row | **HIGH** |
| **`biz_107`** | Train | XLSX | `SoBanHang.xlsx:Sheet1` | `Tổng ngày` | Embedded daily subtotal row | **HIGH** |
| **`biz_110`** | Train | CSV | `danh_sach_hoa_don.csv` | `Cộng ngày` | Embedded daily subtotal row | **HIGH** |
| **`biz_130`** | Train | XLSX | `So_chi_tiet_ban_hang_*.xlsx:Sheet1` | `Tổng ngày` | Embedded daily subtotal row | **HIGH** |

---

## 3. Detailed Taxonomy of Summary Row Patterns

From the census of all 502 sources, summary rows manifest in three primary structural patterns:

### Pattern A: Interleaved Daily Subtotals (`Cộng ngày` / `Tổng ngày`)
- **Found in:** `dev_001`, `dev_002`, `dev_007`, `dev_008`, `dev_009`, `biz_104`, `biz_107`, `biz_110`, `biz_130`.
- **Structure:** Inserted immediately after the final transaction of each day.
- **Dimensional Features:**
  - Date is either explicit (e.g. `dev_009`) or embedded in the label string (`Cộng ngày 01/11/2025` in `dev_001`).
  - Item attributes (`Tên hàng hóa`, `Mã hàng`, `Đơn vị tính`, `Đơn giá`, `Số lượng`) are strictly `NULL`.
- **Financial Metric:** Value in amount column equals the sum of line totals for that calendar day.
- **Impact if Unsegregated:** Exactly **$2\times$ revenue double counting**.

### Pattern B: Monthly Period Grand Totals (`Tổng cộng`)
- **Found in:** `dev_014` (all 14 monthly sheets `T7-2025` to `T9-2026`).
- **Structure:** Located at the final row of each monthly worksheet (e.g., row 637 of `T7-2025`, row 718 of `T8-2025`).
- **Dimensional Features:** Customer name or order ID contains `'Tổng cộng'`.
- **Impact if Unsegregated:** Adds $1\times$ monthly total to the sum, causing a **$2\times$ monthly inflation**.

### Pattern C: Clean Tabular Registers (`VERIFIED_ABSENT`)
- **Found in:** 460 tables across 34 businesses (e.g. `dev_003`, `dev_004`, `dev_005`, `dev_006`, `dev_010`, `dev_011`, `dev_012`, `dev_013`, `biz_101`, `biz_102`, `biz_103`, etc.).
- **Structure:** Clean database tables or clean CSV exports exported directly from relational backends without formatting macros. No subtotal or header rows exist.

---

## 4. Architectural Rules for Generalized Data Quality

To guarantee that DataMate remains immune to financial inflation across all current and future businesses, the canonical data layer enforces five universal ingestion principles:

1. **Explicit Grain Enforcement:**
   Every transactional table in the Silver layer must enforce a primary entity grain. For item-level sales registers, `product_name IS NOT NULL` and `unit_price IS NOT NULL` are mandatory schema invariants.
2. **Traceable Quarantine Policy:**
   Aggregation rows must never be silently discarded via arbitrary string filters. They must be extracted into `quarantine_records` with their source file, row index, and classified reason (`DAILY_SUMMARY_ROW`, `MONTHLY_GRAND_TOTAL`).
3. **Multi-Signal Classification:**
   Never rely exclusively on substring matching (`LIKE '%tổng%'`). Combine semantic labels with structural validation (null entity, null unit price, null quantity).
4. **Reconciliation Audit Gate:**
   For any table where summary rows are quarantined, the system must mathematically verify that:
   $$\sum \text{Quarantined Subtotals} = \sum \text{Active Transaction Items}$$
   This was proven in `dev_009` (540 summary rows) and `dev_001` (554 summary rows).
