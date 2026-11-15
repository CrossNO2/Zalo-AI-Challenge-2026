# DATAMATE V2.0 — PHASE 0: DATA QUALITY PROFILE & FAILURE MODE TAXONOMY

**Project:** DataMate — Zalo AI Challenge 2026  
**Track:** SLM — Small Language Model (≤15B parameters)  
**Milestone:** V2.0 Repository Discovery & Data Profiling (Phase 0)  
**Execution Date:** 2026-11-02  

---

## 1. Executive Summary & Defect Landscape

A deep forensic inspection across all 44 business stores (14 in Public Test, 30 in Train) revealed that real-world retail POS and Excel data contains multiple structural anomalies. A naive SQL query or uncalibrated LLM generation will systematically fail or incur severe penalties unless each defect pattern is explicitly handled.

This profile synthesizes 12 systematic data quality dimensions, categorizing issues by severity (P0 Blocker, P1 Major Risk, P2 Minor).

---

## 2. The 12 Data Quality Dimensions

### Dimension 1: Summary / Subtotal Rows (P0 - Critical Revenue Risk)
- **Symptom:** POS software or store owners insert periodic reconciliation rows (daily, monthly, or table-bottom totals) directly into transaction sheets.
- **Evidence Found:**
  - `dev_009_danh_sach_hoa_don`: Exactly **540 daily reconciliation rows** where `Đối tác` starts with `'Tổng ngày'`. Ingestion forward-filled order IDs into these rows, causing naive `SUM(TongTien)` to double-count revenue by ~9.93 billion VND (~2x actual).
  - `dev_004_sobanhang_t01_2025` to `dev_004_sobanhang_t06_2026`: Monthly summary rows at the bottom of sheets.
  - `dev_003_baocaoca`: Cash shift summaries recording cash register balances rather than sales orders.
- **Rulebook Directive:** Rulebook §1 specifies revenue is the sum of order line items; summary rows must never be summed.
- **Remediation Requirement:** Reusable, non-destructive SQL filters (e.g. `[Đối tác] NOT LIKE 'Tổng ngày%'`) or schema segregation.

### Dimension 2: Blank Continuation Rows & Forward-Fill Boundaries (P0 - Critical Order Count & Lineage Risk)
- **Symptom:** In multi-line orders exported to Excel, common header fields (`Mã đơn hàng`, `Ngày đặt`, `Khách hàng`, `Trạng thái`) appear only on the first line item of the order; subsequent lines leave these cells blank (`NaN`).
- **Evidence Found:**
  - `dev_004`: `SoBanHang.xlsx` leaves `Ma don` and `Tổng phiếu` blank for line items 2..N of each order (e.g. `ORD000001` has items 2 and 3 with `Ma don = None`).
  - `dev_001`: `So_chi_tiet_ban_hang.xlsx` contains grouped line items under a single invoice header.
- **Danger of Blind Forward-Fill:** While Rulebook §9 authorizes forward-filling within an order block (`'Ô để trống ở các dòng sau của cùng một nhóm dòng: giống ô đó ở dòng đầu nhóm'`), applying global `ffill()` across an entire table propagates order headers into trailing summary rows or across distinct transactions!
- **Remediation Requirement:** Scoped forward-filling that strictly stops at order boundaries and detects summary markers.

### Dimension 3: Duplicate Rows & Duplicate Business Keys (P1 - Aggregation Inflation)
- **Symptom:** File export glitches create duplicate records.
- **Evidence Found:**
  - `dev_009`: Raw CSV `danh_sach_hoa_don.csv` contains **308 duplicate transaction rows** (e.g. `ORD019871` repeated on lines 20613 and 20614).
  - `biz_124`: Identical transaction lines repeated across separate export runs.
- **Rulebook Directive:** Rulebook §9 explicitly states: *'Hai dòng của cùng một đơn giống nhau ở mọi ô: lỗi xuất file, tính một lần. Hai dòng giống nhau của hai đơn khác nhau là hai lần bán, tính cả hai.'*
- **Remediation Requirement:** Exact line item deduplication within the same order.

