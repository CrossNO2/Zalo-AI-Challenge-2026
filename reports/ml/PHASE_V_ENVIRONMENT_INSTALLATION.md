# PHASE V: ISOLATED CORE ENVIRONMENT INSTALLATION REPORT

**Project:** DataMate — Zalo AI Challenge  
**Role:** Principal ML Infrastructure Engineer  
**Target Architecture:** Qwen3.5-4B (`Qwen3_5ForConditionalGeneration`)  
**Hardware & OS:** NVIDIA GeForce RTX 3050 Laptop GPU (6GB VRAM, sm_86), Intel Core i5-13450HX, 16GB RAM, Windows 11 x64  
**Target Environment:** `D:\Github\Zalo AI Challenge\.venv_qwen35`  
**Date:** 2026-11-02  
**Final Status:** CORE_ENV_INSTALLED_RUNTIME_IMPORT_PASS  

---

## 1. Executive Summary

Under the explicit authority of the Project Owner, Phase V executed the installation and runtime import verification of the **Minimal Core Dependency Lock** strictly within the isolated virtual environment `.venv_qwen35`.

The entire installation and runtime diagnostics completed with **Exit Code 0 across all verification steps**.
- `pip check` confirmed: **"No broken requirements found."**
- PyTorch was upgraded from `2.5.1+cu124` to `2.6.0+cu124` (with `torchvision==0.21.0+cu124` and `torchaudio==2.6.0+cu124`).
- `transformers.utils.is_torch_available()` returned **`True`**.
- Transformers officially recognized architecture class **`Qwen3_5ForConditionalGeneration`** and AutoConfig mapping **`qwen3_5`**.
- `bitsandbytes==0.45.2` successfully loaded with CUDA backend, verifying importability of `Linear4bit` and `PagedAdamW8bit`.
- Main development environment `.venv` remained completely untouched and inactive (holding `torch==2.11.0+cu128`).
- Zero model weights were downloaded, zero inference was run, and zero optimizer steps were executed.

---

## 2. Step-by-Step Execution Audit

### V1 — Baseline Verification
- **Target Python Executable:** `D:\Github\Zalo AI Challenge\.venv_qwen35\Scripts\python.exe` (Python 3.12.10).
- **Target Pip Executable:** `D:\Github\Zalo AI Challenge\.venv_qwen35\Scripts\pip.exe` (Pip 25.0.1).
- **Baseline Package Count:** 14 installed base packages (including PyTorch 2.5.1+cu124 suite, NumPy 2.5.4, Jinja2, SymPy).
- **Main Environment Isolation:** Confirmed `.venv` was not activated and not modified.

### V2 — Installation Execution
- **Command Executed:**
  ```powershell
  pip install --extra-index-url https://download.pytorch.org/whl/cu124 `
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
- **Execution Returncode:** `0` (Success).
- **Package Transitions:**
  - **Replaced/Upgraded:**
    - `torch`: `2.5.1+cu124` $\rightarrow$ `2.6.0+cu124`
    - `torchvision`: `0.20.1+cu124` $\rightarrow$ `0.21.0+cu124`
    - `torchaudio`: `2.5.1+cu124` $\rightarrow$ `2.6.0+cu124`
  - **Newly Installed Core Lock Packages:**
    - `transformers==5.22.1`
    - `tokenizers==0.23.3`
    - `huggingface-hub==2.4.0`
    - `peft==0.21.2`
    - `bitsandbytes==0.45.2`
    - `accelerate==1.4.0`
    - `safetensors==0.8.0`
  - **Transitive Dependencies Installed (Resolved by Pip):**
    `annotated-doc==0.0.5`, `anyio==4.16.0`, `click==8.5.0`, `colorama==0.4.6`, `h11==0.16.0`, `hf-xet==1.8.0`, `httpcore2==2.16.0`, `httpx2==2.16.0`, `idna==3.20`, `markdown-it-py==4.2.0`, `mdurl==0.1.2`, `packaging==26.3`, `psutil==7.2.2`, `Pygments==2.21.0`, `PyYAML==6.0.3`, `regex==2026.9.29`, `rich==15.0.0`, `shellingham==1.5.4`, `tqdm==4.70.1`, `truststore==0.10.5`, `typer==0.27.3`.
  - **Retained Intact:** `filelock==4.2.6`, `fsspec==2026.9.0`, `Jinja2==3.1.6`, `MarkupSafe==3.0.4`, `mpmath==1.3.0`, `networkx==3.7`, `numpy==2.5.4`, `pillow==13.0.0`, `setuptools==84.2.1`, `sympy==1.13.1`, `typing_extensions==4.16.0`.

