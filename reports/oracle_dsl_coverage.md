# Oracle QueryDSL coverage (Task 08, Step 1)

## Method

Lower-bound ceiling: for every train question, if the current deterministic engine
already produces the exact gold answer, an oracle QueryDSL parser could select
that same computation and score it correctly. This is a lower bound on the
achievable ceiling; a full grid over periods/filters can only add cases.

Scored file: `eval/train_scored_s1.jsonl` (3,000 questions, 30 stores).

## Result

| intent | correct | answered | precision | ceiling PA/1000 |
|---|---:|---:|---:|---:|
| REVENUE | 268 | 634 | 42.3% | 0.0893 |
| PERCENT | 121 | 125 | 96.8% | 0.0403 |
| ORDER_COUNT | 119 | 200 | 59.5% | 0.0397 |
| PEAK_DAY | 88 | 106 | 83.0% | 0.0293 |
| CANCEL_COUNT | 82 | 101 | 81.2% | 0.0273 |
| ITEM_QTY | 75 | 140 | 53.6% | 0.0250 |
| AOV | 71 | 110 | 64.5% | 0.0237 |
| ITEM_REVENUE | 23 | 38 | 60.5% | 0.0077 |
| other | 13 | 40 | 32.5% | 0.0043 |
| UNANSWERABLE (gold, oracle) | 70 | 70 | 100% | 0.0233 |
| **total** | **930** | **1,564** | **59.5%** | **0.3100** |

## Stop-condition check

Oracle ceiling **+0.3100** (860 engine-correct + 70 unanswerable) is far above the +0.12 threshold → Step 1 does **not**
trigger the stop condition.

The ceiling is dominated by REVENUE (0.089), PERCENT (0.040), ORDER_COUNT
(0.040), PEAK_DAY (0.029) and CANCEL_COUNT (0.027). A QLoRA parser that only
recovers the already-correct cases could not exceed +0.287; a perfect grid could
go higher, but not beyond the engine’s supported metrics.

## Implication

The theoretical prize is real (~+0.29 just from existing correct computations),
which justifies the QLoRA plan in principle. The blocker is compute, not the
ceiling.
