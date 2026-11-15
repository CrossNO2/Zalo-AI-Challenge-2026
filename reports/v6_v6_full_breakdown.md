# Train breakdown — route x answer type

`contribution_PA` = (correct - wrong_value - wrong_format) / n_total_questions.

| route | type | n | correct | wrong_value | wrong_format | precision | wilson_lo95 | EV | contribution_PA |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| REVENUE | boolean | 23 | 0 | 23 | 0 | 0.0000 | 0.0000 | -1.000 | -0.008 |
| REVENUE | date | 19 | 0 | 19 | 0 | 0.0000 | 0.0000 | -1.000 | -0.006 |
| REVENUE | unanswerable | 7 | 0 | 7 | 0 | 0.0000 | 0.0000 | -1.000 | -0.002 |
| REVENUE | string | 4 | 0 | 4 | 0 | 0.0000 | 0.0000 | -1.000 | -0.001 |
| REVENUE | list | 4 | 0 | 4 | 0 | 0.0000 | 0.0000 | -1.000 | -0.001 |
| ITEM_QTY | list | 2 | 0 | 2 | 0 | 0.0000 | 0.0000 | -1.000 | -0.001 |
| ITEM_REVENUE | unanswerable | 1 | 0 | 1 | 0 | 0.0000 | 0.0000 | -1.000 | -0.000 |
| ITEM_QTY | unanswerable | 1 | 0 | 1 | 0 | 0.0000 | 0.0000 | -1.000 | -0.000 |
| CANCEL_COUNT | unanswerable | 1 | 0 | 1 | 0 | 0.0000 | 0.0000 | -1.000 | -0.000 |
| USED_PHONE_QTY | number | 1 | 0 | 1 | 0 | 0.0000 | 0.0000 | -1.000 | -0.000 |
| ITEM_REVENUE | number | 35 | 23 | 12 | 0 | 0.6571 | 0.4915 | 0.314 | 0.004 |
| AOV | number | 81 | 55 | 26 | 0 | 0.6790 | 0.5712 | 0.358 | 0.010 |
| ITEM_QTY | number | 112 | 74 | 38 | 0 | 0.6607 | 0.5690 | 0.321 | 0.012 |
| CANCEL_COUNT | number | 100 | 82 | 18 | 0 | 0.8200 | 0.7333 | 0.640 | 0.021 |
| REVENUE | number | 492 | 281 | 211 | 0 | 0.5711 | 0.5270 | 0.142 | 0.023 |
| ORDER_COUNT | number | 155 | 118 | 37 | 0 | 0.7613 | 0.6884 | 0.523 | 0.027 |
| PEAK_DAY | date | 109 | 99 | 10 | 0 | 0.9083 | 0.8393 | 0.817 | 0.030 |
| PERCENT | percent | 122 | 117 | 5 | 0 | 0.9590 | 0.9076 | 0.918 | 0.037 |
