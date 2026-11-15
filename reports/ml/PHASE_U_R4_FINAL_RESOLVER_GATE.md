# PHASE U-R4: FINAL CORE LOCK RESOLVER GATE

**Project:** DataMate — Zalo AI Challenge  
**Role:** Principal ML Infrastructure Engineer  
**Hardware & OS:** NVIDIA GeForce RTX 3050 Laptop GPU (6GB VRAM, sm_86), Intel Core i5-13450HX, 16GB RAM, Windows 11 x64, Python 3.12.10  
**Target Model:** Qwen3.5-4B (`Qwen3_5ForConditionalGeneration`)  
**Date:** 2026-11-02  
**Final Gate Verdict:** FINAL_CORE_LOCK_VERIFIED  

---

## 1. Executive Summary

Phase U-R4 serves as the formal gatekeeper prior to package installation. It rigorously validates that the entire 10-package **Minimal Core Dependency Lock** resolves simultaneously on a single command without dependency conflicts, broken requirements, or unintended CPU-only fallbacks.

A live, unified `pip install --dry-run` was executed against `.venv_qwen35` encompassing the full stack:
- `torch==2.6.0+cu124`
- `torchvision==0.21.0+cu124`
- `torchaudio==2.6.0+cu124`
- `transformers==5.22.1`
- `tokenizers==0.23.3`
- `huggingface-hub==2.4.0`
- `peft==0.21.2`
- `bitsandbytes==0.45.2`
- `accelerate==1.4.0`
- `safetensors==0.8.0`

**Result:** The unified dry-run completed with **Exit Code 0, 0 conflicts, and 100% binary wheel alignment for Windows x64 and CUDA 12.4**. The environment before and after the dry-run remains completely identical (0 packages installed, 0 mutations).

---

## 2. Full-Stack Resolver Gate Results

### 2.1 Executed Command
```powershell
pip install --dry-run `
  --extra-index-url https://download.pytorch.org/whl/cu124 `
  torch==2.6.0+cu124 `
  torchvision==0.21.0+cu124 `
  torchaudio==2.6.0+cu124 `
  transformers==5.22.1 `
  tokenizers==0.23.3 `
  huggingface-hub==2.4.0 `
  peft==0.21.2 `
  bitsandbytes==0.45.2 `
  accelerate==1.4.0 `
  safetensors==0.8.0
```

### 2.2 Wheel Selection & Binary Target Verification
The resolver selected the following exact wheel artifacts:

| Package | Selected Wheel Artifact | Target Platform / ABI | CUDA Support |
| :--- | :--- | :--- | :--- |
| `torch` | `torch-2.6.0+cu124-cp312-cp312-win_amd64.whl` | Windows x64, CPython 3.12 | CUDA 12.4 (sm_86) |
| `torchvision` | `torchvision-0.21.0+cu124-cp312-cp312-win_amd64.whl` | Windows x64, CPython 3.12 | CUDA 12.4 |
| `torchaudio` | `torchaudio-2.6.0+cu124-cp312-cp312-win_amd64.whl` | Windows x64, CPython 3.12 | CUDA 12.4 |
| `transformers` | `transformers-5.22.1-py3-none-any.whl` | Universal Python 3 | N/A (Python engine) |
| `tokenizers` | `tokenizers-0.23.3-cp310-abi3-win_amd64.whl` | Windows x64, CPython ABI3 | CPU engine |
| `huggingface-hub` | `huggingface_hub-2.4.0-py3-none-any.whl` | Universal Python 3 | N/A |
| `peft` | `peft-0.21.2-py3-none-any.whl` | Universal Python 3 | LoRA on CUDA tensors |
| `bitsandbytes` | `bitsandbytes-0.45.2-py3-none-win_amd64.whl` | Windows x64 Universal | Pre-compiled sm_86 CUDA 12 |
| `accelerate` | `accelerate-1.4.0-py3-none-any.whl` | Universal Python 3 | Device map & dispatch |
| `safetensors` | `safetensors-0.8.0-cp310-abi3-win_amd64.whl` | Windows x64, CPython ABI3 | Zero-copy deserializer |

- **CPU-Only Replacement Audit:** **ZERO** CPU-only packages were selected. The explicit `+cu124` local version tag strictly prevented fallback to generic PyPI CPU wheels.
- **Transitive Dependencies Added by Resolver:**
  `PyYAML==6.0.3`, `Pygments==2.21.0`, `annotated-doc==0.0.5`, `anyio==4.16.0`, `click==8.5.0`, `colorama==0.4.6`, `h11==0.16.0`, `hf-xet==1.8.0`, `httpcore2==2.16.0`, `httpx2==2.16.0`, `idna==3.20`, `markdown-it-py==4.2.0`, `mdurl==0.1.2`, `packaging==26.3`, `psutil==7.2.2`, `regex==2026.9.29`, `rich==15.0.0`, `shellingham==1.5.4`, `tqdm==4.70.1`, `truststore==0.10.5`, `typer==0.27.3`.
  All transitive dependencies are standard pure-Python or pre-compiled Windows x64 wheels.

---

## 3. Environment State Verification

- **Virtual Environment:** `D:\Github\Zalo AI Challenge\.venv_qwen35`
- **Python Version:** `3.12.10`
- **Pip Version:** `25.0.1`
- **Installed Packages Pre-Dry-Run:** 15 base packages (`torch==2.5.1+cu124`, `numpy==2.5.4`, etc.).
- **Installed Packages Post-Dry-Run:** 15 base packages (Identical).
- **Environment Delta:** **0 packages installed, 0 packages removed, 0 bytes mutated**.
- Full snapshot persisted in `PHASE_U_R4_ENVIRONMENT_SNAPSHOT.json`.

---

## 4. VRAM Guard Audit Summary

The static audit of `scripts/tiny_smoke_test_qlora.py` (documented in `PHASE_U_R4_VRAM_GUARD_AUDIT.md`) identified important findings:
1. **Metric Gap:** The script tracks only `max_memory_allocated()`, missing `max_memory_reserved()`. PyTorch caching fragmentation could cause a crash if reserved memory hits 6GB while allocated is under 5000 MB.
2. **Missing Pre-Flight Check:** Ambient VRAM (consumed by Windows WDDM, Discord, browser) is not asserted before loading weights.
3. **No Automatic Cleanup:** No `try...finally` block exists to call `gc.collect()` and `torch.cuda.empty_cache()` if an error occurs.
4. **False Security of 5000 MB:** The 5000 MB limit is an essential safety ceiling, but **cannot be considered an absolute guarantee against OOM** due to Windows WDDM paging overhead, driver context, and transient gradient peaks.
- **Action for Phase V:** The script should be hardened with dual memory telemetry (`allocated` and `reserved`) and a pre-flight ambient headroom check prior to test execution.

---

## 5. Formal Gate Verdict & Hard Stop

- **Resolver Verification:** 10/10 core packages resolved cleanly on a unified command.
- **Index Isolation:** PyTorch CUDA 12.4 and PyPI indexes aligned.
- **Gate Verdict:** **`FINAL_CORE_LOCK_VERIFIED`**

### Hard Stop Declaration:
- **No packages have been installed.**
- **No models or tokenizers have been downloaded.**
- **No GPU kernels or optimizer steps have been executed.**
- **Awaiting Project Owner formal approval to execute Phase V — Environment Installation.**
