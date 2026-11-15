# C1 — Runtime compliance

## Logs

`/result/logs/per_question.jsonl` contains one record per question:

```json
{"id":"...","source":"engine|qwen|abstain","route":"...","type":"number|percent|date|abstain","answer":...,"elapsed_s":...}
```

`/result/logs/summary.json` contains n, engine, qwen, abstain, elapsed.

## Incremental submission

`predict_hybrid.py` opens `/result/submission.jsonl` in append mode for each
answered question and closes it immediately. Engine answers are written during
the engine pass, before Qwen starts; abstain rows are written in the final pass.
A kill therefore leaves only complete lines.

Kill test:

- Command: full 3,000-train prediction, `docker kill` after 30 s.
- Result: **104 partial lines, 0 bad JSON, all with `id`**.
- No truncation or partial line.

## Read-only /data

All Docker runs used `-v <split>:/data:ro`. Writes go only to `/result`
(submission, logs, normalized stores). No write to `/data` appeared.

## Model declaration

The image contains Qwen3.5-4B at `/models/Qwen3.5-4B`, 4-bit NF4, total 4.2B
parameters (under the 15B limit). Model role, prompt and gate are documented in
`README_FINAL.md` and `reports/model_role.md`.

## Reproducibility

Two runs of `datamate-gated-v3-safe` on the full Public set produced the same
SHA-256 `6eef7e9391201ecc27e97aefe83625e80f7766a696ae82a778898275ed477b75`.
