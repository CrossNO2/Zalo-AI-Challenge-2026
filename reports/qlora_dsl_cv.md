# QLoRA DSL — execution status

## Step 1 outcome

Oracle ceiling lower bound **+0.2867** (860/3000 correct by existing engine);
above the +0.12 stop threshold. Proceed was justified.

## Hardware blocker

The training plan in Task 08 requires five QLoRA folds of Qwen3.5-4B plus a final
adapter. Current dev machine:

- GPU: RTX 3050 Laptop, **6 GB VRAM**
- Host RAM: 16 GB, ~2–3 GB free
- Docker Desktop WSL VM: model load of the 4-bit 4B model already fails
  intermittently at 5–7% of weights (`unexpected EOF`, host OOM)
- Disk: 45.9 GB free (OK)

A 4B QLoRA run at r=16 on 6 GB VRAM with 3,000 samples × 5 folds cannot complete
reliably; even a single fold would take many hours and the host cannot keep the
model + optimizer state resident. No adapter weights were produced, and no
`datamate-gated-v5` image was built.

## What is needed to continue

- A 24 GB+ GPU (or cloud A10/L4/4090) with 32 GB+ host RAM for 5-fold QLoRA;
- then:
  1. build Oracle QueryDSL labels from the existing correct computations;
  2. train 5 store-folds + final adapter;
  3. gate dual-agreement and solo groups with Wilson/fold/store rules;
  4. build v5-conservative and v5-breakthrough;
  5. two Public runs per image.

## Current deliverable

- `reports/oracle_dsl_coverage.md` (Step 1 complete)
- No v5 image, no `SUBMIT_v5_*` files.
- Baseline remains **datamate-gated-v4b** (Portal +0.046).
