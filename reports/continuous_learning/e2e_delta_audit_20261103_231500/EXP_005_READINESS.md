# EXP_005 PILOT READINESS & EXECUTION GATE ASSESSMENT
**Target:** Safe Exact-Match Entity Resolution Pilot on `dev_007`  
**Date:** 2026-11-03  
**Evaluator:** Gemini Local (Local Execution Owner)  

---

## 1. Execution Gate Assessment (6 Pre-Conditions)

| Condition | Requirement | Status | Inspection Evidence |
| :--- | :--- | :---: | :--- |
| **Condition 1** | E2E discrepancies documented | **PASS** | Fully documented in `E2E_DELTA_AUDIT.md`, `E2E_INVENTORY_DIFF.csv`, `E2E_ANSWER_REGRESSION.csv`, `E2E_ABSTENTION_RECONCILIATION.csv` |
| **Condition 2** | 3 existing T06 verified answers have inspectable evidence | **PASS** | `q_5e195033ee9d` (8,700,000), `q_6a52cddced60` (22,161,000), `q_6b6025944b9d` (9,225,000) verified with exact row sums in `dev_007/chi_tiet_hoa_don.csv` |
| **Condition 3** | `dev_007` source table & revenue semantics verified | **PASS** | Source: `chi_tiet_hoa_don.csv`. Filter: `Tiến độ == 'Xong'`. Metric: `Thành tiền`. Mixed date parser verified. |
| **Condition 4** | Train validation cases identified | **PASS** | `biz_115` (`q_2b77f6e637a2`, Lavie 19L -> 7,062,000), `biz_106` (`q_25e68617a9f7`, size L -> 1,088), `biz_104` (`q_41c360c34398`, size M -> 3,030) |
| **Condition 5** | Test set is frozen | **PASS** | `public_test/public_test/questions.jsonl` is frozen read-only |
| **Condition 6** | No candidate or protected artifact at risk | **PASS** | Baseline submissions (`v3_1`, `v3_2`, `v3_3`) are immutable; no candidate generated |

**Gate Verdict: ALL 6 CONDITIONS PASS.** The pilot is approved to execute exclusively on `dev_007`.

---

## 2. Entity Normalization Rules & Safety Bounds

1. **Permitted Transformations (Safe & Reversible):**
   - Collapsing consecutive whitespace into a single space (`\s+` $\to$ `" "`).
   - Trimming leading and trailing whitespace.
   - Case-insensitive comparison (`.lower()`).
   - Accent normalization only for fallback exact token grouping where store files exhibit inconsistent typing.
2. **Strictly Prohibited Transformations:**
   - NO fuzzy string matching (Levenshtein, Jaro-Winkler).
   - NO embedding / cosine similarity matching.
   - NO dropping product size (`(M)`, `(L)`, `size M`, `size L`).
   - NO dropping toppings (`+ kem cheese`, `+ tran chau`).
   - NO dropping numeric model or diameter markers (`D21` vs `D32`, `19L`, `330ml`).
   - NO silent zero-filling on unmatched entities.

---

## 3. Test Suite Results on Prescribed Edge Cases

| Test Case Name | Input Query | Target Catalog Context | Expected Outcome | Actual Result | Status |
| :--- | :--- | :--- | :--- | :--- | :---: |
| **Repeated Whitespace** | `Bia Sài Gòn Special lon` | `'Bia  Sài Gòn Special lon'` vs `'Bia Sài Gòn Special lon'` | `EXACT_MATCH` (Collapses spaces) | `EXACT_MATCH` (160 rows summed) | **PASS** |
| **Product Identity** | `Latte (M)` vs `Matcha Latte (M)` | Catalog with both products | `EXACT_MATCH` on specific item; no conflation | `EXACT_MATCH` (Tokens preserved) | **PASS** |
| **Numeric Modifiers** | `Ống nhựa PVC D21` vs `D32` | Catalog with D21 and D32 | `EXACT_MATCH` on exact diameter | `EXACT_MATCH` (D21 != D32) | **PASS** |
| **Non-Item Query** | `Hôm qua cửa hàng bán được bao nhiêu tiền?` | dev_007 catalog | `UNMATCHED` | `UNMATCHED` (No item matched) | **PASS** |
| **Missing Entity** | `""` (Empty query string) | dev_007 catalog | `UNMATCHED` | `UNMATCHED` | **PASS** |
| **Cross-Store Alien Item** | `Matcha Latte (M)` on `dev_007` | dev_007 catalog | `UNMATCHED` | `UNMATCHED` (Returns abstain) | **PASS** |

---

## 4. Scope of the dev_007 Pilot

A census examination of all 60 questions for `dev_007` revealed:
- Exactly **3 questions** in the entire Public dataset ask for the revenue of an individual menu item.
- The remaining 57 questions ask about: store totals (T01), order counts (T02), shifts, channels (Zalo OA), cancellation rates (T05), staff (T27), or categories.
- Therefore, the exact-match pilot on `dev_007` covers exactly these 3 true T06 questions.
