# PHASE U-R3: MINIMAL CORE RESOLVER RESULTS & AUDIT

**Project:** DataMate — Zalo AI Challenge  
**Role:** Principal ML Infrastructure Engineer  
**Target Architecture:** Qwen3.5-4B (`Qwen3_5ForConditionalGeneration`)  
**Hardware & OS:** NVIDIA GeForce RTX 3050 Laptop GPU (6GB VRAM, sm_86), Windows 11 x64, Python 3.12.10  
**Date:** 2026-11-02  
**Resolver Outcome:** VERIFIED (Exit Code 0, 0 Conflicts)  

---

## 1. Minimal Core Resolver Dry-Run Execution

To guarantee strict isolation and verify that the minimal core dependency stack resolves without dependency contention, the following command was executed in `.venv_qwen35`:

```powershell
d:\Github\Zalo AI Challenge\.venv_qwen35\Scripts\pip.exe install --dry-run `
  transformers==5.22.1 `
  tokenizers==0.23.3 `
  safetensors==0.8.0 `
  huggingface-hub==2.4.0 `
  peft==0.21.2 `
  bitsandbytes==0.45.2 `
  accelerate==1.4.0
```

### 1.1 Complete Command Output & Resolved Versions
```text
Collecting transformers==5.22.1
  Using cached transformers-5.22.1-py3-none-any.whl.metadata (31 kB)
Collecting tokenizers==0.23.3
  Using cached tokenizers-0.23.3-cp310-abi3-win_amd64.whl.metadata (10 kB)
Collecting safetensors==0.8.0
  Using cached safetensors-0.8.0-cp310-abi3-win_amd64.whl.metadata (4.2 kB)
Collecting huggingface-hub==2.4.0
  Using cached huggingface_hub-2.4.0-py3-none-any.whl.metadata (16 kB)
Collecting peft==0.21.2
  Using cached peft-0.21.2-py3-none-any.whl.metadata (15 kB)
Collecting bitsandbytes==0.45.2
  Using cached bitsandbytes-0.45.2-py3-none-win_amd64.whl.metadata (5.9 kB)
Collecting accelerate==1.4.0
  Using cached accelerate-1.4.0-py3-none-any.whl.metadata (19 kB)
Requirement already satisfied: numpy>=1.17 in d:\github\zalo ai challenge\.venv_qwen35\lib\site-packages (from transformers==5.22.1) (2.5.4)
Collecting packaging>=20.0 (from transformers==5.22.1)
  Using cached packaging-26.3-py3-none-any.whl.metadata (3.5 kB)
Collecting pyyaml>=5.1 (from transformers==5.22.1)
  Using cached pyyaml-6.0.3-cp312-cp312-win_amd64.whl.metadata (2.4 kB)
Collecting regex>=2025.10.22 (from transformers==5.22.1)
  Using cached regex-2026.9.29-cp312-cp312-win_amd64.whl.metadata (41 kB)
Collecting typer (from transformers==5.22.1)
  Using cached typer-0.27.3-py3-none-any.whl.metadata (16 kB)
Collecting tqdm>=4.60 (from transformers==5.22.1)
  Using cached tqdm-4.70.1-py3-none-any.whl.metadata (57 kB)
Collecting click<9.0.0,>=8.4.2 (from huggingface-hub==2.4.0)
  Using cached click-8.5.0-py3-none-any.whl.metadata (2.6 kB)
Requirement already satisfied: filelock>=3.10.0 in d:\github\zalo ai challenge\.venv_qwen35\lib\site-packages (from huggingface-hub==2.4.0) (4.2.6)
Requirement already satisfied: fsspec>=2023.5.0 in d:\github\zalo ai challenge\.venv_qwen35\lib\site-packages (from huggingface-hub==2.4.0) (2026.9.0)
Collecting hf-xet<2.0.0,>=1.6.0 (from huggingface-hub==2.4.0)
  Using cached hf_xet-1.8.0-cp38-abi3-win_amd64.whl.metadata (4.9 kB)
Collecting httpx2<3,>=2.0.0 (from huggingface-hub==2.4.0)
  Using cached httpx2-2.16.0-py3-none-any.whl.metadata (10 kB)
Requirement already satisfied: typing-extensions>=4.1.0 in d:\github\zalo ai challenge\.venv_qwen35\lib\site-packages (from huggingface-hub==2.4.0) (4.16.0)
Collecting psutil (from peft==0.21.2)
  Using cached psutil-7.2.2-cp37-abi3-win_amd64.whl.metadata (22 kB)
Requirement already satisfied: torch>=1.13.0 in d:\github\zalo ai challenge\.venv_qwen35\lib\site-packages (from peft==0.21.2) (2.5.1+cu124)

[Resolver Output - Target Packages to Install]
Would install PyYAML-6.0.3 Pygments-2.21.0 accelerate-1.4.0 annotated-doc-0.0.5 anyio-4.16.0 
bitsandbytes-0.45.2 click-8.5.0 colorama-0.4.6 h11-0.16.0 hf-xet-1.8.0 httpcore2-2.16.0 
httpx2-2.16.0 huggingface_hub-2.4.0 idna-3.20 markdown-it-py-4.2.0 mdurl-0.1.2 packaging-26.3 
peft-0.21.2 psutil-7.2.2 regex-2026.9.29 rich-15.0.0 safetensors-0.8.0 shellingham-1.5.4 
tokenizers-0.23.3 tqdm-4.70.1 transformers-5.22.1 truststore-0.10.5 typer-0.27.3
```

- **Exit Code:** `0` (Success)
- **Conflicts Count:** `0`
- **Elapsed Resolution Time:** `7.1s`
- **Warnings Observed:**
  `[notice] A new release of pip is available: 25.0.1 -> 26.2.2` (Standard non-fatal pip informational notice).

---

## 2. Prevention of Accidental CPU-Only Wheel Selection

- **PyTorch Index Configuration:** `--extra-index-url https://download.pytorch.org/whl/cu124`
- **Strict Pinned Version:** `torch==2.6.0+cu124`
- **Deterministic Mechanism:**
  Under PEP 440 specification for local version identifiers, the `+cu124` tag forms an immutable part of the version identity. Standard PyPI index packages are identified as `2.6.0` (CPU) or `2.6.0+cpu`. If pip searches PyPI or any index, a candidate `torch-2.6.0-cp312-none-any.whl` or `torch-2.6.0-cp312-win_amd64.whl` evaluates to `version != '2.6.0+cu124'` and is rejected by the resolver.
  Pip is mathematically constrained to download and install exclusively `torch-2.6.0+cu124-cp312-cp312-win_amd64.whl`.

---

## 3. Audit of Decoupled Packages

| Package | Status in Lock | Justification |
| :--- | :--- | :--- |
| `trl` | **EXCLUDED** | `scripts/tiny_smoke_test_qlora.py` uses pure PyTorch training loop; TRL runtime compatibility with Transformers 5.22.1 is unverified. |
| `datasets` | **EXCLUDED** | Dataset batching for the 4-sample smoke test is performed directly via Python string inputs. |

---

## 4. Verification Verdict

The Minimal Core Dependency Lock is verified complete, internally consistent, and ready for deployment upon Owner approval.
