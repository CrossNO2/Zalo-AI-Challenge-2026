# Gate v4 — model agreement

v3-safe baseline mean: **0.0502**

| min worst-fold precision | mean | std |
|---|---:|---:|
| 0.6 | 0.0654 | 0.0160 |
| 0.65 | 0.0654 | 0.0160 |
| 0.7 | 0.0502 | 0.0116 |

## Per-fold at 0.60 vs v3-safe

| fold | v3 | v4 | delta |
|---|---:|---:|---:|
| 0 | 0.0570 | 0.0720 | +0.0150 |
| 1 | 0.0490 | 0.0670 | +0.0180 |
| 2 | 0.0530 | 0.0610 | +0.0080 |
| 3 | 0.0290 | 0.0390 | +0.0100 |
| 4 | 0.0630 | 0.0880 | +0.0250 |

## Agree groups passing full-train rule

- `PERCENT|percent|agree` n=76 correct=72 wilson=0.872 stores=17 worst=0.875
- `ORDER_COUNT|number|agree` n=140 correct=108 wilson=0.695 stores=26 worst=0.654

## Public leak check (stop-condition)

Intent classifier was run on all 142 v2 extra Public questions:

- model/engine route agreement: **68 / 142 = 47.9%**
- ORDER_COUNT agreement: **51 / 114**
- REVENUE agreement: **17 / 28**

The v4 candidate would answer the v3-safe 60 plus 51 ORDER_COUNT-agree
questions = 111 answers, with **51 model-dependent (45.9% ≥ 30%)**. However the
agree filter lets through **68 of the 142 v2 extra**, and the stop rule says to
abort if it leaks more than 30. Since all 142 were part of a set that scored
−0.014 and 96 were wrong, this is far above the allowed leak.

**Stop condition triggered: no v4 image, no merge.**
Final baseline remains `datamate-gated-v3-safe`.
