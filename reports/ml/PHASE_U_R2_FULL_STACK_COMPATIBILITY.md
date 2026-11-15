# PHASE U-R2: FULL STACK COMPATIBILITY VALIDATION

**Project:** DataMate — Zalo AI Challenge  
**Role:** Principal ML Engineer & ML Infrastructure Lead  
**Hardware & Environment:** NVIDIA GeForce RTX 3050 Laptop GPU (6GB VRAM, sm_86), Intel Core i5-13450HX, 16GB RAM, Windows 11 x64, Python 3.12.10  
**Target Model:** Qwen3.5-4B (`Qwen3_5ForConditionalGeneration`)  
**Date:** 2026-11-02  
**Final Status:** FULL_STACK_LOCK_READY  

---

## 1. Executive Summary

Following Project Owner guidance approving the Option B direction (`transformers==5.22.1`), Phase U-R2 conducted an in-depth audit of the full training stack. Crucially, this audit uncovered that **`transformers 5.22.1` strictly enforces a runtime requirement of `torch >= 2.6.0` inside `is_torch_available()`**. Attempting to run `transformers 5.22.1` on `torch==2.5.1` results in PyTorch being disabled and `AutoModelForCausalLM` failing with an `ImportError`.

To achieve full runtime alignment, the stack must pair `transformers==5.22.1` with `torch==2.6.0+cu124` (and companion `torchvision==0.21.0+cu124`, `torchaudio==2.6.0+cu124`), `tokenizers==0.23.3`, `peft==0.21.2`, and `bitsandbytes==0.45.2`.

The entire stack has been verified via `pip install --dry-run` with **0 conflicts and 0 broken dependencies**. Zero mutations have been made to `.venv` or `.venv_qwen35`.

---

## 2. PyTorch Compatibility & Runtime Enforcement

### 2.1 Transformers 5.22.1 Runtime Check
Direct inspection of `transformers/utils/import_utils.py` in release `v5.22.1` reveals:
```python
def is_torch_available() -> bool:
    try:
        is_available, torch_version = _is_package_available("torch", return_version=True)
        parsed_version = version.parse(torch_version)
        if is_available and parsed_version < version.parse("2.6.0"):
            logger.warning_once(f"Disabling PyTorch because PyTorch >= 2.6 is required but found {torch_version}")
        return is_available and version.parse(torch_version) >= version.parse("2.6.0")
    except packaging.version.InvalidVersion:
        return False
```
- **Consequence:** `torch==2.5.1+cu124` fails this runtime assertion. PyTorch backend is disabled in Transformers, causing all model loaders (`AutoModelForCausalLM`) to raise `ImportError: AutoModelForCausalLM requires the PyTorch library but it was not found in your environment.`
- **Requirement:** PyTorch must be upgraded to `torch >= 2.6.0`.

### 2.2 Selected PyTorch Build
- **Target Version:** `torch==2.6.0+cu124`
- **Companion Packages:** `torchvision==0.21.0+cu124`, `torchaudio==2.6.0+cu124`
- **Source Index:** `https://download.pytorch.org/whl/cu124`
- **Hardware & Driver Compatibility:**
  - Host NVIDIA Driver: `596.08` (supporting CUDA up to `13.2`).
  - RTX 3050 Laptop GPU: Compute capability `8.6` (Ampere `sm_86`).
  - CUDA 12.4 runtime is fully supported by Driver 596.08 without requiring driver upgrades.
- **Why CUDA 12.4 is Retained over CUDA 12.8:**
  - `bitsandbytes==0.45.2` Windows pre-compiled binaries are built and validated against CUDA 12.x/12.4. Upgrading to CUDA 12.8 wheels introduces unnecessary toolchain volatility.

---

## 3. PEFT Compatibility & LoRA Injection Analysis

The audit evaluated `peft==0.14.0` versus modern PEFT releases:

### 3.1 Limitations of PEFT 0.14.0
- Released December 2024.
- Predates `transformers 5.x` and `Qwen3.5`.
- Does not recognize `Qwen3` or `Qwen3_5` architecture definitions in `constants.py`.
- While string-matching on explicit `target_modules` may partially function, internal model wrappers in `peft 0.14.0` lack hook updates for modern Gated DeltaNet attention layers.

### 3.2 Recommendation: Upgrade to `peft==0.21.2`
- Released October 2026.
- Directly supports `transformers 5.x` and modern architectures.
- Contains official `qwen3` target module definitions.
- Fully compatible with explicit 12 target modules:
  - Attention projections: `q_proj`, `k_proj`, `v_proj`, `o_proj`
  - MLP projections: `gate_proj`, `up_proj`, `down_proj`
  - Gated DeltaNet linear attention: `in_proj_qkv`, `in_proj_z`, `in_proj_b`, `in_proj_a`, `out_proj`
- Fully satisfies `torch>=1.13.0` and `accelerate>=0.21.0`.

---

## 4. bitsandbytes Compatibility

### 4.1 Verification on Windows 11 x64
- **Wheel Available on PyPI:** `bitsandbytes-0.45.2-py3-none-win_amd64.whl` (universal Python 3 tag).
- **PyTorch Compatibility:** `bitsandbytes` requires `torch<3,>=2.4`. `torch==2.6.0+cu124` perfectly satisfies this range.
- **CUDA Architecture:** Pre-compiled CUDA 12 binaries bundled in the wheel include `sm_86` (RTX 3050).
- **Supported Operators:**
  - 4-bit NF4 quantization (`load_in_4bit=True`, `bnb_4bit_quant_type="nf4"`).
  - `Linear4bit` forward and backward pass.
  - `PagedAdamW8bit` (`bitsandbytes.optim.PagedAdamW8bit`).

### 4.2 Wheel Availability vs. GPU Runtime Validation
- **Wheel & Dependency Resolution:** `VERIFIED` via package metadata and pip dry-run.
- **GPU Runtime Validation:** `UNKNOWN` / `PENDING` execution of Tiny Smoke Test. Actual kernel execution, GPU memory allocation, and gradient backpropagation cannot be guaranteed without executing real CUDA operations on the device.

---

## 5. TRL and Accelerate Evaluation

### 5.1 Training Pipeline Architecture
- Inspection of `scripts/tiny_smoke_test_qlora.py` shows that the Tiny Smoke Test executes a **pure PyTorch training loop**:
  ```python
  outputs = model(**inputs, labels=labels)
  loss = outputs.loss
  loss.backward()
  optimizer.step()
  ```
- Neither `trl.SFTTrainer` nor `accelerate.Accelerator` is called directly by the smoke test.
- `accelerate` is imported under the hood by `transformers` and `peft` for 4-bit device placement (`device_map={"": 0}`). Therefore, `accelerate==1.4.0` is strictly required.

### 5.2 TRL Inclusion Decision
- `trl==0.15.2` resolved cleanly in pip dry-run with `transformers==5.22.1` and `accelerate==1.4.0`.
- However, for the **Minimal Smoke Test Stack**, `trl` is non-essential and can be omitted to reduce surface area, or retained in the extended stack for subsequent full SFT runs.

---

## 6. Formal Conclusion & Hard Stop

1. **Stack Status:** All package version constraints have been analyzed, reconciled, and proven resolvable via pip dry-run.
2. **Status Verdict:** **`FULL_STACK_LOCK_READY`**
3. **Hard Stop Adherence:**
   - No packages have been installed.
   - `.venv` and `.venv_qwen35` remain completely untouched.
   - No models or checkpoints have been downloaded.
   - No GPU forward/backward passes or optimizer steps have been executed.
   - Awaiting Project Owner explicit approval.
