# Scope: Milestone 2 — SFT Data Generation & Store Holdout Split

## Mission
Extract engine abstain questions (1,203 out of 3,000 queries) from `train/train/questions.jsonl`, strictly isolate 6 stratified holdout stores (`biz_103`, `biz_104`, `biz_115`, `biz_120`, `biz_128`, `biz_124` = 710 questions), synthesize and execution-verify candidate SQL on normalized SQLite databases (`engine_v5/reports/normalized/train/*.sqlite`), format SFT JSONL datasets without `<think>` tags, with standard orders/lines DDL, sample items <=15, sample staff <=5, seq <= 384, and strictly zero gold SQL / gold answer leakage into prompt.

## Authoritative Inputs
- `D:\Github\Zalo AI Challenge\.agents\teamwork\ORIGINAL_REQUEST.md`
- `D:\Github\Zalo AI Challenge\.agents\teamwork\orchestrator_1\PROJECT.md`
- `D:\Github\Zalo AI Challenge\.agents\teamwork\explorer_survey_2\handoff.md`
- Engine: `engine_v5/dm/engine.py`
- SQLite databases: `engine_v5/reports/normalized/train/biz_*.sqlite`
- Questions: `train/train/questions.jsonl`, `train/train/answers.jsonl`

## Write Ownership
- Owns exclusively:
  - `scratch/generate_sft_fallback.py` (or data generation scripts)
  - `experiments/overnight_autonomous_qlora/data/` (output JSONL files: `train_sft.jsonl`, `holdout_val.jsonl`)
- MUST NOT touch `engine_v5/dm/engine.py` or `scratch/forward_test.py`.

## Milestones / Iteration Tasks
1. Worker implements data generation script:
   - Evaluates engine on 3,000 queries, filters out all answered queries, isolates the 1,203 abstain queries.
   - Splits dataset by store: 6 holdout stores completely excluded from training set.
   - For train store abstain queries, synthesizes candidate SQL (unit price, item popularity, unaccented variants, revenue) and executes on SQLite read-only connection.
   - Validates that SQL execution output matches Gold answer.
   - Formats messages: System DDL + User Question + Assistant JSON (`{"sql": "...", "type": "..."}`).
   - Ensures `enable_thinking=False` formatting, seq length <= 384.
   - Strictly verifies NO Gold SQL or Gold answer appears in System or User prompt.
2. Reviewer: Inspects data splits, checks store isolation (0 leakage), verifies prompt format and SQL validity.
3. Challenger: Tests random sample of generated SQL on SQLite, checks execution correctness.
4. Auditor: Forensic integrity check (verifies execution verification was genuinely run against SQLite and prompt contains no gold answers).

## Gate Criteria (Gate 2A) — PASSED (Iteration 2)
- [x] SFT training set generated only from engine abstain queries (142 golden execution-verified pairs).
- [x] Holdout of 6 stores (`biz_103`, `biz_104`, `biz_115`, `biz_120`, `biz_128`, `biz_124`) completely isolated (0 overlap, 710 questions).
- [x] Every candidate pair is execution-verified on SQLite (191/191 100% matched).
- [x] Prompt contains no gold SQL or gold answer (0% leakage, max tokens 383 <= 384 on Qwen 9B Tokenizer).
- [x] Reviewer, Challenger APPROVE; Auditor reports CLEAN.

Gate Result: **PASS**
