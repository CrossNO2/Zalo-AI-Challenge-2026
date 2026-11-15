# DATAMATE V4.0 — PHASE B: TAXONOMY & QUESTION FRAME AUDIT

**Audit Date:** 2026-11-03 11:41:07  
**Auditor:** DataMate Analytics Architect  
**Census Analyzed:** Exactly 3,000 Questions & Answers | 30 Stores (`biz_101`–`biz_130`)

---

## 1. Frame Completeness & Schema Alignment Audit

A comprehensive verification of all 3,000 extracted question frames was performed:
- **Total Records:** 3,000 / 3,000 (100% census)
- **Bidirectional Alignment:** $Q_{id} \equiv A_{id} \equiv F_{id}$ (0 orphans, 0 missing).
- **Answer Type Alignment:** 100% of declared frame output types match gold answer schemas.
- **Null / Unanswerable Semantics:** Exactly 70 questions are strictly unanswerable (`answer: null`), assigned to template `T24_UNANSWERABLE_DATA_MISSING`.

---

## 2. Taxonomy Breakdown by Computational Category

Questions were audited and grouped into 4 distinct operational categories:

1. **Deterministic Core Metrics (High Confidence):**
   - `T01_STORE_REVENUE_TIME_RANGE`: 438 questions
   - `T02_STORE_ORDER_COUNT_TIME_RANGE`: 168 questions
   - `T09_PEAK_METRIC_DATE`: 145 questions
   - `T14_AVERAGE_ORDER_VALUE`: 224 questions
   - `T08_ITEM_UNIT_PRICE_LOOKUP`: 60 questions
   - `T11_TOP_1_SELLING_ITEM_STRING`: 25 questions
   - *Subtotal: 1,060 questions (35.33%)*

2. **Derived & Line-Item Metrics (Medium Complexity, Requires Exact Catalog/Line Match):**
   - `T12_REVENUE_GROWTH_PERIOD_OVER_PERIOD`: 318 questions
   - `T06_ITEM_REVENUE_TIME_RANGE`: 221 questions
   - `T07_ITEM_QUANTITY_SOLD_TIME_RANGE`: 172 questions
   - `T05_ORDER_CANCELLATION_RATE`: 139 questions
   - `T13_REVENUE_CONTRIBUTION_PERCENTAGE`: 131 questions
   - `T04_CANCELLED_ORDER_COUNT`: 107 questions
   - `T10_TOP_N_SELLING_ITEMS_LIST`: 66 questions
   - *Subtotal: 1,154 questions (38.47%)*

3. **Domain-Specific Special Modules (Debt, Procurement, Inventory, Staff):**
   - `T16_CUSTOMER_OUTSTANDING_DEBT`: 105 questions
   - `T18_CUSTOMER_COUNT_OR_SPENDING`: 60 questions
   - `T03_STORE_ORDER_COUNT_FILTERED`: 53 questions
   - `T19_PURCHASE_ORDER_COST`: 35 questions
   - `T26_TOP_N_CUSTOMERS_LIST`: 33 questions
   - `T23_PROFIT_OR_MARGIN_METRIC`: 31 questions
   - `T28_COUNT_ENTITIES_WITH_THRESHOLD`: 26 questions
   - `T20_INVENTORY_STOCK_LEVEL`: 25 questions
   - `T22_TREND_MONOTONIC_BOOLEAN`: 23 questions
   - `T17_CUSTOMER_DEBT_TABLE`: 19 questions
   - `T27_STAFF_PERFORMANCE`: 16 questions
   - `T21_SEQUENTIAL_PERIOD_METRIC_LIST`: 14 questions
   - *Subtotal: 440 questions (14.67%)*

4. **Exceptions & Ambiguities:**
   - `T24_UNANSWERABLE_DATA_MISSING`: 70 questions (2.33%)
   - `T25_AMBIGUOUS_OR_UNCLASSIFIED`: 276 questions (9.20%)
   - *Subtotal: 346 questions (11.53%)*

---

## 3. Ambiguity & Multi-Intent Isolation

All 276 unclassified questions and 70 unanswerable questions have been cataloged in [`AMBIGUOUS_QUESTIONS.csv`](file:///D:/Github/Zalo%20AI%20Challenge/reports/v4_0_e2e/AMBIGUOUS_QUESTIONS.csv).
Inference policy: **All questions matching ambiguous criteria or unresolved semantics will default to ABSTAIN to prevent negative scoring penalties.**

**Phase B Verdict:** PASSED. Taxonomy audit verified and standardized.