### V3 — Package & Runtime Verification
- **Integrity Assertion:** `pip check` returned **`No broken requirements found`** (Exit Code 0).
- **PyTorch Diagnostics:**
  - `torch.__version__`: **`2.6.0+cu124`**
  - `torch.version.cuda`: **`12.4`**
  - `torch.cuda.is_available()`: **`True`**
  - Detected Device: **`NVIDIA GeForce RTX 3050 6GB Laptop GPU`**
  - Compute Capability: **`(8, 6)` (Ampere sm_86)**
- **Transformers Runtime Diagnostics:**
  - `transformers.__version__`: **`5.22.1`**
  - `transformers.utils.is_torch_available()`: **`True`**
  - `hasattr(transformers, "Qwen3_5ForConditionalGeneration")`: **`True`**
  - `CONFIG_MAPPING["qwen3_5"]`: **`True`**
- **Companion Packages:**
  - `peft.__version__`: **`0.21.2`** (LoraConfig & TaskType verified)
  - `accelerate.__version__`: **`1.4.0`** (`set_module_tensor_to_device` verified)
  - `tokenizers.__version__`: **`0.23.3`**
  - `safetensors.__version__`: **`0.8.0`**

### V4 — BitsAndBytes Static & Runtime Backend
- `bitsandbytes.__version__`: **`0.45.2`**
- CUDA recognition: **`True`**
- `from bitsandbytes.nn import Linear4bit`: **Imported Successfully**
- `from bitsandbytes.optim import PagedAdamW8bit`: **Imported Successfully**
- Static CUDA backend initialization: **PASS**

---

## 3. Main Repository & Environment Isolation Check

- Direct audit of the primary development environment (`D:\Github\Zalo AI Challenge\.venv`):
  - `torch.__version__`: **`2.11.0+cu128`**
  - Mod time and package index: **Untouched and intact**.
- Zero side-effects occurred in `.venv`.

---

## 4. Strict Hard Stop Compliance

In strict accordance with Phase V constraints:
- **No Qwen3.5 model weights have been downloaded.**
- **No tokenizer or model inference has been executed.**
- **No NF4 forward or backward passes have been run.**
- **No LoRA adapters have been injected.**
- **No optimizer steps or training routines have been triggered.**
- **No changes were made to dataset files, Semantic Engine, or training configs.**

---

## 5. Artifact Manifest & Hashes

The 4 deliverables generated during Phase V are located in `reports/ml/`:

| Artifact | File Name | SHA-256 Hash |
| :--- | :--- | :--- |
| Installation Report | `reports/ml/PHASE_V_ENVIRONMENT_INSTALLATION.md` | `9C848C1897C3A1440A56E258EBC9E8582CE109BEF1A7F2D879ED285CA8EC03D7` |
| Package Freeze | `reports/ml/PHASE_V_PACKAGE_FREEZE.txt` | `3B23698B891A5AC1EF8BC3B06C0E5A944635A8CF06919DDEB51D14D92C690E3D` |
| Runtime Diagnostics JSON | `reports/ml/PHASE_V_RUNTIME_DIAGNOSTICS.json` | `09F147D78D4C28C031C864575E97C956B3AC5820D429F8EC9523F5993170CF17` |
| Raw Pip Install Log | `reports/ml/PHASE_V_INSTALL_LOG.txt` | `7F646A9AA8A6F5460FEDC5A7B97B47DC90D59EAC14DED93251E37652FB734173` |

---

## 6. Final Recommendation & Verdict

All installation prerequisites and runtime import gates have been successfully cleared. The isolated training environment `.venv_qwen35` is in an ideal, verified state for executing the controlled Tiny Smoke Test.

**Verdict:** **`CORE_ENV_INSTALLED_RUNTIME_IMPORT_PASS`**  
*(Halting execution. Awaiting Project Owner explicit authorization to proceed to Phase U / Smoke Test execution).*
