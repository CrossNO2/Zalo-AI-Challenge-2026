# Opportunity map — Task 06

Train 3,000; Public 1,000. Precision is from ungated train scoring after the
v3.1 guards. Potential = `Public_count × (2 × 0.7 × p − 1)` (0.7 discount).

| family | train | train % | Public | status | answered(train) | precision(train) | difficulty | potential |
|---|---:|---:|---:|---|---:|---:|---|---:|
| revenue | 893 | 29.8% | 281 | abstain/route partial | 561 | 44.9% | L | −104.3 |
| date_period | 807 | 26.9% | 159 | partial (PEAK/date) | 387 | 63.8% | M | −16.9 |
| order_count | 290 | 9.7% | 106 | route ON, gate OFF | 255 | 75.7% | S | +6.3 |
| growth_pct | 218 | 7.3% | 72 | disabled | 0 | — | M | 0 |
| aov | 166 | 5.5% | 47 | route ON, gate OFF | 110 | 64.5% | S | −4.5 |
| top_customer | 148 | 4.9% | 89 | wrong route | 48 | 0.0% | L | −89.0 |
| peak_daytime | 129 | 4.3% | 19 | ON | 112 | 79.5% | S | +2.1 |
| debt | 111 | 3.7% | 41 | abstain | 0 | — | L | 0 |
| other | 102 | 3.4% | 135 | mixed | 21 | 38.1% | — | −63.0 |
| topn_list | 87 | 2.9% | 32 | abstain/wrong order | 0 | 12.9%* | M | 0 |
| inventory | 32 | 1.1% | 6 | abstain | 0 | — | L | 0 |
| profit | 17 | 0.6% | 13 | abstain | 0 | — | L | 0 |

## Conclusions

- **Only order_count looks positive on train** (+6.3). But it is exactly the
  group that failed Public in v2: 114 ORDER_COUNT answers, overall v2 extra
  precision ≈32%. Train precision 75.7% did not transfer.
- Revenue is the largest Public family (281) but train precision 44.9%; enabling
  it is strongly negative.
- date_period includes unsupported date/order queries; 63.8% train but a −16.9
  potential.
- top_customer has 0% train precision (0/48) — never enable.
- growth is disabled; 71.4% train, below gate.
- topn_list/inventory/profit/debt have no admitted implementation.

## Sprint 1 decision

No family passes the gate with transferable evidence. The only train-positive
family (order_count) has direct Public evidence against it and cannot be
admitted. Sprint 1 therefore adds no answers; v3.1-safe remains the candidate.
