# Qwen3.5-4B SQL pipeline

Offline, deterministic-enough pipeline for DataMate:

1. `prepare.py` parses each business's CSV/XLSX/SQLite with the schema profiler and
   writes a normalized `store.sqlite` (`orders`, `lines`) plus a schema card.
2. Qwen3.5-4B (4-bit NF4 + QLoRA adapter) reads the schema card and question and
   emits `{"sql": "...", "type": "number|date"}`.
3. `predict.py` executes the SQL read-only, rejects non-SELECT statements, and
   writes `submission.jsonl` plus a per-question log.
4. Any invalid SQL, execution error or empty result becomes `abstain`.

## Architecture

```
data/<business>/  ->  prepare.py  ->  normalized/<business>.sqlite + .schema.json
                                             |
questions.jsonl  ->  Qwen3.5-4B  ->  {"sql","type"}  ->  read-only executor
                                             |
                                      /result/submission.jsonl
                                      /result/logs/*.jsonl
```

The model never sees the gold answer. Training pairs are generated from the
train split by translating the deterministic engine's plan to SQL and by
keeping a pair only when the SQL result equals the gold answer
(`engine_v5/dm/build_sql_sft.py`).

## Local training

```bash
# 1. normalize 30 train stores
python -m dm.normalize

# 2. execution-verified SFT pairs (business-held-out split)
python -m dm.build_sql_sft --out-dir qwen_pipeline/data \
  --holdout-stores biz_112,biz_118,biz_130

# 3. QLoRA (6 GB VRAM profile)
python qwen_pipeline/train_qlora.py \
  --train qwen_pipeline/data/train.jsonl \
  --val qwen_pipeline/data/val.jsonl \
  --out qwen_pipeline/checkpoints/run1 \
  --max-length 1024 --epochs 3 --batch 1 --grad-accum 8 --lr 1e-4

# 4. held-out business evaluation
python qwen_pipeline/evaluate.py \
  --adapter qwen_pipeline/checkpoints/run1/final_adapter \
  --data qwen_pipeline/data/val.jsonl \
  --out qwen_pipeline/out/val_eval.json
```

## Local public inference

```bash
python qwen_pipeline/prepare.py --data-root public_test/public_test/data \
  --out engine_v5/reports/normalized/public

python qwen_pipeline/predict.py \
  --questions public_test/public_test/questions.jsonl \
  --norm engine_v5/reports/normalized/public \
  --out qwen_pipeline/out/public.jsonl
```

## Docker

The image must contain the base model weights and the adapter. Build context is
the repository root:

```bash
docker build -f qwen_pipeline/Dockerfile -t datamate-qwen .
docker run --gpus all --network none \
  -v /path/to/private_test:/data:ro -v /path/to/result:/result datamate-qwen
```

`/data` is read-only; all writes go to `/result`.

## Safety gates

- SQL must start with `SELECT` or `WITH`; DDL/DML and semicolon chains are rejected.
- Database is opened with `mode=ro` and `PRAGMA query_only`.
- Any exception or `NULL` result becomes `abstain`.
- `do_sample=False`, fixed seed, and no wall-clock decisions in the answer path
  make re-runs reproducible.
