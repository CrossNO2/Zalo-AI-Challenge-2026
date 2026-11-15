# PUBLIC E2E FAILURE & ABSTENTION ANALYSIS

**Total Questions Abstained:** 982 / 1,000

## 1. Top Abstention & Blockage Reasons

| Abstention Reason | Count | Category | Mitigation Strategy |
| :--- | :--- | :--- | :--- |
| `ENTITY_UNSUPPORTED_CATALOG: NO_CATALOG` | 249 | ENTITY | Audit store schema & provide verified logic |
| `UNSUPPORTED_TEMPLATE_T25_AMBIGUOUS_OR_UNCLASSIFIED` | 143 | SEMANTICS | Audit store schema & provide verified logic |
| `SLOT_GATE_REJECT_CUSTOMER` | 120 | SLOT_GATE | Audit store schema & provide verified logic |
| `ENTITY_UNMATCHED: ENTITY_NOT_FOUND` | 54 | ENTITY | Audit store schema & provide verified logic |
| `TIME_WINDOW_UNRESOLVED` | 50 | SEMANTICS | Audit store schema & provide verified logic |
| `SLOT_GATE_REJECT_STAFF` | 40 | SLOT_GATE | Audit store schema & provide verified logic |
| `NUMERATOR_ENTITY_UNSUPPORTED_CATALOG` | 40 | ENTITY | Audit store schema & provide verified logic |
| `EXCEPTION_OperationalError` | 36 | SEMANTICS | Audit store schema & provide verified logic |
| `GROWTH_PERIOD_UNRESOLVED` | 25 | SEMANTICS | Audit store schema & provide verified logic |
| `UNSUPPORTED_TEMPLATE_T04_CANCELLED_ORDER_COUNT` | 21 | SEMANTICS | Audit store schema & provide verified logic |
| `UNSUPPORTED_TEMPLATE_T05_ORDER_CANCELLATION_RATE` | 19 | SEMANTICS | Audit store schema & provide verified logic |
| `SLOT_GATE_REJECT_PAYMENT_CREDIT` | 18 | SLOT_GATE | Audit store schema & provide verified logic |
| `UNSUPPORTED_TEMPLATE_T11_TOP_1_SELLING_ITEM_STRING` | 17 | SEMANTICS | Audit store schema & provide verified logic |
| `UNSUPPORTED_TEMPLATE_T03_STORE_ORDER_COUNT_FILTERED` | 14 | SEMANTICS | Audit store schema & provide verified logic |
| `UNSUPPORTED_TEMPLATE_T08_ITEM_UNIT_PRICE_LOOKUP` | 13 | SEMANTICS | Audit store schema & provide verified logic |
| `UNSUPPORTED_TEMPLATE_T07_ITEM_QUANTITY_SOLD_TIME_RANGE` | 11 | SEMANTICS | Audit store schema & provide verified logic |
| `UNSUPPORTED_TEMPLATE_T10_TOP_N_SELLING_ITEMS_LIST` | 11 | SEMANTICS | Audit store schema & provide verified logic |
| `UNVERIFIED_STORE_REVENUE_SEMANTICS_dev_005` | 7 | SEMANTICS | Audit store schema & provide verified logic |
| `NUMERATOR_ENTITY_UNMATCHED` | 7 | ENTITY | Audit store schema & provide verified logic |
| `UNVERIFIED_STORE_ORDER_COUNT_SEMANTICS_dev_003` | 6 | SEMANTICS | Audit store schema & provide verified logic |

## 2. Unmatched & Ambiguous Entities (T06 & T13)

A total of 334 T06 queries were audited for exact entity matches.
- Matched exact: 1
- Ambiguous / Multi-match: 0
- Unmatched / Missing Catalog: 303
