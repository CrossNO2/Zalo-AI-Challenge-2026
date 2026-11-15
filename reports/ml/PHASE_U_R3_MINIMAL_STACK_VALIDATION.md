# PHASE U-R3: MINIMAL QLORA STACK FINAL VALIDATION

**Project:** DataMate — Zalo AI Challenge  
**Role:** Principal ML Infrastructure Engineer  
**Hardware & OS:** NVIDIA GeForce RTX 3050 Laptop GPU (6GB VRAM, sm_86), Intel Core i5-13450HX, 16GB RAM, Windows 11 x64  
**Target Model:** Qwen3.5-4B (`Qwen3_5ForConditionalGeneration`)  
**Date:** 2026-11-02  
**Final Status:** MINIMAL_CORE_LOCK_READY  

---

## 1. Executive Summary

Phase U-R3 establishes and rigorously validates the **Minimal Core Dependency Lock** strictly required for the execution of the Tiny QLoRA Smoke Test (`scripts/tiny_smoke_test_qlora.py`).

In accordance with Project Owner directives:
1. **Accelerate Version Validation:** `accelerate==1.4.0` was audited against `transformers==5.22.1` (requires `accelerate>=1.1.0`) and `peft==0.21.2` (requires `accelerate>=0.21.0`). Its internal APIs for 4-bit device placement (`set_module_tensor_to_device`, `dispatch_model`, and `attach_align_device_hook`) are verified present and stable.
2. **TRL Decoupling:** `trl` has been entirely removed from the core smoke test lock. `trl==0.15.2` is formally recorded as an unverified runtime dependency with `transformers 5.22.1` and is not required for the pure PyTorch execution loop of the smoke test.
3. **PyTorch CUDA 12.4 Pinning:** Pinned explicitly to `torch==2.6.0+cu124` via `--extra-index-url https://download.pytorch.org/whl/cu124`. The explicit `+cu124` local version identifier prevents the resolver from selecting CPU-only wheels.
4. **Resolver Verification:** A complete non-mutating `pip install --dry-run` against `.venv_qwen35` resolved all core dependencies with **Exit Code 0 and 0 conflicts**.
5. **Environment Integrity:** Zero packages were installed. `.venv` and `.venv_qwen35` remain completely untouched.

---

## 2. In-Depth Dependency & Accelerate API Audit

### 2.1 Accelerate Requirement & API Verification
- **Transformers 5.22.1 Requirement:** Declares `accelerate>=1.1.0; extra == "torch"`.
- **PEFT 0.21.2 Requirement:** Declares `accelerate>=0.21.0`.
- **Selected Version:** `accelerate==1.4.0` satisfies both conditions ($1.4.0 \ge 1.1.0$ and $1.4.0 \ge 0.21.0$).
- **Runtime API Verification for 4-Bit Loading:**
  When loading a 4-bit NF4 quantized model via:
  ```python
  AutoModelForCausalLM.from_pretrained(
      model_id,
      quantization_config=bnb_config,
      device_map={"": 0}
  )
  ```
  Transformers invokes Accelerate's device placement subsystem:
  - `accelerate.utils.modeling.set_module_tensor_to_device`: Directly dispatches quantized weights to GPU 0 without intermediate CPU allocations.
  - `accelerate.dispatch_model` & `accelerate.hooks.attach_align_device_hook`: Attaches execution hooks ensuring forward activations are aligned to `cuda:0`.
  - All required symbols are confirmed present and stable in `accelerate==1.4.0`.

### 2.2 PyTorch CUDA 12.4 Wheel Integrity
- **Index URL:** `https://download.pytorch.org/whl/cu124`
- **Pinned Wheels:**
  - `torch==2.6.0+cu124`
  - `torchvision==0.21.0+cu124`
  - `torchaudio==2.6.0+cu124`
- **CPU-Only Prevention:** The explicit `+cu124` local version specifier is mandatory. Pip treats local version tags as strict matches; if a wheel lacks `+cu124` (such as a CPU-only wheel `torch-2.6.0-cp312-cp312-win_amd64.whl`), pip rejects it as non-matching.
- **Hardware Compatibility:** Host NVIDIA Driver `596.08` natively supports CUDA runtimes up to `13.2`. Ampere `sm_86` (RTX 3050 Laptop GPU) is supported natively by CUDA 12.4.

---

## 3. Decoupling TRL from Core Smoke Lock

### 3.1 Rationale for Exclusion
1. **Unverified Runtime State:** TRL 0.15.2 was developed and tested against Transformers 4.x. While pip's dependency resolver finds no metadata conflicts, high-level trainer wrappers in TRL (`SFTTrainer`, `DPOTrainer`) are known to break on major Transformers API changes (such as the Transformers 5.0 configuration refactor).
2. **Zero Functional Necessity in Smoke Test:** `scripts/tiny_smoke_test_qlora.py` does not import or use TRL. It implements a native PyTorch gradient accumulation and backpropagation loop.
3. **Surface Area Minimization:** Omitting TRL removes transitive dependencies on `datasets`, `pandas`, `pyarrow`, `dill`, `multiprocess`, and `rich` from the critical smoke test path, eliminating unnecessary points of failure.

### 3.2 Formal Status of TRL
- **TRL 0.15.2 Runtime Status:** **`NOT_VERIFIED_AT_RUNTIME`** (Excluded from Core Lock).

---

## 4. Minimal Core Lock Specification

The minimal core lock consists strictly of the following 10 packages:

| Package | Version | Source | Role |
| :--- | :--- | :--- | :--- |
| `torch` | `2.6.0+cu124` | PyTorch cu124 Index | Core deep learning framework & CUDA backend |
| `torchvision` | `0.21.0+cu124` | PyTorch cu124 Index | PyTorch ecosystem companion |
| `torchaudio` | `2.6.0+cu124` | PyTorch cu124 Index | PyTorch ecosystem companion |
| `transformers` | `5.22.1` | PyPI | Qwen3.5 architecture & model loading |
| `tokenizers` | `0.23.3` | PyPI | Fast CPython ABI3 tokenizer engine |
| `safetensors` | `0.8.0` | PyPI | Zero-copy weight serialization |
| `huggingface-hub`| `2.4.0` | PyPI | Model card & config transport |
| `peft` | `0.21.2` | PyPI | LoRA adapter injection across 12 target modules |
| `bitsandbytes` | `0.45.2` | PyPI | 4-bit NF4 quantization & PagedAdamW8bit |
| `accelerate` | `1.4.0` | PyPI | 4-bit device placement & dispatch hooks |

---

## 5. Strict Hard Stop Compliance

- **No packages have been installed or removed.**
- **`.venv` and `.venv_qwen35` remain completely untouched.**
- **No model weights or tokenizers have been downloaded.**
- **No forward/backward passes or optimizer steps have been executed.**
- **No changes to datasets, Semantic Engine, or prior phase artifacts have been made.**
- **12 target modules remain unchanged and verified.**

**Final Verdict:** **`MINIMAL_CORE_LOCK_READY`**  
*(Awaiting Project Owner approval before proceeding to installation or test execution).*
