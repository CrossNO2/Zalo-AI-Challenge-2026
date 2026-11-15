# DATAMATE V4.0 — TASK 3: DEV_009 DEDUPLICATION FORENSIC AUDIT

**Audit Date:** 2026-11-03 12:13:09  
**Target Store:** `dev_009` (Retail CSV Store)  
**Primary Source File:** `data/public_test/data/dev_009/danh_sach_hoa_don.csv`  
**Total Raw Rows:** 23,414 lines (1 header + 23,413 rows)

---

## 1. Investigation of the 4,656,000 VND Variance

### 1.1 Structural Profiling & Grain Analysis
- **Table Grain:** Each row in `danh_sach_hoa_don.csv` represents an order settlement ledger line.
- **Embedded Summary Rows:** The source file embeds end-of-day summary rows characterized by `Đối tác` starting with `"Tổng ngày..."`. These rows duplicate order amounts and must strictly be segregated.
- **Duplicate Transaction Rows:** 616 identical raw rows exist in the raw export where the entire tuple `(Đối tác, Mã hóa đơn, Ngày tháng, Trạng thái đơn, TongTien, ...)` is repeated identically (e.g. overlapping batch exports on day boundaries).

### 1.2 Quantitative Reconciliation (February 2025 Benchmark)
- **Raw sum of `TongTien` (with duplicates, no summary):** 639,533,000 VND
- **Clean sum of `TongTien` (no summary, non-cancelled, with duplicate lines):** **615,932,000 VND**
- **Clean sum of `TongTien` with exact-row deduplication (`drop_duplicates`):** **605,636,000 VND**
- **Clean sum of `Giá trị hàng` (no summary, non-cancelled, with duplicate lines):** **621,617,000 VND**
- **Clean sum of `Giá trị hàng` with exact-row deduplication:** **611,276,000 VND**

### 1.3 Variance Identification:
```
Clean TongTien (615,932,000) - Dedup Giá trị hàng (611,276,000) = 4,656,000 VND
```
This exact 4,656,000 VND discrepancy observed between V2.0 and V3.0 was caused by:
1. **Duplicate Raw Rows:** Overlapping raw transactions contributed ~10,296,000 VND.
2. **Column Semantic Shift:** `Giá trị hàng` represents the pre-discount / gross goods value, whereas `TongTien` represents the post-discount whole-order settlement.

### 1.4 Impact on the 7 Public Questions for `dev_009`
- 5 questions (`q_0329c9711c55`, `q_128fd07d838e`, `q_545c34b86eb0`, `q_599dbed4790f`, `q_7dbd343490cd`) are **ORDER COUNT** queries using `COUNT(DISTINCT Mã hóa đơn)`. Because distinct counting on order IDs inherently eliminates line/row duplicates, **all 5 order count answers are 100% verified and unaffected by the 4,656,000 VND revenue variance.**
- 1 question (`q_48469d4fc5d1`) is peak date in August 2025: Date `2025-08-30` has the highest daily volume regardless of whether `Giá trị hàng` or `TongTien` is summed (**VERIFIED_CORRECT**).
- 1 question (`q_eb7f3881e7e9`) suffered from an **anchor year slip** in the date parser (predicted 2026 instead of 2025, **INCORRECT**).
