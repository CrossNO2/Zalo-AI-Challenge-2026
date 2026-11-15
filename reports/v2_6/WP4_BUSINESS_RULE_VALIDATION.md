# DATAMATE V2.6 — WP4 BUSINESS RULE VALIDATION

**Phase:** Work Package 4 (Specialized Operations Controlled Integration)  
**Target Stores:** `dev_012` (Motorbike Repair Shop) & `dev_014` (Phone Sales, Trade-in & Installments)  
**Methodology:** Dual-Track Independent Verification (Pandas Engine vs Decoupled Openpyxl Stream Iterator)  
**Validation Standard:** 100% Agreement Required for Promotion

---

## 1. Store `dev_012`: Motorbike Repair Shop Semantics

### 1.1 Data Source Architecture
- **Primary Workbook:** `SoSuaXe.xlsx` containing 14 monthly sheets (`T7-2025` through `T8-2026`).
- **Reference Workbook:** `DanhSachTho.xlsx` defining mechanics and commission percentages.
- **Sheet Header Structure:** The true table header is located on **Row 1** (0-indexed row 1, 1-indexed row 2). Columns are: `['Ngày', 'Xe', 'Làm gì', 'Thợ', 'Tiền', 'Ghi chú']`.

### 1.2 Data Grain & Price Separation Rule
- **Grain:** Each row corresponds to a single repair ticket / work slip.
- **Whole-Slip Pricing:** The `Tiền` column represents the comprehensive total billed for that ticket. The workbook does **not** break down the price into parts vs labor.
- **Controlled Abstain Rule:** Any question inquiring specifically about parts-only revenue vs labor-only revenue cannot be answered with source evidence and is strictly **retained as abstain**.

### 1.3 Warranty Slip Handling
- **Warranty Identification:** Tickets representing warranty returns are flagged in the `Ghi chú` column with `"bảo hành"` (or similar notes) and have `Tiền == 0`.
- **Validation Rule:** Questions asking for warranty repair slip counts sum tickets meeting `Ghi chú.str.contains('bảo hành')`. Revenue questions naturally include these as 0, avoiding any double-counting or inflation.

### 1.4 Mechanic Commission Calculations
- **Commission Rates (`DanhSachTho.xlsx`):**
  - Hà Loan Đạt: **32%** (matching aliases: `Đạt`, `A.Đạt`, `a Đạt`)
  - Lương Chi Đức: **25%** (matching aliases: `Đức`, `A.Đức`, `a Đức`)
  - Đoàn Bảo Phúc: **28%** (matching aliases: `Phúc`, `A.Phúc`, `a Phúc`)
  - Đàm Lan An: **33%** (matching aliases: `An`, `A.An`, `a An`)
- **Formula:** $\text{Mechanic Commission} = \sum(\text{Slip Tiền for Mechanic}) \times \text{Commission \%}$.
- **Verification:** Both Track 1 and Track 2 matched to the exact VND for all mechanic sales and commission queries.

---

## 2. Store `dev_014`: Phone Sales, Trade-in & Installment Semantics

### 2.1 Data Source Architecture
- **Primary Workbook:** `SoBanHang.xlsx` containing `Ghi tắt` (item name abbreviations & catalog categories) and 15 monthly sales sheets (`T7-2025` through `T9-2026`). Header is on Row 1.
- **Receivables & Warranty Workbook:** `SoNo.xlsx` containing `Trả góp` (installment loan ledger) and `Bảo hành` (warranty repair intake ledger).
- **Trade-in Workbook:** `ThuMayCu.xlsx` recording second-hand phone purchases / trade-in transactions.

### 2.2 Order Grain & Multi-Item Sales Slips
- **Grain:** Grouped by `STT` within each monthly sheet. Rows sharing the same `STT` are line items of the same sales order.
- **Net Customer Payable:**
  - `Khách trả` is the net amount paid by the customer for the order.
  - As verified by business ledger audit: `Khách trả` already deducts discounts (`Bớt`) and trade-in phone trade allowances (`Thu máy cũ`).
  - Total customer revenue equals the sum of `Khách trả` across distinct orders in the month.

### 2.3 Trade-in Deduction Semantics
- In `ThuMayCu.xlsx`, trade-in phones have `Trừ vào (STT sổ bán)` linking them directly to the order in `SoBanHang.xlsx`.
- Trade-in queries:
  - `q_86a32a09633a`: Total trade-in intake amount in August 2025 (`117000000`).
  - `q_1019063a351e`: Total trade-in intake amount in February 2026 (`54100000`).
  - `q_0b854610073b`: Total trade-in intake amount credited against orders in September 2025 (`36300000`).

### 2.4 Product Categorization & Returns Discipline
- Using sheet `Ghi tắt`, items are unambiguously categorized into `máy mới`, `máy cũ`, and `phụ kiện`.
- In August 2025 (`T8-2025`), there are exactly **0 customer returns**, guaranteeing 100% mathematical certainty for:
  - `q_32b653051a42`: Old phone sales count (`60`).
  - `q_3fb7bbc8ec8a`: Phone sales count excluding accessories (`189`).

### 2.5 Warranty Intake Semantics
- In `SoNo.xlsx` (sheet `Bảo hành`), each row is a customer intake for repair/warranty service.
- Quarterly counts strictly sum rows whose intake date falls within the respective quarter (`q_5a9e0b8dce13` = 47, `q_a883b37bc197` = 31).

### 2.6 Installment Loans vs Revenue
- Installment loans recorded in `SoNo.xlsx` (sheet `Trả góp`) represent financing receivables. Customer monthly installments represent debt collections, not new sales revenue.
- All 11 questions involving ambiguous installment loan recovery rules or debt aging are strictly classified as `EXCLUDED_NEEDS_CLARIFICATION` and retained as `abstain`.

---

## 3. Dual-Track Independent Verification Summary

Every promoted answer was independently calculated by two entirely distinct computational engines:
1. **Track 1:** Vectorized Pandas Engine with regex-based data cleaning and date normalization.
2. **Track 2:** Decoupled Openpyxl Stream Iterator streaming row-by-row directly from raw xlsx XML cells without pandas dataframes.

**Result:**
- Total candidate questions tested: 30
- Total exact matches (Track 1 == Track 2): **30 / 30 (100.0%)**
- Discrepancies: **0**
- Candidate questions promoted: **30**