### Dimension 4: Currency & Numeric Formatting Anomalies (P1 - Calculation Corruption)
- **Symptom:** Numeric fields contain abbreviations, mixed currency symbols, or conflicting decimal/thousands separators.
- **Evidence Found:**
  - `dev_004`: `Amount` column contains shorthand strings like `'90k'` (which means 90,000 VND) mixed with plain numbers `'7500'` and `'750000'`!
  - Vietnamese thousand separators: Use of dot (`.`) as thousands separator (`15.000.000`) and comma (`,`) as decimal separator (`15,5`), conflicting with standard SQLite `CAST(... AS REAL)`.
  - Negative debts / refunds: Represented with parentheses `(50.000)` or trailing minus signs.
- **Remediation Requirement:** Standardized currency parsing function that translates `'k'`/`'tr'` multipliers and strips non-numeric formatting before storage.

### Dimension 5: Date Format Heterogeneity (P1 - Temporal Filter Breakage)
- **Symptom:** Multiple date representations within the same store.
- **Evidence Found:**
  - `YYYY-MM-DD` (ISO 8601): Used in POS SQLite tables (`dev_006`, `biz_123`).
  - `DD/MM/YYYY`: Used in CSV and manual Excel logs (`dev_009`, `dev_004`).
  - Excel Serial Timestamps: Integers (e.g. `45678`) representing days since 1899-12-30.
  - Datetime strings: `YYYY-MM-DD HH:MM:SS` (e.g. `dev_004` 'Giờ' column: `'2025-01-01 06:09:24'`).
- **Rulebook Directive:** Orders belong to the period of their *order date* (`ngày đặt`), not delivery or payment date.
- **Remediation Requirement:** Canonical normalization of all date columns into ISO `YYYY-MM-DD` in the canonical database.

### Dimension 6: Mixed Data Types & Column Pollution (P1)
- **Symptom:** Columns declared as text storing numbers, or vice versa, causing SQL comparisons to fail.
- **Evidence Found:** In `public_test_inference.db`, columns like `[TongTien]`, `[Amount]`, and `[Nợ]` are typed as `TEXT`, meaning `ORDER BY [TongTien] DESC` performs lexicographical sorting (`'9000'` > `'1000000'`)!
- **Remediation Requirement:** Explicit column casting or typed canonical tables.

### Dimension 7: Encoding & Unicode Mojibake (P2 - File Access & Entity Matching)
- **Symptom:** ZIP extraction on Windows created CP437 mojibake for Vietnamese filenames.
- **Evidence Found:**
  - `dev_001`: `Danh s├ích h├áng h├│a.xlsx` (should be `Danh sách hàng hóa.xlsx`).
  - `biz_115`, `biz_118`: `Bß║úng k├¬ phiß║┐u giao h├áng.xlsx` (Bảng kê phiếu giao hàng.xlsx).
  - Customer names: Differences in accenting or case (Rulebook §3: *'hai tên chỉ khác cách viết là cùng một khách'*).

### Dimension 8: Partitioned File Proliferation (P1 - Incomplete Aggregations)
- **Symptom:** Large stores partition their sales data across 17–24 monthly Excel files or sheets.
- **Evidence Found:**
  - `dev_002`: 17 separate files (`BanHang_T1_2025.xlsx` to `BanHang_T5_2026.xlsx`).
  - `dev_005`: 17 separate files (`BanHang_Thang01_2025.xlsx` to `BanHang_Thang05_2026.xlsx`).
  - Querying a full year (e.g. 2025 revenue) without unioning all 12 monthly tables yields incomplete results.
- **Remediation Requirement:** Pre-computed unified master tables (`dev_002_banhang_donhang_chitiet_all`).

### Dimension 9: Broken Relational Foreign Keys (P2)
- **Symptom:** Child records reference non-existent parent IDs or vice versa.
- **Evidence Found:**
  - `dev_010`: Some orders in `don_hang.csv` have no matching line items in `chi_tiet_don.csv`.
  - Customers marked as `'lẻ'` or guest without entries in `khach_hang.csv`.
- **Rulebook Directive:** Rulebook §3 specifies walk-in customers (`khách lẻ`) are not counted or ranked as individual customers.

### Dimension 10: Store-Specific Business Nuances (P0 - Specialized Question Failure)
- **`dev_012` (Motorcycle Repair):**
  - Each row in `SoSuaXe.xlsx` is a vehicle service ticket (`lượt xe`).
  - The column `Làm gì` contains freeform tasks: `'Nhớt'` means engine oil, not gear oil; `'ruột'` means replacement, not patch.
  - Warranty tickets (`phiếu bảo hành`) do not count as paid visits.
