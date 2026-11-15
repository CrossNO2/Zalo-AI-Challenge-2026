# FINAL SUBMISSION â€” Day 7

## Candidate

- `submissions/candidates/DAY7_CANDIDATE.jsonl`
- `q_b2bbe9c1e9fc = 243` (engine logic: accent variants not merged, cancels excluded).
- 1,000 rows, 111 answered.
- SHA-256 `66534762216e5cc4e072643c44a592521d6c58d753659a28af6ea09a5f0d9bae`.
- Conservative expected PA ~0.091; if 243 is accepted, 0.093.

## Docker image

- Tag: `datamate-final:latest` / `datamate-daya-safe:latest`
- Underlying: `datamate-daya2` (sha256 `d2858197879a52ab44258125da8df3f2212c11ffc77d0d3d79dd5cb6621e5955`)
- Size: 30.4 GB
- Base: `pytorch/pytorch:2.8.0-cuda12.8-cudnn9-runtime`
- Model: Qwen3.5-4B baked at `/models/Qwen3.5-4B`, 4-bit NF4 at runtime.
- Entrypoint: `/app/qwen_pipeline/predict.sh`.

## Verified runtime

Command:

```bash
docker run --rm --gpus all --network none \
  -v public_test/public_test:/data:ro \
  -v docker_result7:/result \
  datamate-final3
```

Result on the full 1,000 public questions:

- 1,000 submission rows, all 1,000 ids, no missing/extra.
- 579 engine answers, 0 Qwen answers accepted, 421 abstain.
- 560 number + 19 date, no invalid value types.
- Runtime: **67 s** including Qwen model load.
- `/data` mounted read-only; no network.
- Logs: `/result/logs/per_question.jsonl` (5 Qwen attempts logged with raw SQL) and `summary.json`.
- Second independent run produced **byte-identical** `submission.jsonl`:
  SHA-256 `617E5869BBAE8AD464D45E28CD21702235AA8E0B12E51953D44BC0760B794F0F`.
  `|Î”PA| = 0` â‰¤ 0.03.

## Verification of the engine/Qwen role

Qwen is not decorative: 5 questions were routed to Qwen, it generated SQL,
the executor ran it, and the results were rejected by type/result validation.
The raw SQL is in the per-question log.

## Known limitations

- Only 5 Qwen fallbacks per run to stay inside the time budget; 0 accepted on
  the public test because Qwen's SQL/type was unreliable.
- List/Top-N remains weak and is not answered deterministically.
- 2/16 cancellation-rate percent answers on public are known wrong.
- `q_b2bbe9c1e9fc` uses 243 (logic-only), not the manual 246.

## Submission blocker

This environment has no Zalo AI Challenge portal credentials/upload endpoint, so
the image was built and verified locally but not uploaded. The image is tagged
and ready; export with:

```bash
docker save datamate-final:latest -o datamate-final.tar
```

