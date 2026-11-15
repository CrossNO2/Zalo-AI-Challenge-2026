# PUBLIC E2E FAILURE & ABSTENTION ANALYSIS

**Total Questions Abstained:** 967 / 1,000

## 1. Top Abstention & Blockage Reasons

| Abstention Reason | Count | Category | Mitigation Strategy |
| :--- | :--- | :--- | :--- |
| `ENTITY_UNSUPPORTED_CATALOG: NO_CATALOG` | 211 | ENTITY | Audit store schema & provide verified logic |
| `UNSUPPORTED_TEMPLATE_T25_AMBIGUOUS_OR_UNCLASSIFIED` | 143 | SEMANTICS | Audit store schema & provide verified logic |
| `SLOT_GATE_REJECT_CUSTOMER` | 119 | SLOT_GATE | Audit store schema & provide verified logic |
| `ENTITY_UNMATCHED: ENTITY_NOT_FOUND` | 76 | ENTITY | Audit store schema & provide verified logic |
| `TIME_WINDOW_UNRESOLVED` | 56 | SEMANTICS | Audit store schema & provide verified logic |
| `SLOT_GATE_REJECT_STAFF` | 36 | SLOT_GATE | Audit store schema & provide verified logic |
| `NUMERATOR_ENTITY_UNSUPPORTED_CATALOG` | 32 | ENTITY | Audit store schema & provide verified logic |
| `UNSUPPORTED_TEMPLATE_T05_ORDER_CANCELLATION_RATE` | 19 | SEMANTICS | Audit store schema & provide verified logic |
| `SLOT_GATE_REJECT_PAYMENT_CREDIT` | 17 | SLOT_GATE | Audit store schema & provide verified logic |
| `UNSUPPORTED_TEMPLATE_T11_TOP_1_SELLING_ITEM_STRING` | 17 | SEMANTICS | Audit store schema & provide verified logic |
| `UNVERIFIED_STORE_REVENUE_SEMANTICS_dev_005` | 16 | SEMANTICS | Audit store schema & provide verified logic |
| `UNVERIFIED_STORE_REVENUE_SEMANTICS_dev_003` | 14 | SEMANTICS | Audit store schema & provide verified logic |
| `UNVERIFIED_STORE_REVENUE_SEMANTICS_dev_001` | 14 | SEMANTICS | Audit store schema & provide verified logic |
| `GROWTH_PERIOD_UNRESOLVED` | 12 | SEMANTICS | Audit store schema & provide verified logic |
| `UNSUPPORTED_TEMPLATE_T08_ITEM_UNIT_PRICE_LOOKUP` | 12 | SEMANTICS | Audit store schema & provide verified logic |
| `UNVERIFIED_STORE_ORDER_COUNT_SEMANTICS_dev_004` | 12 | SEMANTICS | Audit store schema & provide verified logic |
| `UNSUPPORTED_TEMPLATE_T04_CANCELLED_ORDER_COUNT` | 12 | SEMANTICS | Audit store schema & provide verified logic |
| `UNSUPPORTED_TEMPLATE_T07_ITEM_QUANTITY_SOLD_TIME_RANGE` | 11 | SEMANTICS | Audit store schema & provide verified logic |
| `UNSUPPORTED_TEMPLATE_T10_TOP_N_SELLING_ITEMS_LIST` | 11 | SEMANTICS | Audit store schema & provide verified logic |
| `UNVERIFIED_STORE_REVENUE_SEMANTICS_dev_004` | 11 | SEMANTICS | Audit store schema & provide verified logic |

## 2. Unmatched & Ambiguous Entities (T06 & T13)

A total of 334 T06 queries were audited for exact entity matches.
- Matched exact: 1
- Ambiguous / Multi-match: 0
- Unmatched / Missing Catalog: 287
