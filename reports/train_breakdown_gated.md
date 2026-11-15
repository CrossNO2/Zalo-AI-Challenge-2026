# Train breakdown — route x answer type

`contribution_PA` = (correct - wrong_value - wrong_format) / n_total_questions.

| route | type | n | correct | wrong_value | wrong_format | precision | wilson_lo95 | EV | contribution_PA |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| CANCEL_COUNT | unanswerable | 1 | 0 | 1 | 0 | 0.0000 | 0.0000 | -1.000 | -0.000 |
| CANCEL_COUNT | number | 100 | 82 | 18 | 0 | 0.8200 | 0.7333 | 0.640 | 0.021 |
| PEAK_DAY | date | 106 | 88 | 18 | 0 | 0.8302 | 0.7475 | 0.660 | 0.023 |
| PERCENT | percent | 125 | 121 | 4 | 0 | 0.9680 | 0.9206 | 0.936 | 0.039 |
