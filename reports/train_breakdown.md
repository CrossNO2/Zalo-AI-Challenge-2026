# Train breakdown — route x answer type

`contribution_PA` = (correct - wrong_value - wrong_format) / n_total_questions.

| route | type | n | correct | wrong_value | wrong_format | precision | wilson_lo95 | EV | contribution_PA |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| REVENUE | percent | 126 | 0 | 126 | 0 | 0.0000 | 0.0000 | -1.000 | -0.042 |
| PERCENT | percent | 125 | 0 | 4 | 121 | 0.0000 | 0.0000 | -1.000 | -0.042 |
| REVENUE | list | 49 | 0 | 49 | 0 | 0.0000 | 0.0000 | -1.000 | -0.016 |
| REVENUE | number | 557 | 261 | 296 | 0 | 0.4686 | 0.4275 | -0.063 | -0.012 |
| REVENUE | boolean | 23 | 0 | 23 | 0 | 0.0000 | 0.0000 | -1.000 | -0.008 |
| REVENUE | date | 19 | 0 | 19 | 0 | 0.0000 | 0.0000 | -1.000 | -0.006 |
| REVENUE | unanswerable | 15 | 0 | 15 | 0 | 0.0000 | 0.0000 | -1.000 | -0.005 |
| ORDER_COUNT | percent | 14 | 0 | 14 | 0 | 0.0000 | 0.0000 | -1.000 | -0.005 |
| ITEM_QTY | percent | 13 | 0 | 13 | 0 | 0.0000 | 0.0000 | -1.000 | -0.004 |
| ORDER_COUNT | string | 12 | 0 | 12 | 0 | 0.0000 | 0.0000 | -1.000 | -0.004 |
| REVENUE | string | 9 | 0 | 9 | 0 | 0.0000 | 0.0000 | -1.000 | -0.003 |
| ORDERS_ABOVE | number | 22 | 7 | 15 | 0 | 0.3182 | 0.1636 | -0.364 | -0.003 |
| ORDER_COUNT | unanswerable | 6 | 0 | 6 | 0 | 0.0000 | 0.0000 | -1.000 | -0.002 |
| DAYS_ABOVE | number | 17 | 6 | 11 | 0 | 0.3529 | 0.1731 | -0.294 | -0.002 |
| ITEM_QTY | list | 2 | 0 | 2 | 0 | 0.0000 | 0.0000 | -1.000 | -0.001 |
| ITEM_REVENUE | unanswerable | 1 | 0 | 1 | 0 | 0.0000 | 0.0000 | -1.000 | -0.000 |
| ITEM_QTY | unanswerable | 1 | 0 | 1 | 0 | 0.0000 | 0.0000 | -1.000 | -0.000 |
| CANCEL_COUNT | unanswerable | 1 | 0 | 1 | 0 | 0.0000 | 0.0000 | -1.000 | -0.000 |
| USED_PHONE_QTY | number | 1 | 0 | 1 | 0 | 0.0000 | 0.0000 | -1.000 | -0.000 |
| ITEM_REVENUE | number | 37 | 23 | 14 | 0 | 0.6216 | 0.4610 | 0.243 | 0.003 |
| ITEM_QTY | number | 124 | 75 | 49 | 0 | 0.6048 | 0.5169 | 0.210 | 0.009 |
| AOV | number | 110 | 71 | 39 | 0 | 0.6455 | 0.5525 | 0.291 | 0.011 |
| ORDER_COUNT | number | 181 | 107 | 74 | 0 | 0.5912 | 0.5184 | 0.182 | 0.011 |
| CANCEL_COUNT | number | 100 | 82 | 18 | 0 | 0.8200 | 0.7333 | 0.640 | 0.021 |
| PEAK_DAY | date | 106 | 88 | 18 | 0 | 0.8302 | 0.7475 | 0.660 | 0.023 |
