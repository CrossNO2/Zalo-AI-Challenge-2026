# EXP_009 FAILURE & ABSTENTION ANALYSIS
## Public T06 Diagnostic: Root Cause Accounting & False Positive Audit

**Run ID:** `exp_009_20261104_004500`  
**Execution Agent:** Gemini Local (Local Execution Owner)  
**Technical Reviewer:** ChatGPT (Independent Technical Reviewer)  
**Census Target:** 288 Public T06 Questions.

---

## 1. Executive Summary

Across all 288 questions evaluated in **EXP_009**:
- **0 False Positive Entity Merges:** Exactly zero queries matched an unintended or incorrect catalog entity.
- **0 Technical Execution Errors:** Zero crashes, zero unhandled exceptions, zero malformed JSON outputs.
- **0 Silent Zero-Fills:** No missing or malformed data fell back to a default `0.0`.
- **285 Safe Abstentions:** All non-verified questions abstained under mutually exclusive, fully audited categories.

---

## 2. Mutually Exclusive Abstention Census

Every question among the 288 was mapped to exactly one primary root-cause category:

| Primary Abstention Category | Count | % of Total (288) | Technical Root Cause | Mitigation Strategy |
|---|:---:|:---:|---|---|
| **`UNMATCHED`** | **253** | 87.85% | Query targets out-of-catalog item OR was misclassified into T06 during keyword ingestion (actually asks for store total, shift, growth %, debt, etc.) | Route misclassified queries to their respective verified templates (T01, T02, T12). |
| **`UNSUPPORTED_STORE`** | **14** | 4.86% | Store `dev_012` is an automotive/motorcycle repair service without individual retail item sales tables | Permanent abstention or dedicated service repair schema module. |
| **`MISSING_DETAIL_DATA`** | **12** | 4.17% | Store `dev_009` (11 queries) has only invoice headers without item catalog; Store `dev_003` (1 query) has item inventory but sales files lack item lines | Keep abstained for item revenue; route `dev_009` store queries to T01. |
| **`SEMANTICS_UNVERIFIED`** | **6** | 2.08% | Target item matched cleanly in catalog (`dev_001`: 2, `dev_005`: 2, `dev_010`: 2), but store revenue contracts and status filters are unverified | Conduct store contract audit before enabling candidate promotion. |
| **`VERIFIED`** | **3** | 1.04% | Fully verified item, date, status, and revenue calculation on store `dev_007` ($\Delta = 0$) | Promoted for candidate consideration. |
| **TOTAL** | **288** | **100.0%** | **Mutually exclusive sum exactly equals 288** | — |

---

## 3. False Positive Entity Merge Audit

A major risk in natural language product resolution is **false positive merging** (e.g. matching a generic word like `"cà phê"` to `"Cà phê sữa (L)"` when the customer meant store revenue, or matching `"Latte"` to `"Matcha latte"`).

In EXP_009, the `HardenedEntityResolver` achieved **0 false positive merges**:
1. **Longest Stem First & Boundary Matching:** Substrings were prevented from greedily matching compound products.
2. **Sibling Ambiguity Rejection:** Queries asking for generic family names without size or variant modifiers were caught by the ambiguity guard.
3. **Manual Verification of All 10 Matched Items:**
   - `q_5e195033ee9d` $\to$ `Bia Sài Gòn Special lon` (dev_007) — Ground Truth Exact.
   - `q_6a52cddced60` $\to$ `Sụn gà rang muối` (dev_007) — Ground Truth Exact.
   - `q_6b6025944b9d` $\to$ `Trứng chiên thịt bằm` (dev_007) — Ground Truth Exact.
   - `q_01d1fc600b26` $\to$ `Bia Heineken 330ml` (dev_001) — Clean Exact Match.
   - `q_d4b2f0aaf69a` $\to$ `Bia Sài Gòn Special 330ml` (dev_001) — Clean Exact Match.
   - `q_596f5cfa121c` $\to$ `Cà phê muối (M)` (dev_003) — Clean Exact Match.
   - `q_5b50ea8b0bae` $\to$ `Savi Losartan 50mg hộp 3 vỉ x 10 viên` (dev_005) — Clean Exact Match.
   - `q_da623a004480` $\to$ `Prednisolon 5mg Boston chai 500 viên` (dev_005) — Clean Exact Match.
   - `q_2f1be262f623` $\to$ `Bao tay bao chân sơ sinh set 3 đôi` (dev_010) — Synonym Exact Match.
   - `q_427b79554ed7` $\to$ `Nước giặt xả D-nee 3000ml` (dev_010) — Clean Exact Match.

---

## 4. Analysis of the 253 `UNMATCHED` Queries

Why did 253 queries return `UNMATCHED`?
Detailed intent classification reveals that **138 out of the 253 queries (54.5%) are NOT item revenue queries**:
- **Store-Level Revenue Queries (67 questions):** Queries containing words like `"quán"`, `"cửa hàng"`, `"tổng dthu"`, `"hôm qua"`.
- **Month-over-Month Growth Queries (22 questions):** Queries asking for percentage increases/decreases (`"tăng hay giảm bao nhiêu %"`).
- **Product Category Aggregations (19 questions):** Queries asking for category groups (`"nhóm đồ dùng"`, `"nhóm máy mới"`, `"thuốc kê đơn"`).
- **Trade-in / Debt Queries (14 questions):** Queries regarding old machine deductions (`"thu máy cũ trừ vào đơn"`).
- **Supplier / Stock Queries (10 questions):** Queries asking for purchase cost or inventory counts.
- **Threshold / Average Queries (6 questions):** Queries asking for count of bills above a threshold or average order size.

The remaining **115 queries** query menu items or goods that either do not exist in the store's static catalog (seasonal specials, ad-hoc items) or are phrased with colloquial terms outside the catalog tokens. Abstaining on these protects the competition score against blind guessing.
