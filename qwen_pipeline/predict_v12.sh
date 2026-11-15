#!/usr/bin/env bash
set -euo pipefail

mkdir -p /result/logs /result/normalized

# 1. Prepare normalized SQLite databases
python /app/qwen_pipeline/prepare.py \
  --data-root /data/data \
  --out /result/normalized

# 2. Predict full v12 submission
python /app/qwen_pipeline/predict_hybrid.py \
  --data-root /data/data \
  --questions /data/questions.jsonl \
  --norm /result/normalized \
  --out /result/SUBMIT_v12_full.jsonl \
  --log-dir /result/logs \
  --model /models/Qwen3.5-4B \
  --mode v12_full \
  --max-qwen "${QWEN_MAX_QUESTIONS:-5}"

# 3. Predict safe v12 submission
python /app/qwen_pipeline/predict_hybrid.py \
  --data-root /data/data \
  --questions /data/questions.jsonl \
  --norm /result/normalized \
  --out /result/SUBMIT_v12_safe.jsonl \
  --log-dir /result/logs \
  --model /models/Qwen3.5-4B \
  --mode v12_safe \
  --max-qwen "${QWEN_MAX_QUESTIONS:-5}"

# 4. Default submission (full)
cp /result/SUBMIT_v12_full.jsonl /result/submission.jsonl
