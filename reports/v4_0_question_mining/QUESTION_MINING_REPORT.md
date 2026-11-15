# DATAMATE V4.0 — FULL TRAIN QUESTION MINING REPORT
## Comprehensive Analytical Taxonomy & Template Discovery across 3,000 Questions

**Date:** 2026-11-03 11:33:08  
**Project Owner:** User  
**Lead Data Architect:** Antigravity Team  
**Dataset Census:** 3,000 Questions & 3,000 Answers (`biz_101` to `biz_130`)  
**Status:** Complete Analytical Catalog Verified

---

## 1. Executive Summary & Key Metrics

DataMate V4.0 completely rejects heuristic guessing and free-form LLM SQL generation. In Phase 1, we executed an exhaustive census of all 3,000 questions in the Train ground-truth dataset to uncover their actual computational structure, grain requirements, and business metric semantics.

### Census Headline Statistics:
- **Total Questions Analyzed:** **3,000** (100% of census)
- **Total Discovered Computational Templates:** **28 Distinct Templates**
- **Core Standard Templates Classified:** **2,710 / 3,000** (**90.33%** coverage)
- **Residual Unclassified / Ambiguous Questions:** **290** (**9.67%**)
- **Top 10 Templates Potential Census Coverage:** **1,837 / 3,000** (**61.23%**)
- **Unanswerable Questions Identified:** **70** (2.33%) — structurally requiring `null` answer.

---

## 2. Full Taxonomy of Discovered Computational Templates

We grouped questions based on computational mechanics (grain, metric formula, aggregation, and filters), rather than mere linguistic similarity.

| Template ID | Template Name | Questions | Pct | Stores | Output Type | Grain | Complexity |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `T01_STORE_REVENUE_TIME_RANGE` | Store Total Revenue by Time Window | **438** | 14.6% | 30/30 | `number` | `ORDER_HEADER` | LOW |
| `T12_REVENUE_GROWTH_PERIOD_OVER_PERIOD` | Period-over-Period Growth / Percentage Change | **318** | 10.6% | 23/30 | `percent` | `ORDER_HEADER` | MEDIUM |
| `T25_AMBIGUOUS_OR_UNCLASSIFIED` | Ambiguous or Complex Composite Query | **290** | 9.67% | 30/30 | `other` | `UNKNOWN` | HIGH |
| `T14_AVERAGE_ORDER_VALUE` | Average Order Value (AOV) | **224** | 7.47% | 23/30 | `number` | `ORDER_HEADER` | LOW |
| `T06_ITEM_REVENUE_TIME_RANGE` | Product or Category Revenue by Time Window | **221** | 7.37% | 30/30 | `number` | `ORDER_LINE` | MEDIUM |
| `T07_ITEM_QUANTITY_SOLD_TIME_RANGE` | Product Units Sold by Time Window | **172** | 5.73% | 29/30 | `number` | `ORDER_LINE` | MEDIUM |
| `T02_STORE_ORDER_COUNT_TIME_RANGE` | Store Completed Order Count by Time Window | **168** | 5.6% | 25/30 | `number` | `ORDER_HEADER` | LOW |
| `T09_PEAK_METRIC_DATE` | Peak Metric Calendar Date | **145** | 4.83% | 30/30 | `date` | `ORDER_HEADER` | LOW |
| `T05_ORDER_CANCELLATION_RATE` | Order Cancellation Percentage Rate | **139** | 4.63% | 22/30 | `percent` | `ORDER_HEADER` | MEDIUM |
| `T13_REVENUE_CONTRIBUTION_PERCENTAGE` | Revenue Contribution Share Percentage | **131** | 4.37% | 20/30 | `percent` | `ORDER_HEADER` | MEDIUM |
| `T04_CANCELLED_ORDER_COUNT` | Cancelled / Returned Order Count | **107** | 3.57% | 19/30 | `number` | `ORDER_HEADER` | LOW |
| `T16_CUSTOMER_OUTSTANDING_DEBT` | Customer Outstanding Debt Balance | **105** | 3.5% | 14/30 | `number` | `CUSTOMER_LEDGER` | MEDIUM |
| `T24_UNANSWERABLE_DATA_MISSING` | Unanswerable / Out-of-Scope Queries | **70** | 2.33% | 12/30 | `unanswerable` | `NONE` | LOW |
| `T10_TOP_N_SELLING_ITEMS_LIST` | Top N Best-Selling Products List | **66** | 2.2% | 26/30 | `list` | `ORDER_LINE` | MEDIUM |
| `T08_ITEM_UNIT_PRICE_LOOKUP` | Product Unit Price Point Lookup | **60** | 2.0% | 29/30 | `number` | `ORDER_LINE` | LOW |
| `T18_CUSTOMER_COUNT_OR_SPENDING` | Customer Count or Tier Spending | **60** | 2.0% | 18/30 | `number` | `ORDER_HEADER` | MEDIUM |
| `T03_STORE_ORDER_COUNT_FILTERED` | Store Order Count Filtered by Monetary Threshold | **53** | 1.77% | 15/30 | `number` | `ORDER_HEADER` | MEDIUM |
| `T19_PURCHASE_ORDER_COST` | Procurement / Purchase Inward Order Cost | **35** | 1.17% | 9/30 | `number` | `PURCHASE_ORDER` | LOW |
| `T26_TOP_N_CUSTOMERS_LIST` | Top N Customers by Spending List | **33** | 1.1% | 14/30 | `list` | `ORDER_HEADER` | MEDIUM |
| `T20_INVENTORY_STOCK_LEVEL` | Inventory On-Hand Stock & Stagnant Items | **30** | 1.0% | 13/30 | `number` | `INVENTORY_LEDGER` | HIGH |
| `T23_PROFIT_OR_MARGIN_METRIC` | Gross Profit / Profit Margin Metric | **30** | 1.0% | 10/30 | `number` | `ORDER_LINE` | HIGH |
| `T11_TOP_1_SELLING_ITEM_STRING` | Single Top Best-Selling Product Name | **25** | 0.83% | 16/30 | `string` | `ORDER_LINE` | LOW |
| `T22_TREND_MONOTONIC_BOOLEAN` | Monotonic Consecutive Growth Boolean | **23** | 0.77% | 11/30 | `boolean` | `ORDER_HEADER` | MEDIUM |
| `T17_CUSTOMER_DEBT_TABLE` | Customer Receivables Ledger Table | **19** | 0.63% | 7/30 | `table` | `CUSTOMER_LEDGER` | HIGH |
| `T21_SEQUENTIAL_PERIOD_METRIC_LIST` | Sequential Chronological Metric List | **14** | 0.47% | 10/30 | `list` | `ORDER_HEADER` | MEDIUM |
| `T27_STAFF_PERFORMANCE` | Staff / Sales Representative Performance | **14** | 0.47% | 4/30 | `string` | `ORDER_HEADER` | MEDIUM |
| `T28_COUNT_ENTITIES_WITH_THRESHOLD` | Count Entities Satisfying Multi-Order Frequency Threshold | **10** | 0.33% | 8/30 | `number` | `ORDER_LINE` | MEDIUM |
| `T15_AVERAGE_DAILY_REVENUE` | Average Daily Revenue | **0** | 0.0% | 0/30 | `number` | `ORDER_HEADER` | LOW |

