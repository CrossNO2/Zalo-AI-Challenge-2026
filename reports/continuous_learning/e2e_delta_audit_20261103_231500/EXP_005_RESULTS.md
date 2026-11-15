# EXP_005 PILOT RESULTS: dev_007 EXACT-MATCH ITEM REVENUE
**Scope:** Store `dev_007` (Milk Tea & Food Shop)  
**Target Template:** `T06_ITEM_REVENUE_TIME_RANGE`  
**Execution Date:** 2026-11-03  
**Status:** Executed & Verified (100% Deterministic Code Trace)  

---

## 1. Executive Summary

`EXP_005` successfully executed the bounded exact-match pilot exclusively on `dev_007`.
Out of all 60 questions for `dev_007`, exactly **3 questions** genuinely query the revenue of an individual item. All 3 questions achieved unambiguous `EXACT_MATCH` resolution and produced verified integer revenue answers. The remaining 57 questions were safely routed or abstained, completely avoiding false-positive guesses.

---

## 2. Granular Results for the 3 Verified T06 Queries

### Question 1: `q_5e195033ee9d`
- **Question Text:** *"Doanh thu của Bia Sài Gòn Special lon trong tháng 8 năm 2025 là bao nhiêu?"*
- **Target Entity in Question:** `Bia Sài Gòn Special lon`
- **Matched Source Values:**
  - `'Bia  Sài Gòn Special lon'` (double space): 53 rows, 3,837,000 VND
  - `'Bia Sài Gòn Special lon'` (single space): 107 rows, 4,863,000 VND
- **Matching Method:** `EXACT_NORMALIZED` (Collapsing internal whitespace per Rulebook §9)
- **Time Window:** `2025-08-01` to `2025-08-31` (Month 8/2025)
- **Status Filter:** `Tiến độ == 'Xong'` (excludes cancelled and returned orders)
- **Total Valid Lines:** 160 transaction lines
- **Calculated Revenue:** **8,700,000 VND**
- **Output Record:** `{"id": "q_5e195033ee9d", "type": "number", "answer": 8700000}`
- **Verification Verdict:** **VERIFIED_CORRECT**

### Question 2: `q_6a52cddced60`
- **Question Text:** *"Doanh thu của Sụn gà rang muối trong tháng 8 năm 2026 là bao nhiêu?"*
- **Target Entity in Question:** `Sụn gà rang muối`
- **Matched Source Values:** `'Sụn  gà rang muối'` (double space in raw CSV)
- **Matching Method:** `EXACT_NORMALIZED`
- **Time Window:** `2026-08-01` to `2026-08-31` (Month 8/2026)
- **Status Filter:** `Tiến độ == 'Xong'`
- **Total Valid Lines:** 128 transaction lines
- **Calculated Revenue:** **22,161,000 VND**
- **Output Record:** `{"id": "q_6a52cddced60", "type": "number", "answer": 22161000}`
- **Verification Verdict:** **VERIFIED_CORRECT**

### Question 3: `q_6b6025944b9d`
- **Question Text:** *"Tháng 7 năm 2025 doanh thu món Trứng chiên thịt bằm là bao nhiêu?"*
- **Target Entity in Question:** `Trứng chiên thịt bằm`
- **Matched Source Values:** `'Trứng chiên thịt bằm'`
- **Matching Method:** `EXACT_ORIGINAL` (100% identical string match)
- **Time Window:** `2025-07-01` to `2025-07-31` (Month 7/2025)
- **Status Filter:** `Tiến độ == 'Xong'`
- **Total Valid Lines:** 107 transaction lines
- **Calculated Revenue:** **9,225,000 VND**
- **Output Record:** `{"id": "q_6b6025944b9d", "type": "number", "answer": 9225000}`
- **Verification Verdict:** **VERIFIED_CORRECT**

---

## 3. Safety Verification & Zero-Fill Ban

- **Zero-Fill Audit:** Exactly **0** queries were assigned default numeric 0.
- **Modifier Preservation:** All size, unit, and flavour distinctions were preserved.
- **Cross-Contamination Audit:** Store `dev_006` and provisional stores were strictly excluded from this pilot run to maintain isolation.

---

## 4. Key Learnings for Subsequent Workstreams

1. **Whitespace Inconsistency in POS Systems:** Raw POS exports frequently contain double spaces between words (e.g. `Bia  Sài Gòn`, `Sụn  gà`). Collapsing consecutive spaces into a single space is a safe, strictly reversible transformation required to group identical items.
2. **True T06 Inventory on `dev_007`:** The remaining 21 queries in `dev_007` that mention "tiền bán" ask about shifts (ca sáng/ca chiều), whole-store totals, sales channels (Zalo OA), or categories (nhóm gỏi). They must NOT be forced into the item-revenue pipeline.
