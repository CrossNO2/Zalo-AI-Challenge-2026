# ARGON REPORT TECHNICAL CORRECTIONS & AUDIT ANALYSIS
*DataMate Continuous Learning Framework | Zalo AI Challenge 2026*  
*Timestamp: 2026-11-03 21:50:00 | Author: Gemini Local (Execution Owner)*

---

## 1. Mathematical & Business-Rule Audit

### 1.1. Audit of Average Order Value ($T14$) Dependency
- **Argon Assumption:** $T14 = T01 / T02$ (AOV is simply the division of store revenue by completed order count).
- **Rulebook & Code Investigation:**
  - In `src/v4_0/templates/tier1_core.py` (L113-118), AOV is computed as:
    $$\text{AOV} = \text{round\_half\_up}\left( \frac{\sum \text{Order Money}}{\text{Count Distinct Order ID}} \right)$$
  - **Failure Modes of Naive Division ($T14 = T01 / T02$):**
    1. **Rounding Cascade:** If $T01$ is pre-rounded to an integer and $T02$ is an integer, $\text{round\_half\_up}(T01 / T02)$ may deviate by $\pm 1$ from the raw unrounded float division $\text{round\_half\_up}(\sum x_i / N)$.
    2. **Zero-Revenue Order Distortion:** Certain stores record zero-dollar warranty or voucher orders that have status "completed". If $T02$ counts these orders while $T01$ adds zero, the business definition of AOV in specific stores excludes zero-dollar orders.
    3. **Date Clamping Mismatch:** If $T01$ and $T02$ evaluate relative dates ("hôm qua", "tháng này") without synchronized `as_of_date` anchors, the time windows diverge.
  - **Correction:** $T14$ must be computed as an atomic aggregation from raw order headers within a single query context, never as a division of decoupled pre-computed outputs.

---

### 1.2. Audit of Revenue Contribution ($T13$) Dependency
- **Argon Assumption:** $T13 = T06 / T01$ (Item Revenue divided by Store Revenue).
- **Failure Modes of Naive Division:**
  1. **Semantic Grain Incompatibility:** 
     - $T06$ is aggregated from line items (`ORDER_LINE`), where each row represents a product line after item discount.
     - $T01$ in stores like `dev_006` is aggregated from order headers (`TongTienHang`).
     - As proven in our empirical check on `dev_006`, 1,316 orders have discrepancy between header `TongTienHang` and detail $\sum \text{TriGia}$. Dividing line item revenue by header revenue introduces systematic denominator bias!
  2. **Format and Output Type Mismatch:**
     - $T13$ expected output type is `percent` (e.g. `float` or decimal representation), whereas $T06$ and $T01$ are integer currency amounts (`number`).
  3. **Missing Product Line Records:**
     - In stores where certain services or delivery fees are recorded in header but not mapped to catalog items, $\sum_{\text{all items}} T06_i < T01$, distorting individual item percentage shares.
  4. **Division by Zero:**
     - If total store revenue in a micro-period (e.g. single day) is $0$, naive division crashes.
  - **Correction:** $T13$ must compute both numerator ($\sum \text{Item Amount}$) and denominator ($\sum \text{All Items Amount}$) from the **same line detail grain**, enforcing strict float normalization and zero-guarding.

---

### 1.3. Header vs Detail Reconciliation Reality Check
- **Argon Assumption:** A universal reconciliation rule $Header == \sum Detail$ can validate sales integrity across stores.
- **Local Empirical Evidence:**
  1. **`dev_006` (Pharmacy POS SQLite):**
     - Total orders with details: 37,438.
     - Exact matches (`TongTienHang == SUM(TriGia)`): 36,122 orders (96.5%).
     - Discrepancy count: **1,316 orders (3.5%)**!
     - *Cause:* Order-level multi-item bundling, rounding on fractional item taxes, and custom POS adjustments recorded at the header level.
  2. **`dev_009` (Retail CSV):**
     - The public test folder contains **only** `danh_sach_hoa_don.csv` (invoice header).
     - There is **no detail table** in `dev_009`. An assertion requiring $Header == \sum Detail$ throws a fatal `FileNotFoundError`.
- **Correction:** Discard global $Header == \sum Detail$ enforcement. Treat Header queries ($T01, T02$) and Detail queries ($T06, T07$) as distinct computational pathways governed by store-specific schemas.

---

## 2. Entity Resolution & Modifier Preservation Audit

