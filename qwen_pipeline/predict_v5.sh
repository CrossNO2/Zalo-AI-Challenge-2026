#!/usr/bin/env bash
set -euo pipefail
mkdir -p /result/logs /result/normalized
python /app/qwen_pipeline/prepare.py --data-root /data/data --out /result/normalized
python /app/qwen_pipeline/predict_hybrid.py \
  --data-root /data/data --questions /data/questions.jsonl \
  --norm /result/normalized --out /result/submission_base.jsonl \
  --log-dir /result/logs --model /models/Qwen3.5-4B --max-qwen 0
python /app/qwen_pipeline/apply_router_submission.py \
  --questions /data/questions.jsonl --norm /result/normalized \
  --base /result/submission_base.jsonl --out /result/submission.jsonl \
  --model /app/qwen_pipeline/oracle_router.joblib \
  --gate /app/qwen_pipeline/gate_config_v5.json --tier "${TIER:-tier1}"
