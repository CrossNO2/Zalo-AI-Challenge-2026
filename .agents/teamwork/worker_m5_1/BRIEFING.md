# BRIEFING — 2026-11-12T07:06:00Z

## Mission
Đóng gói Docker Container v15, kiểm thử offline runner chuẩn BTC, xuất deliverables nộp bài (datamate_gated_v15.tar, SUBMIT_v15_full.jsonl, SUBMISSION_README.md).

## 🔒 My Identity
- Archetype: implementer
- Roles: implementer, qa
- Working directory: D:\Github\Zalo AI Challenge
- State folder: D:\Github\Zalo AI Challenge\.agents\teamwork\worker_m5_1
- Original parent: ba4325a7-9f86-49d4-80b8-fda9b99cc6bd
- Milestone: Milestone 5 (Docker Packaging, Offline Validation & Submission Deliverables)

## 🔒 Key Constraints
- ALLOW_QWEN_ACCEPT=0 (100% Zero-Regression, Hội đồng Gate 3 & Gate 4 nghiệm thu).
- TRANSFORMERS_OFFLINE=1, HF_HUB_OFFLINE=1 (100% offline runtime, no network).
- PEFT LoRA adapter loaded at runtime onto 4-bit base model (no direct merge into 4-bit weights).
- ENTRYPOINT ["/code/predict.sh"] AND CMD ["/code/predict.sh"] in Dockerfile.v15, with RUN chmod +x /code/predict.sh.
- Engine answered questions must log empty code ("") and output ("") per BTC FAQ.
- Docker run command: `docker run --rm --gpus all --network none -v "<DATA>:/data:ro" -v "<RESULT>:/result" datamate-gated:v15`
- Generate checksums (MD5, SHA256) for datamate_gated_v15.tar and SUBMIT_v15_full.jsonl.
- DO NOT CHEAT: Genuine implementations only, maintain real state.

## Current Parent
- Conversation ID: ba4325a7-9f86-49d4-80b8-fda9b99cc6bd
- Updated: 2026-11-12T07:06:00Z

## Task Summary
- **What to build**: Dockerfile.v15, predict.sh, datamate-gated:v15 image, offline container run, datamate_gated_v15.tar, SUBMIT_v15_full.jsonl, SUBMISSION_README.md.
- **Success criteria**: Docker build succeeds, offline container run completes with 1,000 predictions in /result/submission.jsonl, logs format compliant, deliverables generated with hashes.
- **Interface contracts**: `D:\Github\Zalo AI Challenge\.agents\teamwork\sub_orch_m5\SCOPE.md`

## Key Decisions Made
- Updated Dockerfile.v15 and Dockerfile with ENTRYPOINT ["/code/predict.sh"] AND CMD ["/code/predict.sh"], plus RUN chmod +x /code/predict.sh to eliminate "predict.sh not found" error on all test runners.
- Updated .dockerignore to un-ignore experiments/overnight_autonomous_qlora/checkpoints/adapter_m3 so PEFT LoRA adapter weights are cleanly baked into /code/adapter_m3 (and /app/adapter_m3).
- Updated qwen_pipeline/predict_hybrid.py to support --adapter, attach LoRA via PeftModel at runtime onto 4-bit base without destructive merging, and added v15 to bypass veto filter.
- Verified engine answers log code="" and output="" in per_question.jsonl per BTC FAQ.
- Created qwen_pipeline/predict_v15.sh and qwen_pipeline/predict.sh with mandatory ALLOW_QWEN_ACCEPT=0, TRANSFORMERS_OFFLINE=1, HF_HUB_OFFLINE=1, and LF line endings.
- Successfully built datamate-gated:v15 image in 20.9s.
- Launched offline container run verification with --network none, /data:ro, and --gpus all.

## Artifact Index
- Dockerfile.v15 — Dockerfile with dual ENTRYPOINT/CMD and adapter_m3
- Dockerfile — Synchronized root Dockerfile
- qwen_pipeline/predict_v15.sh — Startup script with ALLOW_QWEN_ACCEPT=0 and offline flags
- qwen_pipeline/predict.sh — Synchronized root startup script
- qwen_pipeline/predict_hybrid.py — Hybrid inference script with PEFT adapter loading and v15 veto bypass

## Change Tracker
- **Files modified**: Dockerfile.v15, Dockerfile, .dockerignore, qwen_pipeline/predict_hybrid.py, qwen_pipeline/predict_v15.sh, qwen_pipeline/predict.sh
- **Build status**: PASS (datamate-gated:v15 built successfully)
- **Pending issues**: Offline container validation run in progress, tar export & hash generation pending

## Quality Status
- **Build/test result**: Not run yet
- **Lint status**: N/A
- **Tests added/modified**: N/A

## Loaded Skills
None specified.
