# OracleDSL Router — 5-fold store CV

Model: TF-IDF word(1,3)+char_wb(3,5) + engine-route one-hot + question/schema flags,
LogisticRegression (no transformer training). Trained in seconds on CPU.
Artifact: `qwen_pipeline/oracle_router.joblib` (2.1 MB).
Labels: `eval/oracle_dsl.jsonl` (2,960).

## Out-of-fold groups

| intent | tau | n | correct | precision | Wilson lo95 | worst fold | stores | pass |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| REVENUE | 0.70 | 398 | 225 | 56.5% | 0.516 | 8.1% | 29 | no |
| PERCENT | 0.30 | 125 | 121 | 96.8% | 0.921 | 83.3% | 20 | **yes** |
| ORDER_COUNT | 0.55 | 144 | 119 | 82.6% | 0.756 | 52.6% | 24 | no |
| PEAK_DAY | 0.30 | 106 | 88 | 83.0% | 0.747 | 69.6% | 27 | **yes** |
| CANCEL_COUNT | 0.30 | 101 | 82 | 81.2% | 0.725 | 50.0% | 19 | no |
| ITEM_QTY | 0.30 | 120 | 75 | 62.5% | 0.536 | 12.5% | 24 | no |
| AOV | 0.30 | 110 | 71 | 64.5% | 0.553 | 13.6% | 20 | no |
| ITEM_REVENUE | 0.30 | 38 | 23 | 60.5% | 0.447 | 0.0% | 16 | no |
| ORDERS_ABOVE | 0.55 | 21 | 7 | 33.3% | 0.172 | 0.0% | 10 | no |
| DAYS_ABOVE | 0.30 | 15 | 4 | 26.7% | 0.109 | 0.0% | 7 | no |

## Interpretation

- The router successfully recovers the two strongest existing groups:
  PERCENT (96.8%) and PEAK_DAY (83.0%).
- ORDER_COUNT reaches 82.6% precision but one store-fold is only 52.6%, so it
  fails the worst-fold rule. CANCEL_COUNT has 81.2% precision but a 50% worst
  fold.
- REVENUE, AOV, ITEM_QTY and ITEM_REVENUE all have at least one fold near 8–14%,
  i.e. store-specific failures — exactly the transfer problem seen on Public.
- No new group passes the required gate (Wilson ≥0.58, worst fold ≥0.55,
  stores ≥6) except the two already in v4b.

## Stop condition

v5 held-out cannot exceed v4b by +0.01 with any new group. Per Task 08B rule,
**stop**: no `datamate-gated-v5`, no `SUBMIT_v5_*`.

Baseline remains **v4b** (96 Public answers, Portal +0.046).

## Artifacts

- `qwen_pipeline/train_oracle_router.py` (code)
- `qwen_pipeline/oracle_router.joblib` (2.1 MB)
- `reports/oracle_router_cv.json`
- `reports/oracle_router_cv.md`
