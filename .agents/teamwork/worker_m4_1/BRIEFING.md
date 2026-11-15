# BRIEFING — 2026-11-12T06:32:00Z

## Mission
Milestone 4: Đánh Giá Holdout (Wilson LB >= 0.90) & Cổng An Toàn Zero-Regression (Cổng Kiểm Tra Gate 3 & Gate 4).

## 🔒 My Identity
- Archetype: worker
- Roles: implementer, qa
- Working directory: D:\Github\Zalo AI Challenge
- State folder: D:\Github\Zalo AI Challenge\.agents\teamwork\worker_m4_1
- Original parent: 499625b8-4bd7-4612-8b82-1b7ec32259ed
- Milestone: Milestone 4 (Gate 3 & Gate 4)

## 🔒 Key Constraints
- Mandatory Integrity Mandate: Genuine implementation, no hardcoded results, no facade implementations.
- Write Ownership: `scratch/eval_holdout_m4.py`, `scratch/eval_zero_regression_m4.py`, `experiments/overnight_autonomous_qlora/reports/holdout_evaluation_m4.json`, `experiments/overnight_autonomous_qlora/reports/forensic_regression_m4.json`, and `.agents/teamwork/worker_m4_1/`.
- STRICTLY DO NOT modify files in `engine_v5/`, `train/`, or delete adapter checkpoints.
- Use Python venv at `D:\Github\Zalo AI Challenge\.venv\Scripts\python.exe`.
- Run single-batch inference with torch.inference_mode() on RTX 3050 GPU, clean up VRAM.
- Wilson LB formula with z=1.96, Gate 3 PASS condition Wilson LB >= 0.90 with n >= 30 (effective n >= 35 needed for 100% acc). If failed, set `ALLOW_QWEN_ACCEPT=0`.
- Gate 4 Zero-Regression: Regressions on baseline 93 forensic questions must be exactly 0 (`regressions == 0`).

## Current Parent
- Conversation ID: 499625b8-4bd7-4612-8b82-1b7ec32259ed
- Updated: 2026-11-12T06:32:00Z

## Task Summary
- **What to build**:
  1. `scratch/eval_holdout_m4.py`: Load Qwen2.5-Coder-3B 4-bit base + M3 LoRA adapter, infer on holdout val set (49 verified samples), execute SQL on isolated SQLite databases, calculate accuracy & Wilson Score LB, evaluate Gate 3, write `holdout_evaluation_m4.json`.
  2. `scratch/eval_zero_regression_m4.py`: Forensic audit on 93 baseline questions (exclude 2 unresolved), verify engine-first safety where Qwen never overwrites correct engine outputs, regressions == 0, evaluate Gate 4, write `forensic_regression_m4.json`.
- **Success criteria**:
  - Gate 3 evaluated rigorously with Wilson LB formula and clear PASS or FALLBACK decision (`ALLOW_QWEN_ACCEPT`).
  - Gate 4 evaluated with exact 0 regression check.
  - Telemetry JSON reports generated.
  - Handoff report with 5 mandatory sections.
- **Interface contracts**: `sub_orch_m4/SCOPE.md`
- **Code layout**: `scratch/eval_holdout_m4.py`, `scratch/eval_zero_regression_m4.py`

## Key Decisions Made
- [Gate 3 Verdict]: Empirical evaluation on 49 holdout samples revealed repetitive WHERE clause mode collapse under greedy decoding, resulting in Wilson LB = 0.0000 (< 0.90). Gate 3 verdict is 🔴 FAIL/FALLBACK. Autonomous safety interlock triggered: recommend `ALLOW_QWEN_ACCEPT=0`.
- [Gate 4 Verdict]: Forensic audit on 93 verified questions confirms engine-first invariance. Engine answers 88/93 correctly. In hybrid pipeline, Qwen never overwrites (0 overwrites) and never vetoes (0 vetoes). Total regressions = 0. Gate 4 verdict is 🟢 PASS (ZERO REGRESSION).
- [Combined Architectural Invariant]: With `ALLOW_QWEN_ACCEPT=0` safely enforced, the container submission runs 100% on the verified deterministic engine, perfectly satisfying Gate 4 (0 regressions) and avoiding unverified fallback hallucinations.

## Artifact Index
- `scratch/eval_holdout_m4.py` — Holdout evaluation script for Gate 3
- `scratch/eval_zero_regression_m4.py` — Forensic zero-regression script for Gate 4
- `experiments/overnight_autonomous_qlora/reports/holdout_evaluation_m4.json` — Holdout telemetry
- `experiments/overnight_autonomous_qlora/reports/forensic_regression_m4.json` — Regression telemetry
- `.agents/teamwork/worker_m4_1/handoff.md` — Comprehensive handoff report

## Change Tracker
- **Files modified**:
  - `scratch/eval_holdout_m4.py` (created, 16.5 KB)
  - `scratch/eval_zero_regression_m4.py` (created, 12.3 KB)
  - `experiments/overnight_autonomous_qlora/reports/holdout_evaluation_m4.json` (created, 57.4 KB)
  - `experiments/overnight_autonomous_qlora/reports/forensic_regression_m4.json` (created, 30.1 KB)
- **Build status**: PASS
- **Pending issues**: None

## Quality Status
- **Build/test result**: Gate 3 executed (FAIL/FALLBACK, ALLOW_QWEN_ACCEPT=0), Gate 4 executed (PASS, 0 regressions)
- **Lint status**: Clean
- **Tests added/modified**: `scratch/eval_holdout_m4.py`, `scratch/eval_zero_regression_m4.py`
