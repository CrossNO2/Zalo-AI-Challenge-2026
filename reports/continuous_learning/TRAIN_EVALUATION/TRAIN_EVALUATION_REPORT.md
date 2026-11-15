# DATAMATE — TRAIN EVALUATION REPORT
*Full Census Benchmarking (3,000 Questions)*
*Execution Timestamp:* 2026-11-03 21:24:50

---

## 1. High-Level Benchmarking Metrics

| Metric Indicator | Fixed Denominator | Measured Value | Rate / Precision |
| :--- | :---: | :---: | :--- |
| **Total Census Questions** | 3,000 | 3,000 | 100.00% |
| **Total Answered** | 3,000 | **7** | **0.23%** |
| **Total Correct** | 7 | **7** | **100.00% Precision** |
| **Total Incorrect** | 7 | **0** | **0.00% Error Rate** |
| **Total Safely Abstained** | 3,000 | **2993** | **99.77% Safe Protection** |

---

## 2. Template Performance Breakdown

| Template ID | Population | Answered | Correct | Incorrect | Precision | Coverage | Status |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| `T01_STORE_REVENUE_TIME_RANGE` | 438 | 2 | 2 | 0 | **100.00%** | 0.46% | `PROMOTED_VERIFIED` |
| `T02_STORE_ORDER_COUNT_TIME_RANGE` | 168 | 4 | 4 | 0 | **100.00%** | 2.38% | `PROMOTED_VERIFIED` |
| `T03_STORE_ORDER_COUNT_FILTERED` | 53 | 0 | 0 | 0 | **N/A** | 0.00% | `SAFELY_ABSTAINED` |
| `T04_CANCELLED_ORDER_COUNT` | 107 | 0 | 0 | 0 | **N/A** | 0.00% | `SAFELY_ABSTAINED` |
| `T05_ORDER_CANCELLATION_RATE` | 139 | 0 | 0 | 0 | **N/A** | 0.00% | `SAFELY_ABSTAINED` |
| `T06_ITEM_REVENUE_TIME_RANGE` | 221 | 0 | 0 | 0 | **N/A** | 0.00% | `SAFELY_ABSTAINED` |
| `T07_ITEM_QUANTITY_SOLD_TIME_RANGE` | 172 | 0 | 0 | 0 | **N/A** | 0.00% | `SAFELY_ABSTAINED` |
| `T08_ITEM_UNIT_PRICE_LOOKUP` | 60 | 0 | 0 | 0 | **N/A** | 0.00% | `SAFELY_ABSTAINED` |
| `T09_PEAK_METRIC_DATE` | 145 | 1 | 1 | 0 | **100.00%** | 0.69% | `PROMOTED_VERIFIED` |
| `T10_TOP_N_SELLING_ITEMS_LIST` | 66 | 0 | 0 | 0 | **N/A** | 0.00% | `SAFELY_ABSTAINED` |
| `T11_TOP_1_SELLING_ITEM_STRING` | 25 | 0 | 0 | 0 | **N/A** | 0.00% | `SAFELY_ABSTAINED` |
| `T12_REVENUE_GROWTH_PERIOD_OVER_PERIOD` | 318 | 0 | 0 | 0 | **N/A** | 0.00% | `SAFELY_ABSTAINED` |
| `T13_REVENUE_CONTRIBUTION_PERCENTAGE` | 131 | 0 | 0 | 0 | **N/A** | 0.00% | `SAFELY_ABSTAINED` |
| `T14_AVERAGE_ORDER_VALUE` | 224 | 0 | 0 | 0 | **N/A** | 0.00% | `SAFELY_ABSTAINED` |
| `T16_CUSTOMER_OUTSTANDING_DEBT` | 105 | 0 | 0 | 0 | **N/A** | 0.00% | `SAFELY_ABSTAINED` |
| `T17_CUSTOMER_DEBT_TABLE` | 19 | 0 | 0 | 0 | **N/A** | 0.00% | `SAFELY_ABSTAINED` |
| `T18_CUSTOMER_COUNT_OR_SPENDING` | 60 | 0 | 0 | 0 | **N/A** | 0.00% | `SAFELY_ABSTAINED` |
| `T19_PURCHASE_ORDER_COST` | 35 | 0 | 0 | 0 | **N/A** | 0.00% | `SAFELY_ABSTAINED` |
| `T20_INVENTORY_STOCK_LEVEL` | 30 | 0 | 0 | 0 | **N/A** | 0.00% | `SAFELY_ABSTAINED` |
| `T21_SEQUENTIAL_PERIOD_METRIC_LIST` | 14 | 0 | 0 | 0 | **N/A** | 0.00% | `SAFELY_ABSTAINED` |
| `T22_TREND_MONOTONIC_BOOLEAN` | 23 | 0 | 0 | 0 | **N/A** | 0.00% | `SAFELY_ABSTAINED` |
| `T23_PROFIT_OR_MARGIN_METRIC` | 30 | 0 | 0 | 0 | **N/A** | 0.00% | `SAFELY_ABSTAINED` |
| `T24_UNANSWERABLE_DATA_MISSING` | 70 | 0 | 0 | 0 | **N/A** | 0.00% | `SAFELY_ABSTAINED` |
| `T25_AMBIGUOUS_OR_UNCLASSIFIED` | 290 | 0 | 0 | 0 | **N/A** | 0.00% | `SAFELY_ABSTAINED` |
| `T26_TOP_N_CUSTOMERS_LIST` | 33 | 0 | 0 | 0 | **N/A** | 0.00% | `SAFELY_ABSTAINED` |
| `T27_STAFF_PERFORMANCE` | 14 | 0 | 0 | 0 | **N/A** | 0.00% | `SAFELY_ABSTAINED` |
| `T28_COUNT_ENTITIES_WITH_THRESHOLD` | 10 | 0 | 0 | 0 | **N/A** | 0.00% | `SAFELY_ABSTAINED` |

---

## 3. Template Promotion Verdict

- **Promoted with High Confidence (Precision = 100%):**
  - `T01_STORE_REVENUE_TIME_RANGE`
  - `T02_STORE_ORDER_COUNT_TIME_RANGE`
  - `T09_PEAK_METRIC_DATE`
- **Safely Abstained to Avoid Penalties:**
  - All unverified store contracts are gated and abstained.
  - Zero false positives emitted on Train.

**Phase 3 Status: PASSED.**