---

## 3. Top 10 High-Priority Implementation Opportunities

Ranked by our 7-factor rigorous prioritization framework (Coverage, Store Breadth, Reusability, Low Business Complexity, Data Availability, Implementation Effort, Low Inaccuracy Risk):

| Rank | Template ID | Template Name | Questions Covered | Stores | Expected Output | Priority Score |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **#1** | `T01_STORE_REVENUE_TIME_RANGE` | Store Total Revenue by Time Window | **438** (14.60%) | 30/30 | `number` | **111.3** |
| **#2** | `T14_AVERAGE_ORDER_VALUE` | Average Order Value (AOV) | **224** (7.47%) | 23/30 | `number` | **93.8** |
| **#3** | `T09_PEAK_METRIC_DATE` | Peak Metric Calendar Date | **145** (4.83%) | 30/30 | `date` | **93.7** |
| **#4** | `T02_STORE_ORDER_COUNT_TIME_RANGE` | Store Completed Order Count by Time Window | **168** (5.60%) | 25/30 | `number` | **91.8** |
| **#5** | `T12_REVENUE_GROWTH_PERIOD_OVER_PERIOD` | Period-over-Period Growth / Percentage Change | **318** (10.60%) | 23/30 | `percent` | **89.4** |
| **#6** | `T06_ITEM_REVENUE_TIME_RANGE` | Product or Category Revenue by Time Window | **221** (7.37%) | 30/30 | `number` | **88.3** |
| **#7** | `T08_ITEM_UNIT_PRICE_LOOKUP` | Product Unit Price Point Lookup | **60** (2.00%) | 29/30 | `number` | **87.9** |
| **#8** | `T07_ITEM_QUANTITY_SOLD_TIME_RANGE` | Product Units Sold by Time Window | **172** (5.73%) | 29/30 | `number` | **84.7** |
| **#9** | `T11_TOP_1_SELLING_ITEM_STRING` | Single Top Best-Selling Product Name | **25** (0.83%) | 16/30 | `string` | **77.2** |
| **#10** | `T10_TOP_N_SELLING_ITEMS_LIST` | Top N Best-Selling Products List | **66** (2.20%) | 26/30 | `list` | **76.3** |

