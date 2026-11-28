# Training Code — Team `[ITIS]Mythos` (`itismythos`)

This directory contains the reproducible data generation, QLoRA fine-tuning, and holdout evaluation pipeline for the **Zalo AI Challenge 2026 (DataMate)** SQL fallback adapter (`adapter_real_4b`).

> **Note:** The primary deterministic engine (`engine_v5/dm/`) is rule-based and requires **no gradient training**. Only the Text-to-SQL fallback model (`Qwen/Qwen3.5-4B` + `adapter_real_4b`) uses QLoRA fine-tuning.

## 1. Model & Hardware Declaration
- **Base Model:** `Qwen/Qwen3.5-4B` ([Hugging Face](https://huggingface.co/Qwen/Qwen3.5-4B))
- **Revision:** `851bf6e806efd8d0a36b00ddf55e13ccb7b8cd0a`
- **Release Date:** `2026-03-02` (strictly before `2026-10-26`)
- **License:** Apache-2.0
- **Parameter Count:** `4.660B` base + `32.465M` LoRA (`r=16, alpha=32`) = **`4.692B` total** (`<= 15B` limit)
- **Training Hardware:** `NVIDIA GeForce RTX 3050 6GB Laptop GPU` (4-bit NF4 QLoRA, `max_length=384`, `enable_thinking=False`)
- **Training Runtime:** `890.52s` (`54` steps, `3` epochs, `grad_accum=8`, `lr=2e-4` cosine), peak allocated VRAM `4.32 GB`, final train loss `0.1413`

## 2. Dataset & Leakage Compliance
- **Official Training Data Only:** `3,000` questions across `30` stores (`/code/training_code/data/official_train`). Zero external datasets or public-test data were used.
- **Strict Store-Level Holdout Split (0% store overlap):**
  - `24` train stores (`2,290` questions) -> `142` execution-verified SFT fallback samples (`data/train_sft.jsonl`)
  - `6` unseen holdout stores (`biz_103, biz_104, biz_115, biz_120, biz_124, biz_128`, `710` questions) -> `49` holdout SFT validation samples (`data/holdout_val.jsonl`, `data/holdout_questions.jsonl`)
- **Manifest & Checksums:** See [`data_manifest.json`](data_manifest.json).

## 3. Holdout Evaluation (`adapter_real_4b`)
- **Parsed:** `49 / 49` (`100%`)
- **Executed (read-only SQLite):** `49 / 49` (`100%`)
- **Exact Match Accuracy:** **`43 / 49` (`87.76%`)**, Wilson 95% lower bound `0.7576`

## 4. Reproducible Commands
```bash
# Install pinned dependencies
pip install -r /code/training_code/requirements.txt

# Run full offline pipeline (normalize -> SFT data gen -> QLoRA train -> holdout eval)
bash /code/training_code/train.sh
```

Individual steps:
```bash
python /code/training_code/data_generation/generate_sft_fallback.py
python /code/training_code/src/train_qlora_real_4b.py
python /code/training_code/src/eval_holdout_real_4b.py
```
