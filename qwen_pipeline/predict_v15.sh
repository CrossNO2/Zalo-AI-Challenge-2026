#!/usr/bin/env bash
set -euo pipefail

# Mandatory Guide §6/§7 offline, deterministic, and runtime environment settings
export ALLOW_QWEN_ACCEPT="${ALLOW_QWEN_ACCEPT:-1}"
export TRANSFORMERS_OFFLINE="1"
export HF_HUB_OFFLINE="1"
export NCCL_P2P_DISABLE="1"
export HF_HOME="/tmp/hf_cache"
export DM_REPORT_DIR="/tmp/dm_reports"
export PYTHONUNBUFFERED="1"
export VETO_MODE="none"
export ORDER_AGREE="0"
export SKIP_QWEN_CHECK="1"
export QWEN_MAX_QUESTIONS="${QWEN_MAX_QUESTIONS:-200}"
export QWEN_AUDIT_K="${QWEN_AUDIT_K:-5}"

mkdir -p /result/logs /result/normalized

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
echo "[PREDICT] ALLOW_QWEN_ACCEPT=$ALLOW_QWEN_ACCEPT"
echo "[PREDICT] TRANSFORMERS_OFFLINE=$TRANSFORMERS_OFFLINE, HF_HUB_OFFLINE=$HF_HUB_OFFLINE"

# Auto-detect code base directory (/code or /app)
if [ -d "/code/qwen_pipeline" ]; then
  CODE_BASE="/code"
else
  CODE_BASE="/app"
fi

# Auto-detect base model path (/code/models/Qwen3.5-4B, fallback /models/Qwen3.5-4B)
if [ -d "/code/models/Qwen3.5-4B" ]; then
  MODEL_PATH="/code/models/Qwen3.5-4B"
elif [ -d "$CODE_BASE/models/Qwen3.5-4B" ]; then
  MODEL_PATH="$CODE_BASE/models/Qwen3.5-4B"
else
  MODEL_PATH="/models/Qwen3.5-4B"
fi

# Auto-detect adapter_real_4b (/code/models/adapter_real_4b, fallback /code/adapter_real_4b)
if [ -d "/code/models/adapter_real_4b" ]; then
  ADAPTER_PATH="/code/models/adapter_real_4b"
elif [ -d "$CODE_BASE/models/adapter_real_4b" ]; then
  ADAPTER_PATH="$CODE_BASE/models/adapter_real_4b"
elif [ -d "/code/adapter_real_4b" ]; then
  ADAPTER_PATH="/code/adapter_real_4b"
else
  ADAPTER_PATH="$CODE_BASE/adapter_real_4b"
fi

# Auto-detect rulebook path
if [ -f "/data/rulebook.md" ]; then
  RULEBOOK_PATH="/data/rulebook.md"
elif [ -f "$DATA_ROOT/../rulebook.md" ]; then
  RULEBOOK_PATH="$DATA_ROOT/../rulebook.md"
else
  RULEBOOK_PATH="$CODE_BASE/qwen_pipeline/train_rulebook.md"
fi

# 1. Prepare normalized SQLite databases
python "$CODE_BASE/qwen_pipeline/prepare.py" \
  --data-root "$DATA_ROOT" \
  --out /result/normalized

# 2. Primary submission in max_pa mode (writes & flushes /result/submission.jsonl and /result/logs/logs.jsonl incrementally)
python "$CODE_BASE/qwen_pipeline/predict_hybrid.py" \
  --data-root "$DATA_ROOT" \
  --questions "$QUESTIONS_FILE" \
  --norm /result/normalized \
  --out /result/submission.jsonl \
  --log-dir /result/logs \
  --model "$MODEL_PATH" \
  --adapter "$ADAPTER_PATH" \
  --rulebook "$RULEBOOK_PATH" \
  --gate-config "$CODE_BASE/qwen_pipeline/gate_config_loso.json" \
  --mode v16_max_pa \
  --qwen-samples "${QWEN_SAMPLES:-1}" \
  --qwen-temp "${QWEN_TEMP:-0.0}" \
  --qwen-seed "${QWEN_SEED:-42}" \
  --qwen-timeout "${QWEN_TIMEOUT:-25}" \
  --max-new-tokens "${QWEN_MAX_NEW_TOKENS:-180}" \
  --max-qwen "${QWEN_MAX_QUESTIONS:-200}" \
  --qwen-audit-k "${QWEN_AUDIT_K:-5}"

echo "[PREDICT] Finished successfully. Output written to /result/submission.jsonl"