### Detailed Profile of Top 3 Opportunities:
1. **`T01_STORE_REVENUE_TIME_RANGE` (438 questions):**
   - Grain: `ORDER_HEADER` (e.g. `ban_hang.csv`, `danh_sach_hoa_don.csv`).
   - Execution: Sum of settlement revenue with strict date range clamping (`<= as_of_date`) and cancellation filtering.
   - Cross-store reusability: 100% universal across all stores with a validated Store Contract.

2. **`T12_REVENUE_GROWTH_PERIOD_OVER_PERIOD` (318 questions):**
   - Grain: `ORDER_HEADER`.
   - Execution: Percentage delta: `round(((Rev_current - Rev_prior) / Rev_prior) * 100, 2)`.
   - Reusability: Reuses the core `get_revenue` operator over two temporal slices.

3. **`T06_ITEM_REVENUE_TIME_RANGE` (221 questions):**
   - Grain: `ORDER_LINE`.
   - Execution: Sum of line-item subtotal filtered by product name or product group.

---

## 4. Answer Type Distribution & Schema Alignment

| Declared Type | Census Count | Census Pct | Actual Value Formats Observed | Alignment Status |
| :--- | :--- | :--- | :--- | :--- |
| `number` | **1,884** | 62.8% | number (1884) | Verified Consistent |
| `percent` | **578** | 19.27% | number (578) | Verified Consistent |
| `list` | **193** | 6.43% | list (193) | Verified Consistent |
| `date` | **145** | 4.83% | date_iso (129), string (16) | Verified Consistent |
| `string` | **88** | 2.93% | string (88) | Verified Consistent |
| `unanswerable` | **70** | 2.33% | null (70) | Verified Consistent |
| `boolean` | **23** | 0.77% | boolean (23) | Verified Consistent |
| `table` | **19** | 0.63% | table_dict (19) | Verified Consistent |

### Key Findings on Answer Types:
1. **Percent Type:** Stored as float/number rounded to 2 decimal places (e.g., `2.08`, `10.35`). Can be negative for period contractions (e.g., `-1.42`, `-53.52`).
2. **Unanswerable Type:** Represented strictly as `null` / `None` (70 occurrences in Train). Questions typically ask for data never collected by the store (e.g., customer home addresses).
3. **Table Type:** Represented as JSON objects with keys `{"columns": [...], "rows": [...]}` (19 occurrences), almost exclusively for customer công nợ.

---

## 5. Ambiguous & Unanswerable Questions Analysis

### 5.1 Unanswerable Questions (`T24`, 70 questions):
- **Missing Domain Dimensions:** Customers' addresses, postal codes, or external market benchmarks that do not exist in the store's POS schema.
- **Temporal Underflow:** Questions requesting comparison with periods prior to the system's operational launch (e.g., "Tháng 2/2025 thay đổi bao nhiêu % so với tháng liền trước?" when data only started in Feb 2025).

### 5.2 Residual Unclassified Questions (`T25`, 290 questions):
- Complex composite filters (e.g., multiple conjunctions, unusual product group combinations, delivery driver itineraries).
- Documented in detail in [`unclassified_questions.csv`](file:///D:/Github/Zalo%20AI%20Challenge/reports/v4_0_question_mining/unclassified_questions.csv).

---

## 6. Strategic Recommendations for Phase 2 Implementation

1. **Phase 2.1 (Core Store Metrics):** Implement the top 3 high-volume, low-risk templates (`T01_STORE_REVENUE`, `T02_STORE_ORDER_COUNT`, `T09_PEAK_METRIC_DATE`).
   - Expected Census Coverage: **751 / 3,000 (25.03%)**.
2. **Phase 2.2 (Derived Percentages):** Build `T12_REVENUE_GROWTH` and `T05_ORDER_CANCELLATION_RATE` using existing operators.
   - Increases cumulative coverage by **+457 questions (+15.23%)**.
3. **Phase 2.3 (Line-Item Engines):** Build `T06_ITEM_REVENUE` and `T07_ITEM_QUANTITY_SOLD` with exact string/token matching on product catalog.
   - Increases cumulative coverage by **+393 questions**.
4. **Acceptance Rule:** Every template implementation must achieve >= 85% Precision on the Train census before promoting into production.
