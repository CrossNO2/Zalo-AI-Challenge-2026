# NEXT EXPERIMENT DESIGN: LEAKAGE-RESISTANT EVALUATION & PILOT T06
*DataMate Continuous Learning Framework | Zalo AI Challenge 2026*  
*Timestamp: 2026-11-03 21:52:00 | Author: Gemini Local (Execution Owner)*

---

## 1. Leakage-Resistant Train Evaluation Protocol

### 1.1. Motivation & Prevention of Data Leakage
To ensure that template improvements on Train generalize faithfully to the Public test set without overfitting:
1. **Store-Level Disjoint Partitioning:** 
   - Never randomly split questions across Train and Validation at the question level. Questions within the same store share identical schemas, item catalogs, and temporal boundaries.
   - Partition the 30 Train stores into 3 industry-stratified folds (10 stores each):
     - **Fold 1 (F&B / Restaurants):** Stores with dish orders, shift records, table service.
     - **Fold 2 (Retail / Pharmacies):** Stores with barcode items, drug catalogs, batch expiry.
     - **Fold 3 (Services / Wholesale):** Stores with service bookings, multi-unit conversions.
2. **Frozen Hold-Out Benchmark:**
   - Designate Fold 3 (10 stores, ~1,000 questions) as a strictly frozen test hold-out.
   - Tune template regexes, date parsers, and slot gates exclusively on Folds 1 & 2.
   - Evaluate on Fold 3 only once per major release version.
3. **Public Test Quarantine:**
   - The 1,000 Public test questions remain an immutable evaluation set, never used as an iterative tuning oracle or for manual per-question hardcoding.

---

### 1.2. Evaluation Metric Matrix
For each `(Store, Template)` pair, report:
- $N_{\text{pop}}$: Total census questions belonging to template in population.
- $N_{\text{answered}}$: Number of questions answered by engine ($ptype \neq \text{abstain}$).
- $N_{\text{correct}}$: Number of exact matches with ground truth.
- $N_{\text{incorrect}}$: Number of erroneous predictions.
- $N_{\text{abstain}}$: Number of safely abstained questions.
- **Precision:** $\frac{N_{\text{correct}}}{N_{\text{correct}} + N_{\text{incorrect}}}$. (Threshold: $\ge 98.0\%$ for production; $\ge 95.0\%$ for research; $< 95.0\%$ BLOCKED).
- **Net Expected Score Gain:**
  $$\mathbb{E}[\Delta \text{Score}] = \frac{N_{\text{correct}} \times (+1) + N_{\text{incorrect}} \times (-1)}{1000}$$
- **Uncertainty & Sample Size Constraint:**
  - If $N_{\text{answered}} < 30$, template promotion requires **100% audit** of all answered questions with raw-data provenance. Promotion across stores without individual store audit is forbidden.

---

## 2. Smallest Safe Next Experiment (Pilot T06 Exact-Matching)

### 2.1. Experiment Title
**`EXP_005_PILOT_T06_EXACT_MATCH`**: Pilot exact-normalized item revenue evaluation on `dev_007` and `dev_002`.

### 2.2. Scope & Target Questions
- **Stores in Scope:** Exactly two stores with clean item-detail tables:
  1. **`dev_007` (Restaurant):** File `chi_tiet_hoa_don.csv`. Column `Mặt hàng`, `Thành tiền`, `Ngày giao dịch`. (24 questions in Public inventory).
  2. **`dev_002` (Coffee Chain):** Monthly files `BanHang_T*.xlsx`. Column `Tên sản phẩm`, `Tổng tiền`, `Ngày đặt hàng`. (8 questions in Public inventory).
- **Total Target Questions:** Exactly **32 questions** (out of 298 T06 backlog).
- **Excluded Stores:** All other 12 stores remain 100% abstained.

### 2.3. Exact Normalized Matching Methodology
1. **Catalog Harvesting:**
   - Extract unique canonical item names from `dev_007` (110 dishes) and `dev_002` (131 beverages).
   - Generate exact lowercase unaccented index:
     - e.g. `cơm chiên hải sản` $\to$ `com chien hai san`
     - `latte (m)` $\to$ `latte (m)`
2. **Strict Modifier & Size Preservation:**
   - Size tags `(m)`, `(l)` and flavor tags (`matcha`, `cheese`) are mandatory token constraints.
   - Query for "Latte (M)" matches ONLY records where canonical normalized item equals `latte (m)`.
   - Matching "Latte" against "Matcha Latte" is strictly prohibited.
3. **Temporal Anchor & Status Filtering:**
   - Filter `dev_007` with `Tiến độ == 'Xong'` and serial date parsing (`parse_mixed_date`).
   - Filter `dev_002` with `Trạng thái đơn hàng == 'Hoàn thành'`.
4. **Abstention Discipline (Zero-Fill Ban):**
   - If the queried item name does not match any catalog entry with 100% token coverage, return `abstain`.
   - Do NOT emit numeric `0`.

### 2.4. Acceptance Criteria & Quality Gates
- **Gate 1 (Train Pilot):** Run exact matching on Train stores with similar F&B detail tables (`biz_101`, `biz_114`). Must achieve $\ge 98.0\%$ precision on answered subset.
- **Gate 2 (Zero Regression):** Existing 95 answers in V3.3 candidate must remain byte-for-byte identical.
- **Gate 3 (Expected Gain):**
  - If 15–20 questions of the 32 qualify with high confidence:
    $$\Delta \text{Score} = +15 \times (+0.001) = +0.01500$$
    Projected Portal Score moves from $\sim +0.065 \to \sim +0.080$!

### 2.5. Stop Conditions
- If any entity query exhibits false-positive multi-item merging: ABORT template for that store immediately.
- If precision drops below $95\%$ on Train verification: HALT expansion and preserve current 95-answer V3.3 candidate.
