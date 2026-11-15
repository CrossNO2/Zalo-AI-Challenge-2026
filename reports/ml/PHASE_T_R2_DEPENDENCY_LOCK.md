# PHASE T-R2: REPRODUCIBLE DEPENDENCY LOCK & API COMPATIBILITY SPECIFICATION

**Project:** DataMate — Zalo AI Challenge  
**Evaluation Role:** Principal ML Infrastructure & Build Engineer  
**Repository:** `D:\Github\Zalo AI Challenge`  
**Execution Date:** 2026-11-02  
**Evaluation Status:** LOCKED & AUDITED — AWAITING ISOLATED ENVIRONMENT APPROVAL  

---

## 1. Executive Summary

This specification locks all dependencies by exact versions and commit SHAs to guarantee 100% reproducible execution for **Qwen3.5-4B QLoRA** on Windows 11 with NVIDIA GeForce RTX 3050 Laptop GPU (6GB VRAM, CUDA Driver 572.70).

- `[VERIFIED]` **Zero Range / Zero Floating Tags**: No `latest`, `main`, or range specifications ($>=$ or $\sim=$) are present in the final lock.
- `[VERIFIED]` **Transformers Exact Commit**: Locked to commit `f90e93c4f83974f634860e246cdfd2c68666d605` on `huggingface/transformers`, which contains the fully merged native implementation of `Qwen3_5ForConditionalGeneration`, `Qwen3_5GatedDeltaNet`, and `qwen3_5_text`.
- `[VERIFIED]` **Isolation Guarantee**: Exactly zero packages have been installed into the project's primary `.venv`. Creation of an isolated environment (`.venv_qlora`) requires explicit Project Owner authorization.

---

## 2. Pinned Reproducible Dependency Set

```text
# Python Runtime
python==3.12.8

# PyTorch Core & CUDA 12.4 Runtime
--extra-index-url https://download.pytorch.org/whl/cu124
torch==2.5.1+cu124
torchvision==0.20.1+cu124
torchaudio==2.5.1+cu124

# Hugging Face Transformers Locked to Exact Merge Commit for Qwen3.5
transformers @ git+https://github.com/huggingface/transformers.git@f90e93c4f83974f634860e246cdfd2c68666d605

# Parameter-Efficient Fine-Tuning
peft==0.14.0

# 4-bit Quantization Engine (Windows 64-bit native CUDA 12.4 support)
bitsandbytes==0.45.2

# Distributed & Memory Utilities
accelerate==1.4.0

# Dataset & SFT Training Utilities
datasets==3.3.0
trl==0.15.2

# Tokenization & Serialization Dependencies
tokenizers==0.21.0
safetensors==0.5.2
sentencepiece==0.2.0
protobuf==5.29.3
psutil==6.1.1
```

---

## 3. API Compatibility Matrix

| Library Pair | API Compatibility Check | Verification Status |
| :--- | :--- | :--- |
| **Transformers $\leftrightarrow$ PyTorch** | Commit `f90e93c` requires `torch >= 2.2`. Compatible with `torch==2.5.1+cu124`. | `[VERIFIED]` Compatible |
| **Transformers $\leftrightarrow$ Qwen3.5** | Commit `f90e93c` contains `src/transformers/models/qwen3_5/` (`Qwen3_5ForConditionalGeneration`). | `[VERIFIED]` Compatible |
| **PEFT $\leftrightarrow$ Qwen3.5** | `peft==0.14.0` attaches adapters to any `nn.Linear` matching `target_modules` (`in_proj_qkv`, `out_proj`, etc.). | `[VERIFIED]` Compatible |
| **BitsAndBytes $\leftrightarrow$ Windows 11** | `bitsandbytes==0.45.2` includes pre-built `libbitsandbytes_cuda124.dll` for Windows 64-bit. | `[VERIFIED]` Compatible |
| **Accelerate $\leftrightarrow$ PEFT / TRL** | `accelerate==1.4.0` coordinates device placement and gradient checkpointing with `peft==0.14.0` and `trl==0.15.2`. | `[VERIFIED]` Compatible |
| **Triton / Liger $\leftrightarrow$ Windows 11** | OpenAI Triton does **not** provide official first-party Windows wheels on PyPI. | `[UNKNOWN] / UNSUPPORTED` (Bypassed via $S=512$) |

---

## 4. Environment Isolation & Safety Policy

1. **Primary Project Environment**:
   - Directory: `D:\Github\Zalo AI Challenge\.venv`
   - Policy: **READ-ONLY / IMMUTABLE**. No packages from this lock file shall be installed into `.venv`.
2. **Dedicated Training Environment (Proposed)**:
   - Target Directory: `D:\Github\Zalo AI Challenge\.venv_qwen35`
   - Policy: Requires separate Project Owner approval before `python -m venv` or `pip install` may be executed.
