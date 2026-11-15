#!/usr/bin/env bash
set -euo pipefail

export VETO_MODE="none"
export ORDER_AGREE="0"
export SKIP_QWEN_CHECK="1"
export QWEN_MAX_QUESTIONS="0"

mkdir -p /result/logs /result/normalized /result/logs/safe

# 1. Prepare normalized SQLite databases
python /app/qwen_pipeline/prepare.py \
  --data-root /data/data \
  --out /result/normalized

# 2. Predict safe v13 submission
python /app/qwen_pipeline/predict_hybrid.py \
  --data-root /data/data \
  --questions /data/questions.jsonl \
  --norm /result/normalized \
  --out /result/SUBMIT_v13_safe.jsonl \
  --log-dir /result/logs/safe \
  --model /models/Qwen3.5-4B \
  --mode v13_safe \
  --max-qwen "${QWEN_MAX_QUESTIONS:-0}"

# 3. Predict full v13 submission (Default)
python /app/qwen_pipeline/predict_hybrid.py \
  --data-root /data/data \
  --questions /data/questions.jsonl \
  --norm /result/normalized \
  --out /result/SUBMIT_v13_full.jsonl \
  --log-dir /result/logs \
  --model /models/Qwen3.5-4B \
  --mode v13_full \
  --max-qwen "${QWEN_MAX_QUESTIONS:-0}"

# 4. Default submission (full)
cp /result/SUBMIT_v13_full.jsonl /result/submission.jsonl
