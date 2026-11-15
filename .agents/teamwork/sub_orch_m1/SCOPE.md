# Scope: Milestone 1 — Infrastructure & Forward Test

## Mission
Adapt `scratch/forward_test.py` for RTX 3050 Laptop GPU (6GB VRAM), install required libraries (`bitsandbytes`, `peft`, `trl`) in `.venv`, execute forward test successfully, and verify Gated DeltaNet 12 `target_modules`:
`["in_proj_qkv", "in_proj_z", "in_proj_b", "in_proj_a", "out_proj", "q_proj", "k_proj", "v_proj", "o_proj", "gate_proj", "up_proj", "down_proj"]`
Ensure 0 OOM and pass Gate 1.

## Authoritative Inputs
- `D:\Github\Zalo AI Challenge\.agents\teamwork\ORIGINAL_REQUEST.md`
- `D:\Github\Zalo AI Challenge\.agents\teamwork\orchestrator_1\PROJECT.md`
- `D:\Github\Zalo AI Challenge\.agents\teamwork\explorer_survey_1\handoff.md`
- Script: `scratch/forward_test.py`
- Python venv: `D:\Github\Zalo AI Challenge\.venv\Scripts\python.exe`

## Write Ownership
- Owns exclusively: `scratch/forward_test.py`, `scratch/test_forward_local.py`, any scratch test scripts for M1.
- MUST NOT write to `engine_v5/` or `train/` or `qwen_pipeline/`.

## Milestones / Iteration Tasks
1. Worker implements local forward test adaptation:
   - Removes Colab T4 hardcoded constraints (`is_t4 and total_vram_gb >= 14.0`).
   - Sets RTX 3050 bounds: physical VRAM 6,144 MiB, checks VRAM allocation for 4-bit forward pass.
   - Installs `bitsandbytes`, `peft`, `trl` in `D:\Github\Zalo AI Challenge\.venv` if needed.
   - Runs forward pass cleanly without OOM.
   - Verifies all 12 Gated DeltaNet target modules.
2. Reviewer: Inspects code, runs verification command, ensures Gate 1 passes.
3. Challenger: Stress-tests memory allocations on RTX 3050, verifies no memory leak.
4. Auditor: Forensic integrity check (ensures forward test actually executes on CUDA without mocked/hardcoded module names).

## Gate Criteria (Gate 1) — STATUS: DONE ✅
- [x] Script forward test executes on RTX 3050 without OOM (Peak Allocated: 4.43 GB < 5.8 GB, Headroom: 1.41 GB).
- [x] Outputs full list of 12 Gated DeltaNet target modules:
  `["in_proj_qkv", "in_proj_z", "in_proj_b", "in_proj_a", "out_proj", "q_proj", "k_proj", "v_proj", "o_proj", "gate_proj", "up_proj", "down_proj"]`.
- [x] Reviewer 1 & 2 APPROVE; Challenger 1 & 2 APPROVE; Auditor reports CLEAN (0 integrity violations).
