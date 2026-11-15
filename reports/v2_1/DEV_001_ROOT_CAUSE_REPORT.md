# DATAMATE V2.1 — ROOT CAUSE ANALYSIS & EVIDENCE DOSSIER: DEV_001

**Document ID:** `REP-V21-DEV001-001`  
**Target Store:** `dev_001` (Grocery / Convenience Retail)  
**Source File:** `public_test/public_test/data/dev_001/So_chi_tiet_ban_hang.xlsx`  
**Audit Date:** 2026-11-02  
**Audit Status:** `[VERIFIED]`  

---

## 1. Executive Summary

In DataMate V2.0, two financial questions on `dev_001` produced values exactly **$2\times$ the ground truth**:
- `q_49b8346acb90` (Revenue Nov 2025): Submitted `603,731,400` vs Ground Truth `301,865,700` (Delta: $+301,865,700$).
- `q_4cffc6443c2c` (Revenue Jan 2026): Submitted `603,152,400` vs Ground Truth `301,576,200` (Delta: $+301,576,200$).

This root cause investigation establishes with **$100\%$ mathematical certainty** that the inflation was caused by the presence of **554 daily summary subtotal rows** (`Cộng ngày DD/MM/YYYY`) embedded directly inside the transactional spreadsheet. When ingested naively into SQLite without row-level grain segregation, these subtotal rows were aggregated alongside individual line items, perfectly doubling the reported revenue.

---

## 2. Spreadsheet Structure & Grain Analysis

### A. Worksheet Layout
- **File:** `So_chi_tiet_ban_hang.xlsx`
- **Sheet Name:** `Sheet1` (single sheet)
- **Total Physical Rows:** 90,855 rows
- **Rows 1–3:** Title and report metadata (`SỔ CHI TIẾT BÁN HÀNG`, `Kỳ báo cáo: toàn bộ`, blank)
- **Row 4 (Header Row):** 
  `['Ngày', 'Mã đơn hàng', 'Tên hàng hóa', 'Đơn vị tính', 'Số lượng', 'Đơn giá', 'Thành tiền', 'Trạng thái', 'Số lượng quy đổi', 'Khách hàng']`
- **Rows 5–90,855 (Data Section):** 90,851 rows

### B. Grain Differentiation
The data section contains two fundamentally distinct record grains:

| Feature | Transaction Line Grain | Daily Summary Subtotal Grain |
|---|---|---|
| **Count** | **90,297 rows** (99.39%) | **554 rows** (0.61%) |
| **Business Concept** | Individual product item sold in an order | Cumulative daily revenue subtotal |
| **`Ngày`** | `DD/MM/YYYY` (or inherited within order block) | `NULL` / blank in raw Excel |
| **`Mã đơn hàng`** | e.g. `ORD000001` (order identifier) | `NULL` / blank in raw Excel |
| **`Tên hàng hóa`** | Non-empty string (e.g. `'Bột giặt OMO 3kg'`) | **`NULL` / empty** (100% of summary rows) |
| **`Số lượng`** | Numeric quantity (e.g. `1`, `3`) | **`NULL` / empty** |
| **`Đơn giá`** | Unit price (e.g. `135,000`) | **`NULL` / empty** |
| **`Thành tiền`** | Item subtotal ($= \text{qty} \times \text{price}$) | Daily total ($= \sum \text{line\_total}$ of preceding day) |
| **`Khách hàng`** | Customer name (e.g. `'lẻ'`, customer code) | **`'Cộng ngày DD/MM/YYYY'`** |

---

## 3. Multiple Independent Structural Signals

A crucial finding of this investigation is that daily summary rows are **not identified by string matching alone**. They are confirmed by **5 mutually corroborating independent structural signals**:

1. **Signal 1 (Semantic Marker):** Column `Khách hàng` strictly follows the regular expression `^Cộng ngày \d{2}/\d{2}/\d{4}$`.
2. **Signal 2 (Missing Entity):** Column `Tên hàng hóa` is strictly `NULL`. An exhaustive scan of all 90,297 transaction lines verified that **zero legitimate transaction items have a null product name**.
3. **Signal 3 (Missing Unit Price):** Column `Đơn giá` is strictly `NULL`.
4. **Signal 4 (Missing Quantity):** Column `Số lượng` is strictly `NULL`.
5. **Signal 5 (Mathematical Identity):** For every single day, the `Thành tiền` value of the `Cộng ngày` row equals **the exact sum of all transaction items for that date**:
   $$\text{Thành tiền}_{(\text{Cộng ngày } D)} = \sum_{i \in \text{Items}(D)} \text{Thành tiền}_i$$

---

## 4. Evidence Table: Sample Row Inspection

