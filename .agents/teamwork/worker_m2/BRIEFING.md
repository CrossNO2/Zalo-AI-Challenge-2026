# BRIEFING — 2026-11-12T04:45:00+07:00

## Mission
Triển khai pipeline sinh dữ liệu SFT (`scratch/generate_sft_fallback.py`) cho Milestone 2, phục vụ fallback model với triết lý Engine-First, execution-verified SQL, 0% data leakage, tách holdout 6 store độc lập.

## 🔒 My Identity
- Archetype: worker
- Roles: implementer, qa, specialist
- Working directory: D:\Github\Zalo AI Challenge
- State folder: D:\Github\Zalo AI Challenge\.agents\teamwork\worker_m2
- Original parent: 03e15a8d-ca6a-43a5-8ac3-c478a1fe324e
- Milestone: Milestone 2 — SFT Data Pipeline

## 🔒 Key Constraints
- Genuine implementation only, no cheating, no hardcoded results.
- Run deterministic engine (`engine_v5/dm/engine.py:answer`) on 3,000 train questions.
- Engine-First: filter abstain queries only (`val is None` or gate/slot reject).
- Strict holdout separation: 6 stores (`biz_103`, `biz_104`, `biz_115`, `biz_120`, `biz_128`, `biz_124`, 710 queries total). 0% overlap with `train_sft.jsonl`.
- Execution verification: Candidate SQLs executed against SQLite DBs (`file:.../normalized/train/{biz_id}.sqlite?mode=ro`, uri=True) and match gold answer.
- Zero data leakage: No gold answers or gold SQL in System/User prompt.
- Token budget: seq length <= 384 tokens, format chat messages compatible with `enable_thinking=False`.

## Current Parent
- Conversation ID: 03e15a8d-ca6a-43a5-8ac3-c478a1fe324e
- Updated: 2026-11-12T04:45:00+07:00

## Task Summary
- **What to build**: `scratch/generate_sft_fallback.py` filtering engine abstains, synthesizing candidate SQL, execution-verifying on SQLite, formatting compact chat messages.
- **Success criteria**: 142 execution-verified SFT samples, 710 holdout questions across 6 stores, 0% overlap, 100% verified queries match gold.
- **Interface contracts**: `train_sft.jsonl`, `holdout_val.jsonl`, `holdout_questions.jsonl`, `sft_data_manifest.json`.

## Key Decisions Made
- Stratified 6 holdout stores (biz_103, biz_104, biz_115, biz_120, biz_124, biz_128 = 710 questions), strictly 0% overlap with train_sft.jsonl.
- Compact DDL prompt: orders/lines tables + top 15 items capped at 250 chars + top 5 staff capped at 100 chars, guaranteeing sequence length <= 384 tokens.
- Candidate generation covers 13 families: unit price, item revenue/qty typos, size ly, top items, MoM/YoY growth %, orders/days above threshold, top staff.

## Artifact Index
- `scratch/generate_sft_fallback.py` — Pipeline script
- `scratch/verify_m2_outputs.py` — Automated verification script
- `experiments/overnight_autonomous_qlora/data/train_sft.jsonl` — 142 execution-verified training pairs
- `experiments/overnight_autonomous_qlora/data/holdout_val.jsonl` — 49 verified validation pairs
- `experiments/overnight_autonomous_qlora/data/holdout_questions.jsonl` — 710 holdout questions (eval benchmark)
- `experiments/overnight_autonomous_qlora/data/sft_data_manifest.json` — Comprehensive metadata & SHA256 hashes
- `handoff.md` — Final handoff report

## Change Tracker
- **Files modified**: `scratch/generate_sft_fallback.py` (new), `scratch/verify_m2_outputs.py` (new)
- **Build status**: PASS (Python 3.12, SQLite 3)
- **Pending issues**: None

## Quality Status
- **Build/test result**: All 5 verification checks PASSED
- **Lint status**: Clean
- **Tests added/modified**: `scratch/verify_m2_outputs.py`
