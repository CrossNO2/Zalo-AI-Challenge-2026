# Qwen v2 — Track B

**Date:** 2026-11-06
**Model:** Qwen3.5-4B, 4-bit NF4, prompting only, two samples.

## B1. Prompt now uses the real schema

`predict_hybrid.py` builds the prompt from the actual SQLite file:

- `PRAGMA table_info` DDL for `orders` and `lines`;
- 3 sample rows per table;
- distinct real values of `status`;
- payment/channel values when present;
- schema card (date range, counts, item/staff samples);
- every SQL runs `EXPLAIN QUERY PLAN` before execution, so unknown tables/columns
  are rejected before a result can be used.

Before: Qwen hallucinated columns (`o.business`, `order_status`, `biz_id`,
`range`). After: on a 5-question train probe, **5/5 generated SQL was executable**
against the real DB.

## B2. Verifier / solver status

Probe set: 5 train questions, 2 samples each.

| qid | Qwen values | engine | gold | verdict |
|---|---|---|---|---|
| q_001883280e83 | 397,470,800 / 13,646,627,700 | abstain | 89,526,400 | wrong |
| q_00195e1e4049 | null / 0 | abstain | 2,954,200 | wrong |
| q_006c26c65d50 | 2325 / null | 2325 | 2345 | wrong |
| q_0088f7a0afc5 | null / 47 | 77 | 77 | wrong |
| q_008f69128180 | null / 1.0 | abstain | 1.21 | wrong |

- Agreement with engine: 1/5 (q_006c), and that agreed value is wrong.
- Accuracy: **0/5**.
- Accepted Qwen answers: **0**.

Therefore the verifier group `REVENUE|number|agree` was **not enabled** (no
evidence it reaches the 95% precision bar or the gate). The solver remains
self-consistency-only and gated off (`ALLOW_QWEN_ACCEPT=0`).

Number of final answers with a Qwen output accepted: **0**. Qwen is still
invoked and logged on the abstain path; the model is a real participant but not
a source of scored answers.

## B3. 14B benchmark — not executed

Stop condition applies:

- no 14B weights are cached locally; downloading/validating a 14B release and
  confirming its publication date before 2026-10-26 is not possible inside the
  remaining disk/time budget;
- using Qwen3.5-4B and a 14B model together would exceed the 15B total
  inference-parameter limit; a 14B-only run would need a full re-benchmark and
  another Docker image;
- therefore the 14B comparison is reported as **not run**, not as a negative
  result.

## B1/B2 impact on the submission

Qwen did not change the gated output: the final image has `ALLOW_QWEN_ACCEPT=0`,
and all scored answers come from the deterministic gate. Qwen's DDL fix is
retained for Task 03.