### 2.1. The `dev_002` Coffee Variant Case Study
Inspection of `public_test/public_test/data/dev_002/BanHang_T1_2025.xlsx` revealed 13 distinct items containing the word "latte":
```
- Latte (L)
- Latte (M)
- Latte (m)
- LATTE (M)
- Matcha latte (M)
- Matcha latte (L)
- Latte (L) + Kem cheese (12.000đ)
- Latte (M) + Trân châu đen (7.000đ)
- Latte (M) + 2 Pudding trứng (20.000đ)
- Matcha latte (M) + Trân châu đen (7.000đ)
- Matcha latte (L) + Thạch cà phê (7.000đ)
...
```
- **Catastrophic Failure of Fuzzy / Substring Matching:**
  - If a query asks: *"Doanh thu của Latte (M) trong tháng 1 năm 2025?"*
  - A naive substring check `if "latte" in item.lower():` will merge `Matcha latte (M)` into `Latte (M)`, and combine Size M with Size L!
  - It will also erroneously combine base drinks with paid modifier toppings (`+ Kem cheese`, `+ Pudding trứng`).
- **Correction:**
  - Exact normalized matching must preserve size modifiers `(M)`, `(L)`, flavor prefixes (`Matcha`), and isolate add-on toppings.
  - Case normalization must map `Latte (m)`, `LATTE (M)`, and `Latte (M)` to the identical canonical SKU.

---

### 2.2. The `dev_004` PVC Pipe Unit Conversion Case Study
Inspection of `public_test/public_test/data/dev_004/DanhMuc.xlsx` revealed active conversion coefficients:
```
- Xi măng Hà Tiên PCB40 bao 50kg: Hệ số = 20, ĐV gốc = bao, Loại ĐV = tấn
- Gạch ống 8x8x18 Tuynel:         Hệ số = 1000, ĐV gốc = viên, Loại ĐV = thiên
- Cát xây tô:                     Hệ số = 4,    ĐV gốc = m3,   Loại ĐV = xe 4m3
```
- **Catastrophic Failure of Direct Summation:**
  - If a question asks: *"Trong tháng 3/2025 cửa hàng bán được bao nhiêu thiên gạch ống?"*
  - But `SoBanHang.xlsx` records transactions in base units (`viên`), a direct sum returns e.g. $50,000$ instead of $50$ thiên!
- **Correction:** Multi-unit stores must apply explicit multiplier/divider lookup tables from catalog metadata (`DanhMuc.xlsx`).

---

### 2.3. Elimination of Silent Zero-Filling
- **Flawed Pattern:** Many experimental scripts return `0` when an item name is not found in the transaction log (`sub[item_col == target].sum() -> 0`).
- **Severe Penalty Consequence:**
  - If an item was sold under an alias or variant and the parser failed to match it, returning `0` produces a guaranteed incorrect answer (-1 point penalty).
  - If the item truly was never sold in that time window, $0$ is correct.
- **Rule:** A failed entity resolution match must be treated as **UNMATCHED / ABSTAIN**, never silently defaulted to numeric `0`. Numeric `0` is only permissible when the item is confirmed to exist in the catalog but has zero active transactions in the date window.

---

## 3. Summary of Recommendations Status

| Argon Strategic Recommendation | Status | Reason & Action |
| :--- | :---: | :--- |
| **Schema Pruning & Context Compression** | **SURVIVES** | Load only relevant tables and columns per template. Reduces memory footprint and eliminate spurious column joins. |
| **Five-Stage LLM BIRD-CRITIC** | **REJECTED** | Introduces probabilistic drift and ungrounded value modifications. Replaced with DataMate's deterministic validator suite. |
| **Targeting T06 (Item Revenue) as Priority 1** | **SURVIVES (REVISED)** | T06 accounts for 298 unanswered questions (33.4% of Public set). However, unlock must proceed store-by-store starting with `dev_007` and `dev_002`. |
| **Universal $Header == \sum Detail$ Invariant** | **REJECTED** | Contradicted by raw evidence (3.5% discrepancy in `dev_006` due to order bundling; missing detail table in `dev_009`). |
| **Fuzzy / Embedding Matching for Products** | **DEFERRED** | High risk of false merges (e.g. Matcha Latte vs Latte). Must establish an exact normalized matching baseline first. |
| **Mathematical Composition ($T14=T01/T02$)** | **REVISED** | Discard cross-template output division. Compute composite metrics atomically from raw transaction rows. |
| **Anti-Join Return Filtering** | **SURVIVES** | Explicit exclusion of returned and cancelled invoice IDs before line-item aggregation is verified and mandatory. |
