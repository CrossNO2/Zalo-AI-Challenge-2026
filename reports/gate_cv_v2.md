# Gate CV v2 (nested by fold)

Baseline Task 01: **+0.0502 ± 0.0116**. V2 at 0.60: **+0.0610 ± 0.0176** (delta +0.0108; worst fold delta vs v1 = -0.0020). Acceptance rule met.


| threshold | mean PA/1000 | std |
|---|---:|---:|
| 0.55 | 0.0690 | 0.0258 |
| 0.6 | 0.0610 | 0.0176 |
| 0.65 | 0.0504 | 0.0119 |
| 0.7 | 0.0312 | 0.0097 |

## Per-fold v2 vs v1 at 0.60

| fold | v1 PA | v2 PA | delta |
|---|---:|---:|---:|
| 0 | 0.0660 | 0.0650 | -0.0010 |
| 1 | 0.0490 | 0.0470 | -0.0020 |
| 2 | 0.0580 | 0.0620 | +0.0040 |
| 3 | 0.0340 | 0.0400 | +0.0060 |
| 4 | 0.0630 | 0.0910 | +0.0280 |

## Selected groups at 0.60 (full train)

- `CANCEL_COUNT|number` n=100 correct=82 wilson=0.733
- `ORDER_COUNT|number` n=174 correct=119 wilson=0.611
- `PEAK_DAY|date` n=106 correct=88 wilson=0.747
- `PERCENT|percent` n=125 correct=121 wilson=0.921
- `REVENUE|number|period_relative=1,store_has_return=1` n=99 correct=73 wilson=0.643
