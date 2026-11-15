# DATAMATE V2.0 — SLM PREFLIGHT & TRAINING STRATEGY DECISION

**Timestamp:** 2026-11-02T22:29:44.455922  
**Target Model:** `Qwen/Qwen3.5-4B`  
**Local Checkpoint:** `models\qwen35_4b_q8\Qwen3.5-4B-Q8_0.gguf` (4,482,403,488 bytes)  
**Execution Environment:** NVIDIA GeForce RTX 3050 Laptop GPU (6,144 MiB VRAM), Windows 11  

---

## 1. Hardware & Resource Audit (Phase J & K)
- **VRAM Total:** 6,144 MiB (Free at preflight: > 6,000 MiB)
- **System Memory:** 16 GB RAM
- **Local Model Format:** 8-bit quantized GGUF (`Qwen3.5-4B-Q8_0.gguf`), highly optimized for local sub-second inference via `llama.cpp` (sm_86 cuBLAS backend).
- **HuggingFace Raw Checkpoint:** Not present locally; raw weights download prohibited by Master Constraint ("No model downloads").

---

## 2. Training Strategy Decision Gate (Phase I & L)

### Decision: `SLM_FINETUNING_SKIPPED` (Documented Fallback Activated)

**Technical Rationale:**
1. **Preservation of Golden Checkpoint:** The repository already possesses the verified `Qwen3.5-4B-Q8_0.gguf` checkpoint, which achieved sub-second latency and high semantic fidelity in the Phase Q8 benchmark.
2. **Strict Prohibition on Downloads:** Downloading raw HuggingFace fp16 safetensors weights (~8-9 GB) is strictly prohibited by project constraints.
3. **Hardware Risk Mitigation:** On a 6GB Laptop GPU, full backpropagation across multi-turn context poses severe Out-Of-Memory (OOM) risks during full dataset sweeps.
4. **Deterministic Architecture Superiority:** As proven in Phase 0 and Phase 1A, the primary source of score improvement (from PA -0.008 to +0.030) stems from **correct canonical data modeling, summary row isolation, and deterministic SQL compilation**, rather than speculative text generation.

---

## 3. Deployment Posture
- Inference Engine: `llama_cpp_b12032` with GPU offload using `Qwen3.5-4B-Q8_0.gguf`.
- Semantic Compiler: Deterministic StructuredQueryPlan compiler with strict schema allowlists and validated SQL parameterization.
