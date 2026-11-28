#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "$SCRIPT_DIR/.." && pwd)"

export HF_HUB_OFFLINE=1
export TRANSFORMERS_OFFLINE=1
export PYTHONUNBUFFERED=1
export DM_REPORT_DIR="${DM_REPORT_DIR:-/tmp/dm_reports}"
export NORM_TRAIN_DIR="${NORM_TRAIN_DIR:-/tmp/dm_norm_train}"

echo "[TRAIN] 1. Normalizing official training stores into $NORM_TRAIN_DIR..."
python "$REPO_ROOT/qwen_pipeline/prepare.py" \
  --data-root "$SCRIPT_DIR/data/official_train/data" \
  --out "$NORM_TRAIN_DIR"

echo "[TRAIN] 2. Generating execution-verified SFT fallback data (0% store overlap)..."
python "$SCRIPT_DIR/data_generation/generate_sft_fallback.py"

echo "[TRAIN] 3. Fine-tuning QLoRA adapter_real_4b on Qwen3.5-4B..."
python "$SCRIPT_DIR/src/train_qlora_real_4b.py"

echo "[TRAIN] 4. Evaluating holdout accuracy on unseen stores..."
python "$SCRIPT_DIR/src/eval_holdout_real_4b.py"

echo "[TRAIN] Pipeline complete."
