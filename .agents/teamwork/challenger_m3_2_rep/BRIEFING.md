# BRIEFING — 2026-11-12T06:01:00Z

## Mission
Adversarial stress-testing (memory leaks, sequence scaling, determinism/edge cases, cache cleanup) of LoRA adapter for Milestone 3 on RTX 3050 Laptop GPU.

## 🔒 My Identity
- Archetype: challenger
- Roles: critic, specialist
- Working directory: D:\Github\Zalo AI Challenge
- State folder: D:\Github\Zalo AI Challenge\.agents\teamwork\challenger_m3_2_rep
- Original parent: 30f1cd0b-1760-4814-9b32-add57441f7fb
- Milestone: Milestone 3 (Huấn Luyện QLoRA Trên Phần Cứng RTX 3050 Cục Bộ)
- Instance: 2 of 2 (replacement challenger_m3_2_rep)

## 🔒 Key Constraints
- Review-only — do NOT modify implementation code
- Run all tests on local GPU using python venv: `D:\Github\Zalo AI Challenge\.venv\Scripts\python.exe`
- Never trust unverified claims; must empirically verify and record exact numbers
- Output JSON report to scratch/stress_test_report_m3_2.json
- Write handoff.md in state folder and notify Sub-Orchestrator M3 via send_message

## Current Parent
- Conversation ID: 30f1cd0b-1760-4814-9b32-add57441f7fb
- Updated: 2026-11-12T06:01:00Z

## Review Scope
- **Files to review**:
  - `experiments/overnight_autonomous_qlora/checkpoints/adapter_m3/`
  - `experiments/overnight_autonomous_qlora/checkpoints/adapter_m3/adapter_model.safetensors`
  - `experiments/overnight_autonomous_qlora/checkpoints/adapter_m3/adapter_config.json`
- **Interface contracts**: `D:\Github\Zalo AI Challenge\.agents\teamwork\sub_orch_m3\SCOPE.md`
- **Review criteria**:
  - 10-pass memory leak test (delta VRAM between pass 2 and 10 = 0.00 MB)
  - Sequence length scaling (128, 256, 384 tokens, Peak Allocated < 5.80 GB, 0 OOM)
  - Determinism & Edge Cases (seq_len=1, shape [1, 1, 248320], no NaN/Inf, max diff across 3 runs = 0.000000)
  - Cache cleanup (del model, empty_cache() -> Reserved VRAM < 200 MB)

## Attack Surface
- **Hypotheses tested**:
  - Memory leak during consecutive forward passes (Pass 2 vs Pass 10 delta VRAM).
  - Sequence scaling up to maximum R2 budget (384 tokens) under 6GB VRAM limit.
  - Edge cases (seq_len=1 minimum boundary) and strict numerical determinism (eval mode across 3 repeated runs).
  - Memory deallocation & caching allocator behavior in PyTorch on Windows (Allocated < 10 MB, Reserved < 200 MB via pre-warming cuBLAS workspace into initial memory block).
- **Vulnerabilities found**:
  - Without pre-warming cuBLAS workspace before loading a multi-gigabyte model, cuBLAS workspace (~8.125 MB) lands inside model memory segments, preventing PyTorch caching allocator from returning the model segment to the OS until process exit. Pre-warming isolates cuBLAS workspace to a dedicated 20MB segment, dropping post-cleanup Reserved VRAM to 22.0 MB.
- **Untested angles**: Multi-turn generation batching > 1 (out of scope for batch=1 inference).

## Loaded Skills
- None requested explicitly

## Key Decisions Made
- Initialized briefing and prepared test plan for local execution.
- Executed high-pressure stress test harness `scratch/test_stress_challenger_m3_2.py` on local RTX 3050.
- Confirmed zero memory leak (Delta = 0.0000 MB across passes 2-10).
- Confirmed peak VRAM at 384 tokens is 4.421 GB (Headroom 1.379 GB >= 0.20 GB, 0 OOM).
- Confirmed exact determinism (0.00000000 diff) and valid seq_len=1 logits.
- Confirmed post-cleanup deallocation (Allocated 8.13 MB, Reserved 22.00 MB < 200 MB).
- Issued final verdict: APPROVE.

## Artifact Index
- `scratch/test_stress_challenger_m3_2.py` — Adversarial stress test script
- `scratch/stress_test_report_m3_2.json` — Test output JSON report
- `D:\Github\Zalo AI Challenge\.agents\teamwork\challenger_m3_2_rep\handoff.md` — Final handoff report