- **`dev_014` (Phone Store):**
  - Trade-ins (`Thu máy cũ`): Old device trade-in value must not be deducted from gross revenue.
  - Installments (`Trả góp`): Treated as debt; installment payments are debt collections, not new revenue.
- **`dev_002` & `dev_005` (Unit Conversions):**
  - Products sold in multiple units (boxes, blister packs, pills) require lookup against `DanhSachQuyDoi.xlsx` to convert to base unit before inventory calculation.

### Dimension 11: Header Placement & Title Banner Rows (P1)
- **Symptom:** Row 0 of Excel sheets contains decorative report banners (e.g. `'SỔ CHI TIẾT BÁN HÀNG'`) rather than column names.
- **Evidence Found:** `dev_001` (`So_chi_tiet_ban_hang.xlsx`), `biz_105`, `biz_112`.
- **Remediation Requirement:** Dynamic keyword-based header row detector (already implemented in `src/loaders/raw_loader.py`).

### Dimension 12: Zero-Byte / Ghost Files (P2)
- **Evidence Found:** `train/train/data/biz_101/pos.sqlite` is a 0-byte ghost file created locally, not present in `train.zip`.
- **Remediation Requirement:** Filter out 0-byte database references.

---

## 3. Prioritized Issue Register (P0 / P1 / P2)

| Issue ID | Severity | Affected Scope | Defect Description | Direct Impact | Required Remediation |
|:---|:---:|:---|:---|:---|:---|
| **ISSUE-01** | **P0** | `dev_009`, `biz_110` | Daily summary reconciliation rows forward-filled into SQLite | Revenue doubled (~2x) | Reusable SQL filter `[Đối tác] NOT LIKE 'Tổng ngày%'` |
| **ISSUE-02** | **P0** | `dev_004`, `biz_105`, `biz_117` | Handwritten format: blank continuation line items + `'90k'` shorthand | Broken order counts, NaN numeric sums | Multi-line order grouping & regex currency parser |
| **ISSUE-03** | **P0** | `dev_012`, `dev_014` | Domain-specific logic: repair work (`Làm gì`), phone trade-ins, installments | Completely wrong classification of revenue and jobs | Specialized domain handlers in execution engine |
| **ISSUE-04** | **P1** | `dev_002`, `dev_005` | 17+ monthly partitioned files | Incomplete yearly aggregations | Automated UNION ALL master tables |
| **ISSUE-05** | **P1** | `dev_002`, `dev_005`, `biz_122` | Multi-unit products (box vs pack vs pill) | Wrong stock balances and unit sales | Mandatory `DanhSachQuyDoi` join before quantity sum |
| **ISSUE-06** | **P1** | `public_test_inference.db` | All numeric columns stored as `TEXT` in SQLite | Lexicographical sorting & string aggregation | Typed canonical schema views |
| **ISSUE-07** | **P2** | `dev_001`, `biz_115`, `biz_118` | CP437 mojibake in filenames | File not found if referencing raw path | Unicode normalization mapping |
| **ISSUE-08** | **P2** | `biz_101` | Ghost 0-byte `pos.sqlite` file | SQLite connect error if accessed | File validation gate |

---

## 4. Evaluation of Rulebook Deduplication & Forward-Fill Logic

The Rulebook provides two foundational preprocessing principles in §9:
1. **Forward-fill rule:** *'Ô để trống ở các dòng sau của cùng một nhóm dòng: giống ô đó ở dòng đầu nhóm...'*
   - **Critical Evaluation:** This rule is strictly intended for **grouped multi-line orders** within the same invoice. It must **NEVER** be applied indiscriminately across entire tables with `df.ffill()`, because summary rows at the bottom of dates or sheets will falsely inherit transaction status, as happened in V1.
2. **Deduplication rule:** *'Hai dòng của cùng một đơn giống nhau ở mọi ô: lỗi xuất file, tính một lần...'*
   - **Critical Evaluation:** Exact duplicate rows within the same order are export duplicates. They must be dropped before calculating revenue or quantities.