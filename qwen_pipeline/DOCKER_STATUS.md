# Docker packaging — status Day 6

## Target

- Base: `pytorch/pytorch:2.8.0-cuda12.8-cudnn9-runtime` (CUDA 12.8 for Blackwell).
- Model: Qwen3.5-4B, 4-bit NF4 at runtime, weights baked at `/models/Qwen3.5-4B`.
- Entrypoint: `/app/qwen_pipeline/predict.sh`.
- Input: `/data` (read-only), output `/result/submission.jsonl`, logs `/result/logs/`.

## Current blocker

Docker CLI 29.7.2 is installed, but the Docker Desktop Linux engine is **not
running** (`npipe:////./pipe/dockerDesktopLinuxEngine` missing). The image has
therefore not been built or tested yet.

Build command once the daemon is up:

```bash
docker build -f qwen_pipeline/Dockerfile -t datamate-qwen .
docker run --gpus all --network none \
  -v <test_dir>:/data:ro -v <result_dir>:/result datamate-qwen
```

## What is still missing before a final image

1. Model weights are not copied into `models/Qwen3.5-4B` yet (HF cache is at
   `experiments/overnight_autonomous_qlora/cache/...`).
2. `predict.sh` currently calls Qwen only. The deterministic engine's 0.091
   candidate logic is not yet wired into the runtime path; a hybrid
   engine-first + Qwen-fallback script is still needed.
3. No full 1,000-question timing run inside the container.
4. Qwen prompting has only been smoke-tested on 2 questions locally.
