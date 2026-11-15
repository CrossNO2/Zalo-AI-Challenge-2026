# order_count variants

| definition | train answered | correct | precision |
|---|---:|---:|---:|
| current engine (order status, distinct order) | 174 | 119 | 68.4% |
| Public v2 ORDER_COUNT answers | 114 | — | ~32% (Portal overall) |
| strict keyword guard + model agree | 140 | 108 | 77.1% |

## Findings

- Train engine already uses distinct `order_id` and excludes cancel/return.
- The failure is not counting duplicates; it is **which questions** are routed
  to ORDER_COUNT.
- Manual Public sample: only 17/142 v2 extra answers are true order-count
  questions; 19 are ratios, 18 revenue, 8 customer, 2 item, 1 trade-in.
- After tightening the guard, Public still has 112 ORDER_COUNT candidates.
- Model agreement selects 51/114 Public candidates; after the keyword guard v4b
  answers 37 new ORDER_COUNT questions.

## Decision

ORDER_COUNT alone remains off. v4b exposes it only with:
- strict question guard, and
- model_route == ORDER_COUNT (agreement).

Portal will decide whether that subset transfers.
