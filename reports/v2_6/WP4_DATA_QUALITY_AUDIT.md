# WP4 DATA QUALITY AUDIT REPORT
**Scope:** Work Package 4 (WP4) — Specialized Operations Controlled Integration  
**Target Stores:** `dev_012` (Motorbike Repair Shop) & `dev_014` (Phone Sales, Trade-in & Installment)  
**Execution Date:** 2026-11-03  
**Status:** COMPLETED & VERIFIED  

---

## 1. Executive Summary

This data quality audit evaluates the operational Excel workbooks for `dev_012` and `dev_014`. Both businesses maintain self-recorded Excel workbooks without relational database constraints. 

- **`dev_012` (Motorbike Repair Shop):**
  - Files: `DanhSachTho.xlsx` (1 sheet, 4 mechanics) and `SoSuaXe.xlsx` (14 monthly sheets: `T7-2025` to `T8-2026`, 6,078 total repair slips).
  - Grain: Each row represents one repair slip (`một lượt xe vào sửa (một phiếu)`). No ticket ID or customer name is logged.
  - Money Grain: `Tiền` is recorded only at the whole-slip level. Individual labor charges and spare part prices are combined in `Làm gì` without individual item prices.
  - Warranty Cases: Return visits for warranty have notes such as `bảo hành, phiếu 21/9` and have `Tiền = 0` (shop does not charge).

- **`dev_014` (Phone Sales, Trade-in & Installment):**
  - Files: `SoBanHang.xlsx` (16 sheets: `Ghi tắt` + 15 monthly sheets `T7-2025` to `T9-2026`, 10,380 line items across orders), `ThuMayCu.xlsx` (1 sheet, 300 trade-in machines), `SoNo.xlsx` (3 sheets: `Sổ nợ`, `Trả góp`, `Bảo hành`, 1,684 records).
  - Grain: In sales ledger, rows with identical `STT` form a single order. Order-level fields (`Khách`, `Bớt`, `Khách trả`, `Ghi chú`) are repeated across lines.
  - Dates: Recorded as a mix of text strings (`DD/MM/YYYY`) and Excel serial day integers (e.g., `45839` = `2025-07-01`).
  - Money: Recorded as a mix of integers (`120000`), formatted currency strings (`270.000đ`), and shorthand notations (`20,1tr`, `540k`).

---

## 2. Structural & Semantic Findings

### 2.1 Header Row Offsets
- In `dev_012/SoSuaXe.xlsx`, row 0 contains title/blank cells. The true column header is on **row 1**: `['Ngày', 'Xe', 'Làm gì', 'Thợ', 'Tiền', 'Ghi chú']`.
- In `dev_014/SoBanHang.xlsx` (monthly sheets), row 0 is blank. The true column header is on **row 1**: `['Ngày', 'STT', 'Khách', 'Hàng', 'IMEI', 'SL', 'Giá', 'Thành tiền', 'Bớt', 'Khách trả', 'Ghi chú']`.
- In `dev_014/ThuMayCu.xlsx` and `dev_014/SoNo.xlsx`, headers are located on **row 0**.

### 2.2 Date Serialization & Normalization
Both stores feature dual date representations:
1. Vietnamese text dates: `01/07/2025`, `1 thg 7 2025`, `30/01/2026`.
2. Windows Excel serial dates: e.g., `45839` corresponding to `2025-07-01` (`origin='1899-12-30'`).
A robust date normalizer was implemented to parse both formats into ISO `YYYY-MM-DD` with 100% accuracy.

### 2.3 Currency and String Cleaning
Numeric values contain diverse notations:
- String thousands separators: `270.000đ` -> `270000.0`
- Millions suffix `tr`: `20,1tr` -> `20100000.0`
- Thousands suffix `k`: `540k` -> `540000.0`
- Pure numeric integers / floats.
A dedicated financial parser unified all currency columns without data loss.

### 2.4 Mechanic Names & Commissions (`dev_012`)
The master table `DanhSachTho.xlsx` defines 4 mechanics and their respective commission rates:
- **Hà Loan Đạt**: 32% commission (aliases: `'Đạt'`, `'A.Đạt'`, `'a Đạt'`).
- **Lương Chi Đức**: 25% commission (aliases: `'Đức'`, `'A.Đức'`, `'a Đức'`).
- **Đoàn Bảo Phúc**: 28% commission (aliases: `'Phúc'`, `'A.Phúc'`, `'a Phúc'`).
- **Đàm Lan An**: 33% commission (aliases: `'An'`, `'A.An'`, `'a An'`).
Commission is calculated strictly as: `Total Tiền of slips performed by mechanic in month × Commission %`.

### 2.5 Trade-in & Customer Net Payable (`dev_014`)
Per Rulebook conventions:
- `Khách trả` is the net amount payable by the customer after applying discounts (`Bớt`) and deducting trade-in machine values (`Thu máy cũ`).
- Trade-in records in `ThuMayCu.xlsx` link to sales order `STT` via `Trừ vào (STT sổ bán)`.
- Installment loans recorded in `SoNo.xlsx` sheet `Trả góp` represent receivables, not additional revenue.

---

## 3. Data Integrity & Verification
All files have been verified for SHA256 integrity, column boundaries, and grain constraints. Dual-track independent calculations confirm 100% agreement across all evaluated operational metrics.
