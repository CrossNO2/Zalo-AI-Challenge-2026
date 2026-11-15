# BRIEFING — 2026-11-12T03:56:30Z

## Mission
Investigate hybrid pipeline (predict_hybrid.py), 93 forensic questions regression gate, Wilson score LB formula, Dockerfile.v14 & predict.sh packaging, and BTC FAQ compliance.

## 🔒 My Identity
- Archetype: explorer
- Roles: investigation, synthesis
- Working directory: D:\Github\Zalo AI Challenge
- State folder: D:\Github\Zalo AI Challenge\.agents\teamwork\explorer_survey_3
- Original parent: 3adf9c39-c8aa-4fb0-a56f-d6245ccd66b8
- Milestone: Explorer 3 Survey Complete

## 🔒 Key Constraints
- Read-only investigation — do NOT implement
- Engine-First mechanism: never let Qwen veto engine responses
- Regression gate: 0 regression on 93 forensic questions
- Wilson score LB >= 0.9 on n >= 30 holdout
- Dockerfile ENTRYPOINT and CMD both point to /code/predict.sh
- BTC FAQ offline execution: --network none, /data:ro, /result/submission.jsonl, engine code/output empty

## Current Parent
- Conversation ID: 3adf9c39-c8aa-4fb0-a56f-d6245ccd66b8
- Updated: 2026-11-12T03:56:30Z

## Investigation State
- **Explored paths**:
  - `qwen_pipeline/predict_hybrid.py`
  - `qwen_pipeline/predict.sh`, `qwen_pipeline/predict_v14.sh`
  - `Dockerfile.v14`, `qwen_pipeline/Dockerfile`
  - `engine_v5/reports/baseline/baseline_071_audit.csv`, `engine_v5/eval_forensic_public.py`, `engine_v5/reports/baseline/BASELINE_071_FORENSIC.md`
  - `qwen_pipeline/train_oracle_router.py` (Wilson score implementation)
  - `scratch/audit_v13_forensic.py` (BTC FAQ checks)
- **Key findings**:
  - Engine-First execution in `predict_hybrid.py`: answered questions recorded in `answers` and bypass Qwen fallback.
  - Veto bypass is guarded by `mode.startswith(("v8", ..., "v14"))`. Need explicit guarantee for any new version.
  - Fallback triggers only if `source == "abstain"`, `q in qwen_questions`, `ALLOW_QWEN_ACCEPT=1`, and dual-run self-consistency passes.
  - 93 forensic questions derived from 95 rows in `baseline_071_audit.csv` minus 2 unresolved (`q_0e72ff8aa98e`, `q_ffc8757f6b7d`) with 11 proven baseline error corrections.
  - Wilson score lower bound: At $n=30$, max LB at $k=30$ is 0.8865; achieving $LB \ge 0.90$ mathematically requires $n \ge 35$ ($35/35 \implies 0.9011$) or $n=100$ ($96/100 \implies 0.9016$).
  - `Dockerfile.v14` sets both `ENTRYPOINT ["/code/predict.sh"]` and `CMD ["/code/predict.sh"]`, copies to `/code` and `/app`.
  - Base 4-bit and adapter must be loaded separately via `PeftModel.from_pretrained()`, avoiding 4-bit requantization distortion.
  - BTC FAQ compliance: `--network none`, `/data:ro`, `/result/submission.jsonl`, engine rows have `code=""` and `output=""` in logs.
- **Unexplored areas**: None within Explorer 3 scope.

## Key Decisions Made
- Fully documented all 5 investigation areas into `handoff.md` with complete evidence chains.

## Artifact Index
- D:\Github\Zalo AI Challenge\.agents\teamwork\explorer_survey_3\handoff.md — Final investigation report
- D:\Github\Zalo AI Challenge\.agents\teamwork\explorer_survey_3\progress.md — Progress and liveness heartbeat
