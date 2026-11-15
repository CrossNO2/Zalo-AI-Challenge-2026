# Project: Text-to-SQL Hybrid Pipeline (Deterministic Engine + Qwen Fallback)
# Environment: Local RTX 3050 Laptop GPU (6GB VRAM) | Windows 11

## Architecture
- **Engine-First Hybrid Core**: Deterministic engine (`engine_v5/dm/engine.py`) processes all incoming questions first.
- **Engine Answer Commitment**: Any question with valid engine evidence is committed directly to answers. `code` and `output` are logged as empty strings `""` per BTC FAQ.
- **Bypass Route Veto**: Classifier veto is unconditionally bypassed to prevent Qwen from overturning verified engine answers.
- **Qwen Fallback**: Triggered ONLY when engine abstains, and ONLY when `ALLOW_QWEN_ACCEPT=1`.
- **QLoRA Architecture**: Qwen3.5 with 24 Gated DeltaNet + 8 Full Attention layers. 12 target modules adapting all 248 linear projections. 4-bit base + separate LoRA adapter loaded at runtime via PEFT (no destructive merging).

## Feature Inventory
| # | Feature | Description | Milestone | Source |
|---|---------|-------------|-----------|--------|
| 1 | GPU & Forward Test Harness | Adapt `scratch/forward_test.py` for RTX 3050 (6GB VRAM), install bitsandbytes/peft/trl, introspect Gated DeltaNet | M1 | Survey (Explorer 1) |
| 2 | Gated DeltaNet Target Modules | Identify and verify the exact 12 target modules covering 248 linear projections | M1 | Survey (Explorer 1) |
| 3 | Engine Abstain Filtering | Filter 1,203 abstain queries from 3,000 train queries; keep 1,797 engine answers untouched | M2 | Survey (Explorer 2) |
| 4 | Stratified Store Holdout Split | Isolate 6 stores (`biz_103`, `biz_104`, `biz_115`, `biz_120`, `biz_128`, `biz_124`) = 710 questions from training | M2 | Survey (Explorer 2) |
| 5 | SQLite Execution-Verified Sandbox | Execute candidate SQL on SQLite read-only connection, match gold answer; zero gold leakage into prompt | M2 | Survey (Explorer 2) |
| 6 | SFT Prompt Formatter | Schema DDL for orders/lines, sample items <=15, sample staff <=5, `enable_thinking=False`, seq <= 384 | M2 | Survey (Explorer 2) |
| 7 | RTX 3050 QLoRA Training | Fine-tune Qwen on RTX 3050 with seq <= 384, bs=1, grad_accum=8, gradient checkpointing ON | M3 | Survey (Explorer 1) |
| 8 | Separate LoRA Adapter Weights | Save adapter weights separately (~30-50MB); do not merge into 4-bit base model | M3 | Survey (Explorer 1, 3) |
| 9 | Holdout Wilson LB >= 0.90 Evaluation | Evaluate Qwen fallback on holdout stores, calculate Wilson LB >= 0.90 with sample n >= 35 (or n >= 100) | M4 | Survey (Explorer 3) |
| 10 | 93 Forensic Zero-Regression Gate | Run `eval_forensic_public.py` on 93 verified forensic questions; guarantee 0 regression | M4 | Survey (Explorer 3) |
| 11 | Docker ENTRYPOINT & CMD Fix | Configure both `ENTRYPOINT` and `CMD` to point to `/code/predict.sh` in Dockerfile | M5 | Survey (Explorer 3) |
| 12 | BTC FAQ Log & Submission Compliance | Ensure `--network none`, `/data:ro`, `/result/submission.jsonl`, engine log `code=""` and `output=""` | M5 | Survey (Explorer 3) |

## Milestones
| # | Name | Scope | Dependencies | Status |
|---|------|-------|-------------|--------|
| M1 | Infrastructure & Forward Test | Adapt forward test script, set up .venv with PEFT/BnB, verify Gated DeltaNet 12 target modules on RTX 3050 | none | DONE |
| M2 | SFT Data Generation & Holdout Split | Extract 1,203 engine abstain questions, split 6 holdout stores, execute-verify candidate SQL on SQLite, format prompt | M1 | DONE |
| M3 | QLoRA Training on RTX 3050 | Run QLoRA training on local GPU (seq <= 384, bs=1, accum=8, checkpointing), save adapter separately | M1, M2 | DONE |
| M4 | Holdout Wilson LB & Zero-Regression Gate | Evaluate holdout with Wilson LB >= 0.90 (n >= 35), test 93 forensic questions with 0 regression | M3 | DONE |
| M5 | Docker Packaging & Offline Validation | Update Dockerfile (ENTRYPOINT/CMD), integrate PEFT adapter in predict_hybrid.py, test offline container run | M4 | IN_PROGRESS |

## Code Layout
- `scratch/forward_test.py`: Forward test script for Gated DeltaNet on local GPU.
- `engine_v5/dm/`: Deterministic engine source code and evidence parsing.
- `engine_v5/reports/normalized/train/`: 30 SQLite store databases (`biz_101.sqlite` .. `biz_130.sqlite`).
- `train/train/`: Original 3,000 questions and answers.
- `qwen_pipeline/`: Hybrid pipeline logic (`predict_hybrid.py`) and prediction scripts.
- `experiments/overnight_autonomous_qlora/`: Training configs, datasets, and adapter checkpoints.
- `Dockerfile.v14`: Container specification.
- `.agents/teamwork/`: Agent coordination metadata, plans, progress, and gate status files.
