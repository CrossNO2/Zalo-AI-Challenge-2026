# Task 03 — v1 vs v2 diff, CV failure, v3-safe

## 1. Diff v1 vs v2 on Public

- v1 answered: 60
- v2 answered: 202
- Old v1 answers changed by v2: **0** (same ids, same type, same answer).
- New v2 answers: **142**.

So the v2 route guards did not alter any v1 answer; the damage came entirely
from the two newly enabled groups.

## 2. Decomposition of the 142 new answers

| group | count |
|---|---:|
| `ORDER_COUNT|number` | **114** |
| `REVENUE|number|period_relative=1,store_has_return=1` | **28** |

By store:

| store | extra | store | extra |
|---|---:|---|---:|
| dev_004 | 22 | dev_008 | 13 |
| dev_005 | 19 | dev_003 | 12 |
| dev_001 | 17 | dev_009 | 10 |
| dev_006 | 9 | dev_010 | 9 |
| dev_011 | 8 | dev_007 | 8 |
| dev_012 | 7 | dev_002 | 6 |
| dev_014 | 2 | | |

## 3. Why CV failed

### (a) Scorer tolerance — not the cause

Train scoring uses exact integers/percent at 1e-9; there is no loose tolerance
to explain 68% → 32%. The same scorer produced 96.8% precision for PERCENT on
both train and Public v1.

### (b) Store structure / `store_has_return` — partly

The 28 REVENUE slice extra answers include growth/comparison and “today”
questions; the store-level flag was too coarse. On Public, `store_has_return`
is true for most stores, so the feature selected a large, heterogeneous slice
rather than a stable revenue subpopulation.

### (c) `ORDER_COUNT` is over-broad — main cause

Manual classification of the 142 extra questions:

| what the question really asks | count |
|---|---:|
| order count | 17 |
| ratio/percent | 19 |
| revenue | 18 |
| customer count | 8 |
| item count | 2 |
| trade-in | 1 |
| other/non-order metrics | 77 |

`ORDER_COUNT` was routed for questions about customers, items, ratios, trade-in,
debt and revenue. Train had 174 such questions with 68.4% precision; Public has
114 extra of this shape at roughly 30% precision.

The engine does exclude cancel/return orders, so this is **not** a
cancel/return counting bug; it is a route-classification bug.

## 4. Gate v3-safe

`gate_config_v3_safe.json` contains exactly the v1 groups:

- `PERCENT|percent`
- `PEAK_DAY|date`
- `CANCEL_COUNT|number`

New gate rules for any future group (recorded in config metadata):

- Wilson lo95 ≥ 0.60;
- worst-fold precision ≥ 0.60;
- group present in ≥ 8 stores;
- n ≥ 15.

`ORDER_COUNT` and the REVENUE feature slice are **off**.

## 5. v3-safe result

- Image `datamate-gated-v3-safe`, ID `242a25411898`.
- Public output: 60 answered / 940 abstain.
- Content is identical to v1 (all 1000 ids/type/answer equal); only JSONL row
  order differs because engine answers are now flushed incrementally.
- SHA-256 of v3-safe full output:
  `6eef7e9391201ecc27e97aefe83625e80f7766a696ae82a778898275ed477b75`
- Two runs: byte-identical.
- Saved submission: `SUBMIT_gated_v3_safe_submission.jsonl`.

## 6. Decision

Baseline for Task 03 is **v1 / v3-safe**, not v2. The v2 feature groups are
disabled. No new group is enabled without the four-part rule above.
