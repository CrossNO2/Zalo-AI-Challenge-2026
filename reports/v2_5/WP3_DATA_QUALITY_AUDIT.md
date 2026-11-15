# WP3 DATA QUALITY AUDIT REPORT
**Scope:** Work Package 3 (WP3) — Retail Summary-Row Controlled Integration  
**Target Stores:** `dev_007` (CSV format) & `dev_008` (Excel format)  
**Execution Date:** 2026-11-03  
**Status:** COMPLETED & VERIFIED  

---

## 1. Executive Summary

This data quality audit investigates the tabular retail data of `dev_007` and `dev_008` in the public test dataset. Both businesses operate restaurant/F&B businesses where sales transactions are exported at line-item grain, with order-level attributes repeated across all line items belonging to the same order.

Crucially, both stores contain **embedded daily summary rows** inside their transaction tables. If an analytics pipeline naively computes sums across numeric columns without filtering out these summary rows, revenue and transactional aggregates are severely double-counted.

A total of **1,203 embedded summary rows** were identified and classified:
- `dev_007` (`chi_tiet_hoa_don.csv`): **616 summary rows** (0.51% of 121,067 total rows)
- `dev_008` (`ChiTietHoaDon_1.xlsx`): **393 summary rows** (0.39% of 100,000 total rows)
- `dev_008` (`ChiTietHoaDon_2.xlsx`): **194 summary rows** (0.36% of 53,326 total rows)

---

## 2. Store Profiling & Architecture

### 2.1 Store `dev_007` (CSV Source)
- **Directory:** `public_test/public_test/data/dev_007`
- **Files:**
  1. `chi_tiet_hoa_don.csv`: 121,067 rows × 30 columns (24.9 MB). SHA256: `31d370c0c95a00ffd426aab95560cc6eea29dabaa2b015e60a5c4e759cb23825`.
  2. `danh_muc_hang.csv`: 61 rows × 9 columns. SHA256: `95a410aa7bfcf3cf690eeabdc7d28703f6642738cd05547541ef7c965eabf489`.
  3. `chi_tiet_nhap_hang.csv`: 1,731 rows × 13 columns. SHA256: `1ee976e0e584521eacb07619b0c7527aca4613efae071b45bee51dd9c8af05f9`.
- **Grain:** Line item within order.
  - Candidate Composite PK: `Mã bill` + `No.`
  - Product Reference: `Mã vạch` -> `danh_muc_hang.csv` (`Mã SKU`)
- **Transaction vs Summary Breakdown:**
  - Total rows: 121,067
  - Embedded daily summary rows: 616
  - Clean transaction rows: 120,451
- **Order Status Distribution (`Tiến độ`):**
  - `Xong`: 117,800 lines (Completed)
  - `Đã hủy đơn`: 2,350 lines (Cancelled)
  - `Đã trả hàng`: 246 lines (Returned)
  - `Đang xử lý`: 55 lines (In-flight / Processing)

### 2.2 Store `dev_008` (Excel Source)
- **Directory:** `public_test/public_test/data/dev_008`
- **Files:**
  1. `ChiTietHoaDon_1.xlsx`: 100,000 rows × 32 columns (13.9 MB). SHA256: `ae35b9523c0e33eccdcd9ec377df197158d64c1e2cd793d6a816ffbd94b51670`.
  2. `ChiTietHoaDon_2.xlsx`: 53,326 rows × 32 columns (7.4 MB). SHA256: `2850407a1a399071ab060990b8989da1d019ea5b5c4a4abbd9565e26578936ff`.
  3. `DanhMucHang.xlsx`: 61 rows × 8 columns. SHA256: `a1fac2c45a800612bba9a1fc73f2db450aecf14eba10a553ac1c93d6e310e4f7`.
  4. `ChiTietNhapHang.xlsx`: 1,836 rows × 13 columns. SHA256: `267d534156acb16954c9bc8e177c0eafde387868188f27ed3b8d5a866e6e0edf`.
- **Grain:** Line item within order, partitioned chronologically across `ChiTietHoaDon_1.xlsx` (2025) and `ChiTietHoaDon_2.xlsx` (2026).
  - Candidate Composite PK: `Bill` + `Số dòng`
  - Product Reference: `Ma hang` -> `DanhMucHang.xlsx` (`Mã sản phẩm bán`)
