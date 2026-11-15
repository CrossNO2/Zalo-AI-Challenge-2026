# DataMate 2026 — final solution

## Model declaration

- **Qwen3.5-4B**, 4.2B parameters, 4-bit NF4 at inference.
- Weights baked into the image at `/models/Qwen3.5-4B`.
- No other model is used. Total inference parameters < 15B.
- Qwen is used **prompting-only** (no fine-tune) as a SQL planner fallback.

## Pipeline

1. `prepare.py` parses every business's CSV/XLSX/SQLite with the structural
   archetype profiler and writes normalized SQLite (`orders`, `lines`) plus a
   schema card.
2. `predict_hybrid.py` asks the deterministic engine first.
   - The engine answers revenue, order counts, cancellations, peak day,
     thresholds, item revenue/quantity, staff, trade-in, warranty, AOV and
     cancellation-rate percent.
3. If the engine abstains, Qwen3.5-4B receives the schema card + question and
   emits `{"sql": ..., "type": ...}`. The SQL is executed read-only.
4. If both fail, the answer is `abstain`.
5. Per-question logs go to `/result/logs/per_question.jsonl`; summary to
   `/result/logs/summary.json`.

## Runtime

```bash
docker build -f qwen_pipeline/Dockerfile -t datamate .
docker run --gpus all --network none \
  -v /path/to/split:/data:ro -v /path/to/result:/result datamate
```

- `/data` is read-only; all writes go to `/result`.
- `predict.sh` prepares normalized stores in `/result/normalized`, runs the
  hybrid pipeline and writes `/result/submission.jsonl`.
- `QWEN_MAX_QUESTIONS` (default 5) caps Qwen fallbacks; 0 disables Qwen.
- Deterministic: `do_sample=False`, fixed inputs, no time-based decisions.
  Two independent runs produced byte-identical `submission.jsonl` in local
  testing.

## Local verification (RTX 3050, 6 GB)

- Full 1,000 public questions, engine-only: **13.8 s**, 579 engine answers,
  421 abstain.
- With Qwen fallback (2 questions): **~33 s**, 579 engine + 1 Qwen, 420 abstain.
- Two runs: identical SHA-256.

## Known limitations

- List/Top-N precision is ~17% on train, so list questions are not answered by
  the deterministic engine; Qwen may still attempt them.
- Some pharmacies/repair shops have weak normalized item coverage.
- 2 of 16 cancellation-rate percent answers on public are known to be wrong;
  they remain in the deterministic subset.
- `q_b2bbe9c1e9fc` uses 243 (logic: accent variants are different SKUs,
  cancelled orders excluded), not the unverified manual 246.

## Files

- `engine_v5/dm/` — deterministic engine.
- `qwen_pipeline/` — prepare, hybrid predict, Dockerfile.
- `submissions/candidates/DAY7_CANDIDATE.jsonl` — public candidate used for
  offline scoring experiments (not part of private runtime).

## Day C update

- Qwen is called and logged, but **its answers are gated off**:
  calibration on 50 train abstain questions gave 4 agreeing answers, 0 correct
  (`reports/qwen_calibration_dayA.json`), so no threshold reaches 95% precision.
  `ALLOW_QWEN_ACCEPT` defaults to 0.
- Growth parser now handles explicit comparison periods at the end of the
  sentence and month-to-date spans; train precision improved 29.6% -> 71.4%,
  still below 95%, so `GROWTH_ANSWERS_ENABLED = False`.
- Used-phone regex encoding bug fixed; audit back to 88/95.
- Final Day C image: `datamate-dayc-safe:latest`, full 1,000 run in ~129 s,
  reproducible.

## Model role (v4 candidates)

Qwen3.5-4B (4-bit NF4, 4.2B parameters) is used as an intent classifier/verifier:

- It classifies each question into a route enum.
- v4a uses it as a soft veto on PERCENT / PEAK_DAY / CANCEL_COUNT.
- v4b additionally requires `model_route == ORDER_COUNT` for the ORDER_COUNT
  agree group.
- Per-question logs contain `model_route` and `model_decision`
  (`accept` / `veto` / `n.a.`).
- If the model is unavailable, v3.1-safe remains the fallback.
