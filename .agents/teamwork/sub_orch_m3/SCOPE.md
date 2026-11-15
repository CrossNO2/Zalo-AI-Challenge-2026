# Scope: Milestone 3 — QLoRA Training on Local RTX 3050 Hardware

## Mission
Train QLoRA adapter directly on local NVIDIA GeForce RTX 3050 Laptop GPU (6.0 GB VRAM) using the execution-verified SFT training dataset (`experiments/overnight_autonomous_qlora/data/train_sft.jsonl`, 142 samples) with strict hardware constraints:
- Base model: Qwen 4-bit NF4 quantized with BitsAndBytes.
- Target modules: 12 Gated DeltaNet target modules verified in M1:
  `["in_proj_qkv", "in_proj_z", "in_proj_b", "in_proj_a", "out_proj", "q_proj", "k_proj", "v_proj", "o_proj", "gate_proj", "up_proj", "down_proj"]`
- Hyperparameters: sequence length <= 384, batch size = 1, gradient accumulation = 8 (effective batch 8), gradient checkpointing ON, optimizer `paged_adamw_8bit`.
- Weight management: Save adapter weights separately (e.g., `experiments/overnight_autonomous_qlora/checkpoints/adapter_m3/`). STRICTLY DO NOT MERGE LoRA weights into base 4-bit model.
- Zero OOM errors during training.

## Authoritative Inputs
- `D:\Github\Zalo AI Challenge\.agents\teamwork\ORIGINAL_REQUEST.md`
- `D:\Github\Zalo AI Challenge\.agents\teamwork\orchestrator_1\PROJECT.md`
- `D:\Github\Zalo AI Challenge\.agents\teamwork\sub_orch_m1\handoff.md` (forward test telemetry & 12 target modules)
- `D:\Github\Zalo AI Challenge\.agents\teamwork\sub_orch_m2\handoff.md` (SFT datasets & token budget)
- Dataset: `experiments/overnight_autonomous_qlora/data/train_sft.jsonl`
- Val dataset: `experiments/overnight_autonomous_qlora/data/holdout_val.jsonl`
- Python venv: `D:\Github\Zalo AI Challenge\.venv\Scripts\python.exe`

## Write Ownership
- Owns exclusively:
  - `scratch/train_qlora_m3.py` (or training scripts)
  - `experiments/overnight_autonomous_qlora/checkpoints/adapter_m3/` (adapter weights, config, tokenizer files)
  - `experiments/overnight_autonomous_qlora/reports/training_report_m3.json`
- MUST NOT write to `engine_v5/` or `train/` or `qwen_pipeline/`.

## Milestones / Iteration Tasks
1. Worker implements training script and executes QLoRA fine-tuning:
   - Configures SFTTrainer / HuggingFace Trainer with PEFT LoRA (rank 16, alpha 32, 12 target modules).
   - Sets seq_len <= 384, per_device_train_batch_size = 1, gradient_accumulation_steps = 8, gradient_checkpointing = True, fp16/bf16 = True.
   - Executes training on local RTX 3050 GPU without CUDA OOM.
   - Saves adapter weights to `experiments/overnight_autonomous_qlora/checkpoints/adapter_m3/`.
   - Verifies adapter files (`adapter_model.safetensors`, `adapter_config.json`, SHA256 checksums).
2. Reviewer 1 & 2: Independently verify training logs, loss convergence, VRAM telemetry, and confirm adapter is saved separately (no base merging).
3. Challenger 1 & 2: Test loading base 4-bit + adapter via PeftModel, perform inference smoke test, verify output format (`{"sql": "...", "type": "..."}`).
4. Forensic Auditor: Verify authentic GPU training execution, check training loss telemetry, confirm adapter weights are genuine and not merged into base model.

## Gate Criteria (Gate 2B)
- [ ] QLoRA training completes on RTX 3050 without OOM.
- [ ] Sequence length <= 384, batch size 1, grad accum 8, checkpointing ON.
- [ ] Adapter weights saved separately (safetensors + config), not merged into base 4-bit.
- [ ] Reviewers, Challengers APPROVE; Auditor reports CLEAN.