- **Transaction vs Summary Breakdown:**
  - `ChiTietHoaDon_1.xlsx`: 100,000 total rows = 393 summary rows + 99,607 transaction rows.
  - `ChiTietHoaDon_2.xlsx`: 53,326 total rows = 194 summary rows + 53,132 transaction rows.
  - Combined Total: 153,326 total rows = 587 summary rows + 152,739 transaction rows.
- **Order Status Distribution (`TT đơn` across both files):**
  - Completed: `đã lấy` (50,363), `Thành công` (49,536), `đã xong` (49,376) -> Total 149,275 lines
  - Cancelled: `hủy đơn` (1,649), `khách hủy` (1,424) -> Total 3,073 lines
  - Returned: `trả hàng` (115), `Hoàn trả` (134), `Đã hoàn hàng` (80) -> Total 329 lines
  - In-flight: `Đang giao` (34), `Đang giao dịch` (28) -> Total 62 lines

---

## 3. Structural Summary Row Anomalies

### 3.1 Signature of Summary Rows in `dev_007`
1. `Mã bill` is `NULL` or empty string `""`.
2. `Họ tên khách` contains string matching pattern `TỔNG NGÀY DD/MM`.
3. `Thành tiền` contains string formatted amounts with currency suffixes (e.g. `'18632k'`, `'21.512.000đ'`, `'13,645tr'`).
4. All other 28 columns (including `Bàn`, `Giờ bán`, `Ngày giao dịch`, `Tiến độ`, `Mã vạch`, `Khách trả`, `Còn nợ`, `Phone`) are completely `NULL`.

### 3.2 Signature of Summary Rows in `dev_008`
1. `Bill` is `NULL` (or NaN).
2. `Khách` contains string matching pattern `Tổng ngày DD/MM`.
3. `Thành tiền` contains integer/float amounts representing the total daily sales (e.g. `29290000`, `39112000`).
4. All other 30 columns (including `Trạng thái HĐĐT`, `Bàn`, `Phi ship`, `Giờ bán`, `Tổng tiền hàng`, `TT đơn`, `Ngày xuất`, `Tong tien`) are completely `NULL`.

### 3.3 Proven Filtering Rule
To obtain pure transaction rows without any summary contamination:
- **`dev_007`**: `WHERE Mã bill IS NOT NULL AND TRIM(Mã bill) != '' AND Mã bill LIKE 'ORD%'`
- **`dev_008`**: `WHERE Bill IS NOT NULL AND TRIM(Bill) != '' AND Bill LIKE 'ORD%'`

Applying this simple and deterministic rule discards 100% of summary rows while preserving 100% of valid transactions.

---

## 4. Business Metrics & Grain Rules

### 4.1 Order Level vs Line Item Level
- An order contains 1 or more line items.
- Order total metrics:
  - In `dev_007`: `Khách trả` is the total amount paid by the customer for the entire order, and `Còn nợ` is the remaining unpaid debt. `Khách trả` is repeated on every row of the bill. To sum order revenues, one must aggregate distinct orders (`Mã bill`) or sum item `Thành tiền`.
  - In `dev_008`: `Tong tien` is the customer payable for the entire order. `Tong tien` is repeated on every row of the order. Summing `Tong tien` across line items would multiply revenue by the number of items in each order! Summing must be performed at distinct `Bill` grain.

### 4.2 Order Cancellation Metrics
- Questions asking for the number of cancelled orders ("có mấy đơn huỷ", "wan mik huy bnhiu don"):
  - Must count distinct `Mã bill` / `Bill` where status indicates cancellation (`Đã hủy đơn` in dev_007; `hủy đơn` or `khách hủy` in dev_008).
  - Counting rows instead of distinct order IDs would overestimate cancellations by factor of ~3.

### 4.3 Completed Orders Metrics
- Questions asking for completed order counts:
  - In `dev_007`: distinct `Mã bill` where `Tiến độ = 'Xong'`.
  - In `dev_008`: distinct `Bill` where `TT đơn IN ('đã lấy', 'Thành công', 'đã xong')`.

---

## 5. Audit Conclusion
The summary row defect in `dev_007` and `dev_008` is completely mapped and verified. With the deterministic filtration rule established, analytics queries on transaction volume, order counts, product counts, and revenue can proceed with zero risk of summary row contamination.
