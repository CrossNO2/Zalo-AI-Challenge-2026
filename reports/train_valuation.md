# Train valuation and gate — Task 01

**Date:** 2026-11-06
**Source of truth:** Docker output on the 30-store train split.
**No candidate.jsonl was used.**

---

## 1. Command / reproducibility

Train questions and stores are mounted read-only:

```bash
docker run --rm --network none -e QWEN_MAX_QUESTIONS=0 \
  -v train/train:/data:ro \
  -v datamate_train_out:/result \
  datamate-final
```

Output: `eval/run_train_dayc/submission.jsonl` (3,000 rows, 1,671 answered).

Scoring:

```bash
python eval/score_train.py \
  --submission eval/run_train_dayc/submission.jsonl \
  --questions train/train/questions.jsonl \
  --answers train/train/answers.jsonl \
  --norm eval/run_train_dayc/normalized \
  --out-jsonl eval/train_scored_dayc.jsonl \
  --out-summary eval/train_scored_dayc.summary.json --route
```

Per-question verdict fields: `qid, store, gold_type, pred_type, route, archetype,
pred, gold, verdict`.

## 2. Scorer assumptions

- `number`: JSON number, absolute equality (float epsilon `1e-9`); strings with
  thousand separators or units are a format error, not a value error.
- `percent`: JSON number in percent units; values `0..1` are rescaled ×100 only
  for detecting a format error, then still scored wrong_format.
- `date`: `YYYY-MM-DD` or `YYYY-MM`; other parseable date strings are
  wrong_format.
- `string`: case/space/punctuation-insensitive; gold `alias` accepted.
- `list`: same length and order; element alias accepted; numeric elements
  compared numerically.
- `table`: columns must match by name; rows matched order-insensitively by
  first-column value/alias; measure cells numeric.
- `unanswerable`: only `unanswerable` is correct; `abstain` is neutral.
- PA reported on a 1,000-question basis: `(correct - wrong) * 1000 / n`.
  Train n=3,000, so `net 250 → PA 0.0833`.

Known limitation: the scorer does not know BTC's exact tie-break for list/table,
so list/table gains are not admitted; they were already below the gate.

## 3. Before format fix

`eval/train_scored_dayc.summary.json`:

- 1,671 answered
- correct 720, wrong_value 830, **wrong_format 121**, abstain 1,329
- net -231 → **PA −0.077**

Largest negative groups (`reports/train_breakdown.md`):

| route | type | n | precision | contribution |
|---|---|---:|---:|---:|
| REVENUE | percent | 126 | 0% | −0.042 |
| PERCENT | percent | 125 | 0% (121 wrong_format) | −0.042 |
| REVENUE | list | 49 | 0% | −0.016 |
| REVENUE | number | 557 | 46.9% | −0.012 |
| REVENUE | boolean | 23 | 0% | −0.008 |

Root cause of the 121 format errors: the hybrid pipeline emitted every engine
answer as `type=number`, including cancellation percent. Gold type `percent`
therefore scored wrong_format even when the number was right.

## 4. Format fix

`qwen_pipeline/predict_hybrid.py` now maps `PERCENT → type=percent` and validates
numeric values for both number/percent.

After rerun:

- 1,671 answered
- correct **841**, wrong_value 830, **wrong_format 0**
- net +11 → **PA +0.0037**

Delta: **+121 correct, +0.0807 PA** (121 format errors recovered).

## 5. Gate CV (5 folds by store)

Gate key = `route|answer_type`; a group is enabled if on the fit folds
`n ≥ 15` and `wilson_lo95 ≥ threshold`; otherwise those questions abstain.

File: `gate_config.json` (configuration table, no if-else in code).
CV: `reports/gate_cv.md`.

| threshold | mean held-out PA/1000 | std |
|---|---:|---:|
| 0.55 | 0.0492 | 0.0114 |
| **0.60** | **0.0502** | **0.0116** |
| 0.65 | 0.0502 | 0.0116 |
| 0.70 | 0.0312 | 0.0097 |

Selected groups at 0.60:

- `PERCENT|percent` — 125 answered, 96.8% precision, Wilson 0.921
- `CANCEL_COUNT|number` — 100 answered, 82.0%, Wilson 0.733
- `PEAK_DAY|date` — 106 answered, 83.0%, Wilson 0.748

Full-train fit with these 3 groups: 332 answered, 291 correct, 41 wrong,
net +250 → **PA +0.0833** (optimistic; held-out estimate **0.0502 ± 0.0116**).

## 6. Image

- Tag: **`datamate-gated-v1:latest`**
- ID: `faaff24a9f79` (clean image; public reports and training data removed)
- Base: `datamate-dayc` + day-C `dm/` + gate config
- Gate config baked at `/app/qwen_pipeline/gate_config.json`
- Qwen still called but gated off (`ALLOW_QWEN_ACCEPT=0`, `QWEN_MAX_QUESTIONS=5`)

## 7. Public sanity

Full 1,000 public questions, `--network none`, `/data:ro`:

- **60 answered**, 940 abstain
- types: 23 number, 18 percent, 19 date
- two independent runs: byte-identical
  SHA-256 `d7e8fe73de913716c1866c1b9114baa5fb8923f1e78f6dbd7fa34137f195ae6a`
- final clean image reproduces the same hash on a smoke run
- gated train output SHA-256 `3d6e65fdeba682b9936272554e0a5949268f2485edd8ffc640f8f9d0d22b0b1c`

Distribution vs train:

| group | train share of answered | public share of answered |
|---|---:|---:|
| cancel count (number) | 30% | 38% |
| peak day (date) | 32% | 32% |
| cancellation percent | 38% | 30% |

Public answered rate is 6.0% vs 11.1% on train — lower coverage, same three
groups. No group with negative EV is enabled.

Qwen appendix: `reports/qwen_train_probe.md` (6 questions, all hallucinated columns and were rejected).

## 8. Ten-line summary

1. Docker train PA before any fix: **−0.077** (1,671 answered, 121 format errors).
2. Percent type mapping bug fixed; train PA **+0.0037**, wrong_format 0.
3. Gate keeps only `PERCENT|percent`, `CANCEL_COUNT|number`, `PEAK_DAY|date`.
4. Full-train gated: 332 answered, 291 correct, 41 wrong, **PA +0.0833**.
5. 5-fold held-out estimate: **+0.0502 ± 0.0116** at threshold 0.60.
6. Threshold sensitivity: 0.55 = 0.0492, 0.65 = 0.0502, 0.70 = 0.0312.
7. Public gated output: **60 answered / 940 abstain**, three groups only.
8. Two public runs are byte-identical (`D7E8FE73...`).
9. Compliance: public contracts, question-id candidate map, and Portal-derived
   comments removed from the runtime package.
10. Image **`datamate-gated-v1`** (`faaff24a9f79`); no Portal submission.
