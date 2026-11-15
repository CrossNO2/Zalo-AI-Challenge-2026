# Train breakdown — route x answer type

`contribution_PA` = (correct - wrong_value - wrong_format) / n_total_questions.

| route | type | n | correct | wrong_value | wrong_format | precision | wilson_lo95 | EV | contribution_PA |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| REVENUE | boolean | 21 | 0 | 21 | 0 | 0.0000 | 0.0000 | -1.000 | -0.007 |
| REVENUE | unanswerable | 7 | 0 | 7 | 0 | 0.0000 | 0.0000 | -1.000 | -0.002 |
| REVENUE | string | 4 | 0 | 4 | 0 | 0.0000 | 0.0000 | -1.000 | -0.001 |
| REVENUE | list | 4 | 0 | 4 | 0 | 0.0000 | 0.0000 | -1.000 | -0.001 |
| ITEM_QTY | list | 2 | 0 | 2 | 0 | 0.0000 | 0.0000 | -1.000 | -0.001 |
| REVENUE | date | 2 | 0 | 2 | 0 | 0.0000 | 0.0000 | -1.000 | -0.001 |
| ITEM_REVENUE | unanswerable | 1 | 0 | 1 | 0 | 0.0000 | 0.0000 | -1.000 | -0.000 |
| ITEM_QTY | unanswerable | 1 | 0 | 1 | 0 | 0.0000 | 0.0000 | -1.000 | -0.000 |
| CANCEL_COUNT | unanswerable | 1 | 0 | 1 | 0 | 0.0000 | 0.0000 | -1.000 | -0.000 |
| USED_PHONE_QTY | number | 1 | 0 | 1 | 0 | 0.0000 | 0.0000 | -1.000 | -0.000 |
| ITEM_REVENUE | number | 35 | 23 | 12 | 0 | 0.6571 | 0.4915 | 0.314 | 0.004 |
| AOV | number | 88 | 56 | 32 | 0 | 0.6364 | 0.5321 | 0.273 | 0.008 |
| ITEM_QTY | number | 112 | 74 | 38 | 0 | 0.6607 | 0.5690 | 0.321 | 0.012 |
| CANCEL_COUNT | number | 100 | 95 | 5 | 0 | 0.9500 | 0.8882 | 0.900 | 0.030 |
| REVENUE | number | 492 | 294 | 198 | 0 | 0.5976 | 0.5536 | 0.195 | 0.032 |
| ORDER_COUNT | number | 155 | 129 | 26 | 0 | 0.8323 | 0.7656 | 0.665 | 0.034 |
| PEAK_DAY | date | 121 | 112 | 9 | 0 | 0.9256 | 0.8647 | 0.851 | 0.034 |
| PERCENT | percent | 129 | 125 | 4 | 0 | 0.9690 | 0.9230 | 0.938 | 0.040 |
