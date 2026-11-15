# BRIEFING — 2026-11-11T20:57:30Z

## Mission
Investigate SFT data generation, engine abstain logic, execution verification, store-based holdout splitting, and prompt format for Text-to-SQL hybrid pipeline.

## 🔒 My Identity
- Archetype: explorer
- Roles: investigation, synthesis
- Working directory: D:\Github\Zalo AI Challenge
- State folder: D:\Github\Zalo AI Challenge\.agents\teamwork\explorer_survey_2
- Original parent: 3adf9c39-c8aa-4fb0-a56f-d6245ccd66b8
- Milestone: SFT Data Generation & Holdout Splitting Survey

## 🔒 Key Constraints
- Read-only investigation — do NOT implement
- Investigate Deterministic Engine abstain logic in `engine_v5/dm/engine.py`
- Survey 3000-query train dataset & store SQLite DBs
- Verify execution filtering without leaking gold SQL into prompt
- Propose ~6 store holdout split strategy
- Survey prompt template format without think tags

## Current Parent
- Conversation ID: 3adf9c39-c8aa-4fb0-a56f-d6245ccd66b8
- Updated: 2026-11-11T20:49:00Z

## Investigation State
- **Explored paths**: `engine_v5/dm/engine.py`, `engine_v5/dm/build_sql_sft.py`, `qwen_pipeline/predict_hybrid.py`, `scratch/forward_test.py`, `scratch/QWEN_250_BENCHMARK_REPORT.md`, `export_for_training/README.md`, `export_for_training/02_chat_sft_text2sql/manifest.json`, `train/train/questions.jsonl`, `train/train/answers.jsonl`, `engine_v5/reports/normalized/train/*.sqlite`
- **Key findings**:
  1. Engine answers 1,797 (59.9%) with 98.11% accuracy, abstains on 1,203 (40.1%).
  2. 30 stores grouped into 5 domains: Grocery (10), Cafe (5), Construction (6), Pharmacy (6), Restaurant (6).
  3. Execution verification mechanism executes candidate SQL against SQLite read-only and filters by Gold Answer (Gold SQL is strictly never exposed to prompt).
  4. Proposed 6-store stratified holdout: biz_103, biz_104, biz_115, biz_120, biz_128, biz_124 (710 questions, ~23.7%).
  5. Prompt format validated from 4B: orders/lines DDL schema, exact columns, no <think> tags (enable_thinking=False), strict JSON output format.
- **Unexplored areas**: None, full scope surveyed.

## Key Decisions Made
- All 6 survey tasks completed with empirical verification across full 3,000 question dataset.

## Artifact Index
- handoff.md — Comprehensive survey report
- progress.md — Liveness & progress heartbeat
