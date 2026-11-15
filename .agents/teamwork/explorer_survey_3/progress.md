# Progress — Explorer 3 (Hybrid Pipeline, Regression Gate & Docker Packaging)

Last visited: 2026-11-12T03:57:30Z

## Status
- [x] Initialized DISPATCH.md and BRIEFING.md
- [x] Task 1: Survey `qwen_pipeline/predict_hybrid.py` (Engine-First, fallback condition, `ALLOW_QWEN_ACCEPT=1`, no veto)
- [x] Task 2: Survey 93 forensic questions (location, regression test mechanism, 0 regression guarantee)
- [x] Task 3: Survey Wilson score Lower Bound (LB) formula and calculation implementation (LB >= 0.9 on n >= 30)
- [x] Task 4: Survey Docker packaging (`Dockerfile.v14`, `predict.sh`, ENTRYPOINT/CMD, weights base 4-bit + adapter separate, image size & disk management)
- [x] Task 5: Survey BTC FAQ requirements (`--network none`, `/data:ro`, `/result/submission.jsonl`, engine empty `code` and `output`)
- [x] Synthesize findings and write `handoff.md`
- [x] Send handoff message to orchestrator
