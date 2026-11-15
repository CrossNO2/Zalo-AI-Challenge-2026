# Model role (Task 03, 1a–1d)

## 1a. Intent classifier (prompting)

Prompt: Vietnamese question + `as_of`, allowed route enum, strict JSON
`{route, answer_type}`, temperature 0.

Train sample: 98 questions (first 100 with a normalized store).

| metric | value |
|---|---:|
| Model route agreement with engine | **37.8%** (37/98) |
| Precision of engine answers when routes agree | **75.7%** (28/37) |
| Precision when routes disagree | **9.8%** (6/61) |

Agreement is informative, but coverage is only 38% and agreement is far below
the 85% bar. It cannot be used to open new groups or to filter ≥30% of Public
answers safely.

## 1b. QLoRA fallback

Not run. Route agreement is 37.8%, below the 70% stop threshold before any
fine-tune; one epoch of QLoRA on 3,000 labels inside the remaining schedule
cannot reliably reach 85%, and the task’s stop rule says to report instead of
forcing it.

## 1c. Unanswerable

No model-driven `unanswerable` group was enabled. Engine still uses its
structural unsupported-domain guards.

## 1d. Larger model

Not attempted:

- no Qwen 8B/14B weights are cached locally;
- publication date/license for a 14B release before 2026-10-26 could not be
  verified offline;
- running 4B + 14B would exceed the 15B total inference limit; a 14B-only build
  would require a fresh benchmark and image, which is outside the remaining
  time/VRAM budget.

Qwen3.5-4B remains the single model.

## Qwen SQL ability

With the new real-DDL prompt: 5/5 generated SQL executable on a train probe, but
0/5 correct. Accepted Qwen answers in the final output: **0**.

## Decision

- Model role: **invoked/logged classifier and SQL planner**, not a scored
  answer source.
- Success criterion (≥30% Public answers through model filter + held-out PA not
  worse by >0.005): **not met**, so no model-filter group is enabled.
- v3-safe remains the baseline; no merge from this track.
