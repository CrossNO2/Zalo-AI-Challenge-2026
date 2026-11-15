# Train breakdown — route x answer type

`contribution_PA` = (correct - wrong_value - wrong_format) / n_total_questions.

| route | type | n | correct | wrong_value | wrong_format | precision | wilson_lo95 | EV | contribution_PA |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| DAYS_ABOVE | number | 13 | 6 | 7 | 0 | 0.4615 | 0.2321 | -0.077 | -0.000 |
| CANCEL_COUNT | unanswerable | 1 | 0 | 1 | 0 | 0.0000 | 0.0000 | -1.000 | -0.000 |
| USED_PHONE_QTY | number | 1 | 0 | 1 | 0 | 0.0000 | 0.0000 | -1.000 | -0.000 |
| CANCEL_COUNT | number | 100 | 82 | 18 | 0 | 0.8200 | 0.7333 | 0.640 | 0.021 |
| ORDER_COUNT | number | 155 | 118 | 37 | 0 | 0.7613 | 0.6884 | 0.523 | 0.027 |
| PEAK_DAY | date | 109 | 99 | 10 | 0 | 0.9083 | 0.8393 | 0.817 | 0.030 |
| PERCENT | percent | 122 | 117 | 5 | 0 | 0.9590 | 0.9076 | 0.918 | 0.037 |
