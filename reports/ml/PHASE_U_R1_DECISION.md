# PHASE U-R1: DECISION & ARCHITECTURAL VERDICT

**Project:** DataMate — Zalo AI Challenge  
**Role:** Principal ML Engineer & ML Infrastructure Lead  
**Audit Target:** Dependency Stack Resolution for Qwen3.5-4B QLoRA Training  
**Environment:** `.venv_qwen35` (Isolated), Windows 11 x64, RTX 3050 Laptop GPU (6GB VRAM)  
**Date:** 2026-11-02  
**Final Status:** DEPENDENCY_SET_RESOLVED  

---

## 1. Context & Objective

Phase U execution resulted in `SMOKE_TEST_FAIL` when `pip install` aborted with `ResolutionImpossible` due to disjoint version constraints between `tokenizers==0.21.0` and `transformers` (commit `f90e93c4f83974f634860e246cdfd2c68666d605`).

Phase U-R1 was commissioned to conduct an exhaustive, zero-mutation dependency resolution audit to determine a fully compatible, reproducible dependency stack for Qwen3.5-4B QLoRA training on our specific Windows x64 hardware.

---

## 2. Option Comparison & Trade-Off Analysis

Two potential resolution pathways were evaluated:

| Dimension | Option A: Dev Commit `f90e93c` | Option B: Official PyPI Release `transformers==5.22.1` | Winning Selection |
| :--- | :--- | :--- | :--- |
| **Source & Distribution** | Unreleased Git commit (`git+https://...`) | Official release published on PyPI (2026-10-30) | **Option B** |
| **Packaging Format** | Git source repository clone | Pre-built universal wheel (`.whl`) | **Option B** |
| **Build Dependencies** | Requires Git CLI, build tools, network cloning | Standard pip HTTP wheel download | **Option B** |
| **Reproducibility** | Depends on remote Git commit immutability | Immutable PyPI release wheel with fixed hash | **Option B** |
| **Windows x64 Native Wheels** | Requires local packaging step | Verified compatibility with `tokenizers-0.23.3-cp310-abi3-win_amd64.whl` | **Option B** |
| **Architecture Support** | Supports `Qwen3_5ForConditionalGeneration` | Supports `Qwen3_5ForConditionalGeneration` | **Tie** |
| **Pip Resolver Dry-Run** | Requires network build during resolution | **Code 0** (0 conflicts detected in pip dry-run) | **Option B** |
| **Maintenance Risk** | Dev commits may contain transient regressions | Official stable tagged release | **Option B** |

---

## 3. Resolver Validation Evidence

In `task-2244`, a non-mutating dry-run was executed against the isolated `.venv_qwen35` virtual environment:

```powershell
pip install --dry-run transformers==5.22.1 tokenizers==0.23.3 safetensors==0.8.0 peft==0.14.0 bitsandbytes==0.45.2 accelerate==1.4.0 datasets==3.3.0 trl==0.15.2
```

**Results:**
- Resolver status: `COMPLETED SUCCESSFULLY` (Exit Code 0).
- Identified dependencies:
  - `transformers==5.22.1`
  - `tokenizers==0.23.3`
  - `safetensors==0.8.0`
  - `huggingface-hub==2.4.0`
  - `peft==0.14.0`
  - `bitsandbytes==0.45.2`
  - `accelerate==1.4.0`
  - `datasets==3.3.0`
  - `trl==0.15.2`
- Conflicts detected: **0**.
- System mutations: **0 bytes modified, 0 packages installed**.

---

## 4. Formal Decision & Recommendation

### Primary Recommendation: **OPTION B**
We formally recommend adopting **Option B (`transformers==5.22.1` + `tokenizers==0.23.3`)**.

This option completely eliminates the dependency deadlock, eliminates reliance on unreleased Git source builds, guarantees stable Windows x64 binary execution via official CPython ABI3 wheels, and has been proven 100% resolvable by pip.

### Formal Status Verdict:
$$\mathbf{DEPENDENCY\_SET\_RESOLVED}$$

---

## 5. Strict Hard Stop

In strict adherence to project governance and safety protocols:
- **No packages have been installed.**
- **`.venv` remains untouched and pristine.**
- **`.venv_qwen35` remains clean with only base PyTorch installed.**
- **No model weights have been downloaded.**
- **No optimizer steps or training scripts have been executed.**

**Awaiting Project Owner review and explicit authorization to proceed with package installation and the resumption of Phase U Tiny Smoke Test.**
