#!/usr/bin/env bash
set -euo pipefail

# Mandatory Gate 3 & Gate 4 safety and offline constraints
export ALLOW_QWEN_ACCEPT="0"
export TRANSFORMERS_OFFLINE="1"
export HF_HUB_OFFLINE="1"
export VETO_MODE="none"
export ORDER_AGREE="0"
export SKIP_QWEN_CHECK="1"
export QWEN_MAX_QUESTIONS="0"

mkdir -p /result/logs /result/normalized /result/logs/safe

# Auto-detect data root directory (/data/data or /data)
if [ -d "/data/data" ]; then
  DATA_ROOT="/data/data"
else
  DATA_ROOT="/data"
fi

# Auto-detect questions file
if [ -f "/data/questions.jsonl" ]; then
  QUESTIONS_FILE="/data/questions.jsonl"
elif [ -f "/data/questions.csv" ]; then
  QUESTIONS_FILE="/data/questions.csv"
else
  QUESTIONS_FILE=$(find /data -maxdepth 2 -name "questions.jsonl" -o -name "questions.csv" 2>/dev/null | head -n 1 || echo "/data/questions.jsonl")
fi

echo "[PREDICT] DATA_ROOT=$DATA_ROOT"
echo "[PREDICT] QUESTIONS_FILE=$QUESTIONS_FILE"
echo "[PREDICT] ALLOW_QWEN_ACCEPT=$ALLOW_QWEN_ACCEPT (Zero-Regression Safety Guard)"
echo "[PREDICT] TRANSFORMERS_OFFLINE=$TRANSFORMERS_OFFLINE, HF_HUB_OFFLINE=$HF_HUB_OFFLINE"

# Auto-detect code base directory (/code or /app)
if [ -d "/code/qwen_pipeline" ]; then
  CODE_BASE="/code"
else
  CODE_BASE="/app"
fi

ADAPTER_PATH="$CODE_BASE/adapter_m3"
if [ ! -d "$ADAPTER_PATH" ] && [ -d "/app/adapter_m3" ]; then
  ADAPTER_PATH="/app/adapter_m3"
fi

# 1. Prepare normalized SQLite databases
python "$CODE_BASE/qwen_pipeline/prepare.py" \
  --data-root "$DATA_ROOT" \
  --out /result/normalized

# 2. Predict safe v15 submission
python "$CODE_BASE/qwen_pipeline/predict_hybrid.py" \
  --data-root "$DATA_ROOT" \
  --questions "$QUESTIONS_FILE" \
  --norm /result/normalized \
  --out /result/SUBMIT_v15_safe.jsonl \
  --log-dir /result/logs/safe \
  --model /models/Qwen3.5-4B \
  --adapter "$ADAPTER_PATH" \
  --mode v15_safe \
  --max-qwen "${QWEN_MAX_QUESTIONS:-0}"

# 3. Predict full v15 submission (Default)
python "$CODE_BASE/qwen_pipeline/predict_hybrid.py" \
  --data-root "$DATA_ROOT" \
  --questions "$QUESTIONS_FILE" \
  --norm /result/normalized \
  --out /result/SUBMIT_v15_full.jsonl \
  --log-dir /result/logs \
  --model /models/Qwen3.5-4B \
  --adapter "$ADAPTER_PATH" \
  --mode v15_full \
  --max-qwen "${QWEN_MAX_QUESTIONS:-0}"

# 4. Default submission (full)
cp /result/SUBMIT_v15_full.jsonl /result/submission.jsonl
echo "[PREDICT] Finished successfully. Output written to /result/submission.jsonl"
