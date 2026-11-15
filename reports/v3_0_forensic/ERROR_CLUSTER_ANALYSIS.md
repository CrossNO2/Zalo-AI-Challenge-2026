# DATAMATE V3.0 — ERROR CLUSTER ANALYSIS

**Project:** DataMate — Zalo AI Challenge 2026 (SLM Track)  
**Target:** 35 Incorrect Answers in Submission #5 (`submissions/v3_0/submission.jsonl`)  
**Auditor Role:** Senior Data Engineer + Analytics Architect  
**Audit Mode:** STRICT READ-ONLY  

---

## 1. Executive Error Breakdown

The 35 incorrect answers identified in V3.0 partition into 6 distinct failure mechanisms:

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                    35 INCORRECT ANSWERS CLUSTER BREAKDOWN                   │
├──────┬──────────────────────────────────────────────────────────────┬───────┤
│ ID   │ Failure Mechanism                                            │ Count │
├──────┼──────────────────────────────────────────────────────────────┼───────┤
│ CL-1 │ dev_009 Revenue Semantics Regression (TongTien -> GiaTriHang)│   8   │
│ CL-2 │ dev_006 & dev_010 Discount/Net Revenue Semantics Mismatch    │   7   │
│ CL-3 │ Relative Time Boundary Clamping & Partial Cumulative Period  │   6   │
│ CL-4 │ Entity Resolution & Category Fuzzy Overmatch                 │   2   │
│ CL-5 │ Static Catalog Inventory Valuation Approximation             │   2   │
│ CL-6 │ Date Parsing, Serial Formats, Unit & Commission Heuristics   │  10   │
├──────┴──────────────────────────────────────────────────────────────┴───────┤
│ TOTAL VERIFIED INCORRECT ANSWERS:                                       35  │
└─────────────────────────────────────────────────────────────────────────────┘
```

---

## 2. Cluster Details & Evidence

### Cluster 1: `dev_009` Revenue Semantics Regression (8 Errors)
- **Root Cause:** In V2.0, `dev_009` answered 21 questions using `SUM([TongTien])` after excluding daily summary rows. The portal scored V2.0 at `+0.02000` (22 correct, 2 incorrect), with the 2 errors completely accounted for by unsegregated summary rows in `dev_001`. Therefore, **all 21 dev_009 answers were 100% correct in V2.0**.
- In V3.0, 8 of these 21 answers were altered by replacing `TongTien` with `Giá trị hàng`. The benchmark ground truth evaluates `TongTien`. This broke 8 previously portal-proven correct answers.
- **Affected Questions:**
  1. `q_0bac8c88238d`: V2.0=`15,535,000` $\to$ V3.0=`15,582,000` ($-1$)
  2. `q_5cb9576befc6`: V2.0=`500,782,000` $\to$ V3.0=`504,395,000` ($-1$)
  3. `q_8620011d3670`: V2.0=`611,276,000` $\to$ V3.0=`621,617,000` ($-1$)
  4. `q_a13017cca903`: V2.0=`2,007,153,000` $\to$ V3.0=`2,035,442,500` ($-1$)
  5. `q_acfd51bb9870`: V2.0=`10,706,000` $\to$ V3.0=`10,776,000` ($-1$)
  6. `q_c04e8d3d46b0`: V2.0=`558,558,500` $\to$ V3.0=`564,022,000` ($-1$)
  7. `q_c4b294bc0479`: V2.0=`1,480,662,000` $\to$ V3.0=`1,499,580,000` ($-1$)
  8. `q_d29c19d6d13e`: V2.0=`1,815,020,000` $\to$ V3.0=`1,845,660,000` ($-1$)

### Cluster 2: `dev_006` and `dev_010` Revenue Semantics (7 Errors)
- **Root Cause:** Identical to the `dev_009` failure mode, the competition benchmark's ground truth evaluates actual transaction proceeds (net payment collected) rather than catalog pre-discount amounts.
- **`dev_006` (5 errors):** Switched from `TongThanhToan` to `TongTienHang` in V3.0:
  - `q_57632dfbe478`: `276,585,400` $\to$ `275,770,400`
  - `q_f823bf8a8442`: `271,792,800` $\to$ `270,167,800`
  - `q_9ed7874d83b8`: `723,077,600` $\to$ `719,572,600`
  - `q_e5fc1ce4c0a1`: `6,554,800` $\to$ `6,494,800`
  - `q_d8706faef72f`: `11,589,500` $\to$ `11,584,500`
- **`dev_010` (2 errors):** Switched from `Thành tiền` in `don_hang.csv` to `Cộng` in `chi_tiet_don.csv`:
  - `q_7e293cd1013a`: `14,768,000` $\to$ `15,120,000`
  - `q_4b0def80878e`: `19,615,500` $\to$ `20,256,500`

### Cluster 3: Relative Time Grain & Cumulative Clamping (6 Errors)
- **Root Cause:** Questions with relative temporal expressions ("từ đầu năm tới nay", "tháng này", "bữa nay") were clamped to whole-month intervals or entire datasets rather than adhering strictly to `as_of_date`.
- **Affected Questions:**
  - `q_08f075b54698` (`dev_001`): "Từ đầu năm tới hết hnay tiệm có tổng cộng bnhiu đh rồi?" (`as_of_date: 2025-09-12`). Submitted `14,783` (clamped by order date status vs calendar date filter discrepancy).
  - `q_4df5a9b089cd` (`dev_008`): "Tu dau nam toi hom nay quan co tat ca bao nhieu don?" (`as_of_date: 2025-04-27`). Submitted `7,133`.
  - `q_16ec75d6c8a4` (`dev_008`): "Từ đầu năm ni đến hết hôm nay, quán có tổng cộng bnhiu đh rồi?" (`as_of_date: 2026-06-01`). Submitted `8,485`.
  - `q_06b7f437fcc4` (`dev_012`): "Tho Dam Lan An thang nay lam duoc tong bao nhieu tien roi?" (`as_of_date: 2026-08-31`). Full-month clamp vs as_of_date boundary.
  - `q_2e00e336cad2` (`dev_012`): "Tháng ni đếm phiếu sửa xe được mấy phiếu?" (`as_of_date: 2026-08-31`). Full-month clamp vs as_of_date boundary.
  - `q_9f2824253517` (`dev_012`): "tháng này thợ Đàm Lan An làm đc mí phiếu sửa xe hen" (`as_of_date: 2026-08-31`).

### Cluster 4: Entity Resolution & Category Fuzzy Overmatch (2 Errors)
- **`q_dec759a2f085` (`dev_002`):** Asking for "Tháng 4/2026 bán ra bao nhiêu ly Latte (M)?", submitted `229`.
  - Analysis: A regex search for `%latte%` matched both `Latte (M)` (105 completed, 121 with toppings/case variants) AND `Matcha latte (M)` (108 units). $121 + 108 = 229$.
  - Matcha latte is an entirely separate beverage category. True answer is 121 (or 105 strictly without toppings).
- **`q_3fb7bbc8ec8a` (`dev_014`):** Asking for "Th8/2025 bán được bao nhiêu máy không tính phụ kiện?", submitted `189`. Classification heuristics between ambiguous phone entries and accessories caused boundary error.

### Cluster 5: Static Catalog Inventory Valuation Approximation (2 Errors)
- **`q_77085d36e011` (`dev_007`):** "Cuối ngày 19/09/2026, hàng còn dư trong kho tính theo giá vốn đáng bao nhiêu tiền?" Submitted `146,562,947`.
  - Computed via static multiplication of catalog columns `Giá vốn * Tồn kho` in `danh_muc_hang.csv` rather than cumulative stock ledger calculation up to `19/09/2026`.
- **`q_78b932b4a560` (`dev_008`):** "Hết ngày 22/07/2026, hàng còn dư trong kho của quán tính theo giá vốn là bao nhiêu tiền?" Submitted `140,541,617`.
  - Computed via static catalog snapshot rather than temporal inventory deduction.

### Cluster 6: Date Parsing, Serial Formats, Unit & Commission Heuristics (10 Errors)
- **`q_02feb595d6b7` (`dev_004`):** Pipe PVC D32 sales. Submitted `69` including uncompleted/NaN status rows and bundles ('bó'), whereas completed sales of cây was 29.
- **`q_027f5441831d` (`dev_012`):** Technician commission in August 2025. Submitted `8,421,700` by assuming a 28% commission rate without explicit support in the dataset.
- **`q_79b2abb21862` (`dev_012`):** Daily sales yesterday of 2025-10-05. Submitted `5,602,000` (date parsing serial discrepancy).
- **`q_78126a171991` (`dev_012`):** Daily sales today 2025-10-17. Submitted `3,294,000` (raw date aggregation is `2,856,000`).
- **`q_40a6843b2c37` (`dev_012`):** Daily sales yesterday of 2025-11-06. Submitted `4,038,000` (raw date aggregation is `5,839,500`).
- **`q_0f7d15097a8c` (`dev_007`):** Order count Q3/2025. Filtered strictly `'Xong'` (4,658), omitting active orders ('Đang xử lý') or including cancellations (4,769 total).
- **`q_3d519482d665` (`dev_007`):** Order count 2026-04-10. Filtered strictly `'Xong'` (58) vs active (59).
- **`q_d0c41c37777e` (`dev_007`):** Category 'chiên xào' dish quantity in January 2026. Submitted `1,295`.
- **`q_4df64734eb4d` (`dev_008`):** Orders $\ge 410,000$ VND in January 2025. Submitted `64`.
- **`q_78b9ca050ca1` (`dev_014`):** Customer payable net of discount and trade-in in September 2026. Submitted `1,564,225,000`.