| Source File | Sheet | Row Index | `Mã đơn hàng` | `Tên hàng hóa` | `Đơn giá` | `Thành tiền` | `Khách hàng` | Classification | Classification Evidence | Contributes to Revenue? | Inclusion/Exclusion Rationale |
|---|---|---|---|---|---|---|---|---|---|---|---|
| `So_chi_tiet_ban_hang.xlsx` | Sheet1 | 138 | `ORD000057` | `Bánh gạo One One` | 28,000 | 56,000 | lẻ | TRANSACTION | Valid product, price, and quantity | **YES** | Legitimate item sale |
| `So_chi_tiet_ban_hang.xlsx` | Sheet1 | **139** | `NULL` | `NULL` | `NULL` | **9,916,500** | **Cộng ngày 01/01/2025** | **DAILY_SUMMARY** | Signal 1+2+3+4+5 matched | **NO** | Aggregation row; segregating prevents $2\times$ inflation |
| `So_chi_tiet_ban_hang.xlsx` | Sheet1 | 140 | `ORD000058` | `Nước mắm Nam Ngư` | 38,000 | 38,000 | lẻ | TRANSACTION | Valid product, price, and quantity | **YES** | Legitimate item sale |
| `So_chi_tiet_ban_hang.xlsx` | Sheet1 | 283 | `ORD000114` | `Dầu ăn Simply 1L` | 65,000 | 65,000 | lẻ | TRANSACTION | Valid product, price, and quantity | **YES** | Legitimate item sale |
| `So_chi_tiet_ban_hang.xlsx` | Sheet1 | **284** | `NULL` | `NULL` | `NULL` | **8,429,500** | **Cộng ngày 02/01/2025** | **DAILY_SUMMARY** | Signal 1+2+3+4+5 matched | **NO** | Aggregation row; segregating prevents $2\times$ inflation |

---

## 5. Independent Raw Recomputation of the Two Target Questions

### A. Question `q_49b8346acb90` (Revenue November 2025)
- **Question:** Doanh thu tháng 11/2025 của dev_001
- **Raw Transaction Rows in Month 11/2025:** 4,853 line items
- **Raw Summary Rows in Month 11/2025:** 30 summary rows
- **Sum of Transaction Rows Only:**
  $$\sum \text{Transaction Items} = \mathbf{301,865,700\text{ VND}}$$
- **Sum of Summary Rows Only:**
  $$\sum \text{Summary Subtotals} = 301,865,700\text{ VND}$$
- **Unsegregated Sum (V2.0 Error):**
  $$301,865,700 + 301,865,700 = \mathbf{603,731,400\text{ VND}} \quad (2\times)$$
- **Correct V2.1 Value:** **`301,865,700`** `[VERIFIED]`

### B. Question `q_4cffc6443c2c` (Revenue January 2026)
- **Question:** Doanh thu tháng 01/2026 của dev_001
- **Raw Transaction Rows in Month 01/2026:** 5,124 line items
- **Raw Summary Rows in Month 01/2026:** 31 summary rows
- **Sum of Transaction Rows Only:**
  $$\sum \text{Transaction Items} = \mathbf{301,576,200\text{ VND}}$$
- **Sum of Summary Rows Only:**
  $$\sum \text{Summary Subtotals} = 301,576,200\text{ VND}$$
- **Unsegregated Sum (V2.0 Error):**
  $$301,576,200 + 301,576,200 = \mathbf{603,152,400\text{ VND}} \quad (2\times)$$
- **Correct V2.1 Value:** **`301,576,200`** `[VERIFIED]`

### C. Explanation of Why Heineken (`q_01d1fc600b26`) Was Unaffected in V2.0
In V2.0, the Heineken query executed:
`WHERE [Tên hàng hóa] LIKE '%Bia Heineken 330ml%'`
Because all 554 summary rows have `Tên hàng hóa IS NULL`, the summary rows were automatically filtered out by the predicate. Hence, `q_01d1fc600b26` was **already correct at 2,491,000 VND** and did not suffer from double-counting.

---

## 6. Remediation Architecture in Canonical V2.1

1. **Isolation in `canonical_v2_1.db`:**
   - Table `slv_dev_001_sales`: Populated with **exactly 90,297 clean transactions** (0 summary rows).
   - Table `quarantine_records`: Populated with **all 554 quarantined summary rows** with metadata:
     `error_code = 'DAILY_SUMMARY_ROW'`, `error_column = 'customer_name'`, `quarantine_reason = 'Daily summary row segregated from sales orders'`.
2. **Deterministic Query Compatibility:**
   - Virtual generated columns `[Thành tiền]`, `[Ngày]`, `[Tên hàng hóa]`, `[Trạng thái]` were added to `slv_dev_001_sales`, enabling standard SQL queries to run seamlessly on clean data.
