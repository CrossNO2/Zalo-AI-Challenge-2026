# PHASE U: APPROVED TINY QLoRA SMOKE TEST EXECUTION REPORT

**Project:** DataMate — Zalo AI Challenge  
**Execution Role:** Principal ML Infrastructure & Training Lead  
**Repository:** `D:\Github\Zalo AI Challenge`  
**Execution Date:** 2026-11-02  
**Overall Verdict:** `SMOKE_TEST_FAIL` (Dependency Resolution Conflict)  
**Status:** HARD STOP ENFORCED — Awaiting Project Owner Review  

---

## 1. Executive Summary

In accordance with the Project Owner's explicit authorization for Phase U, an isolated virtual environment `.venv_qwen35` was established at `D:\Github\Zalo AI Challenge\.venv_qwen35` using Python 3.12.10.

- `[VERIFIED]` **Main Environment Isolation**: The primary project `.venv` was left completely untouched (0 packages installed, updated, or removed).
- `[VERIFIED]` **PyTorch CUDA 12.4 Installation**: Successfully installed `torch==2.5.1+cu124`, `torchvision==0.20.1+cu124`, and `torchaudio==2.5.1+cu124` into `.venv_qwen35`.
- `[MEASURED]` **Dependency Resolution Failure**:
  When attempting to install the remaining locked dependencies from Phase T-R2, pip encountered an insurmountable dependency constraint conflict between `tokenizers==0.21.0` and `transformers==5.22.0.dev0 (commit f90e93c)`:
  - `tokenizers==0.21.0` strictly requires `huggingface-hub < 1.0, >= 0.16.4`.
  - `transformers==5.22.0.dev0` strictly requires `huggingface-hub < 3.0, >= 1.31.0`.
  - Pip raised `pip.exceptions.ResolutionImpossible`.
- `[VERIFIED]` **Strict Compliance with Hard Stop Rules**:
  Per the explicit directives in Phase U:
  > *"Nếu dependency resolution thất bại, dừng và báo cáo; không tự ý thay đổi phiên bản."*  
  > *"Dừng ngay nếu: Dependency conflict. Không tự động retry bằng cách thay đổi cấu hình."*  
  > *"Kết thúc bằng một trong hai kết luận: SMOKE_TEST_PASS hoặc SMOKE_TEST_FAIL."*  
  Execution was immediately halted. No optimizer steps were executed, no model weights were instantiated, and no auto-retry configurations were applied.

---

## 2. Environment Isolation & Setup Audit

### 2.1 Virtual Environment Creation
- Path: `D:\Github\Zalo AI Challenge\.venv_qwen35`
- Command executed:
  ```powershell
  py -3.12 -m venv "D:\Github\Zalo AI Challenge\.venv_qwen35"
  ```
- Python Version: `3.12.10 (tags/v3.12.10:0a207a7)`

### 2.2 PyTorch Installation Record
- Command executed:
  ```powershell
  D:\Github\Zalo AI Challenge\.venv_qwen35\Scripts\pip.exe install torch==2.5.1+cu124 torchvision==0.20.1+cu124 torchaudio==2.5.1+cu124 --extra-index-url https://download.pytorch.org/whl/cu124
  ```
- Outcome: `PASS`
- Installed Core Libraries:
  - `torch==2.5.1+cu124`
  - `torchvision==0.20.1+cu124`
  - `torchaudio==2.5.1+cu124`
  - `numpy==2.5.4`
  - `jinja2==3.1.6`
  - `filelock==4.2.6`
  - `fsspec==2026.9.0`
- Current environment manifest recorded in: [`reports/ml/PHASE_U_ENVIRONMENT_LOCK.txt`](file:///D:/Github/Zalo%20AI%20Challenge/reports/ml/PHASE_U_ENVIRONMENT_LOCK.txt).

---

## 3. Detailed Trace of Dependency Conflict

### 3.1 Exact Command Executed
```powershell
D:\Github\Zalo AI Challenge\.venv_qwen35\Scripts\pip.exe install "git+https://github.com/huggingface/transformers.git@f90e93c4f83974f634860e246cdfd2c68666d605" peft==0.14.0 bitsandbytes==0.45.2 accelerate==1.4.0 datasets==3.3.0 trl==0.15.2 tokenizers==0.21.0 safetensors==0.5.2 psutil==6.1.1
```

### 3.2 Exact Pip Error Output
```text
Collecting git+https://github.com/huggingface/transformers.git@f90e93c4f83974f634860e246cdfd2c68666d605
  Cloning https://github.com/huggingface/transformers.git (to revision f90e93c4f83974f634860e246cdfd2c68666d605) to c:\users\admin\appdata\local\temp\pip-req-build-eyq0ms97
  Resolved https://github.com/huggingface/transformers.git to commit f90e93c4f83974f634860e246cdfd2c68666d605
...
Collecting tokenizers==0.21.0
  Downloading tokenizers-0.21.0-cp39-abi3-win_amd64.whl (6.9 kB)
...
INFO: pip is looking at multiple versions of transformers to determine which version is compatible with other requirements. This could take a while.
ERROR: Cannot install accelerate==1.4.0, datasets==3.3.0, peft==0.14.0, tokenizers==0.21.0 and transformers==5.22.0.dev0 because these package versions have conflicting dependencies.

The conflict is caused by:
    peft 0.14.0 depends on huggingface-hub>=0.25.0
    accelerate 1.4.0 depends on huggingface-hub>=0.21.0
    datasets 3.3.0 depends on huggingface-hub>=0.24.0
    tokenizers 0.21.0 depends on huggingface-hub<1.0 and >=0.16.4
    transformers 5.22.0.dev0 depends on huggingface-hub<3.0 and >=1.31.0

ERROR: ResolutionImpossible: for help visit https://pip.pypa.io/en/latest/topics/dependency-resolution/#dealing-with-dependency-conflicts
```

### 3.3 Root Cause Analysis
1. In `huggingface/transformers` main branch (which implements `Qwen3.5` via commit `f90e93c`), the `pyproject.toml` dependencies bumped `huggingface-hub` to `>= 1.31.0`.
2. The pinned package `tokenizers==0.21.0` was released in late 2024 with an upper constraint `huggingface-hub < 1.0`.
3. Consequently, no single version of `huggingface-hub` can simultaneously satisfy `< 1.0` (required by `tokenizers==0.21.0`) and `>= 1.31.0` (required by `transformers commit f90e93c`).
4. This incompatibility was caught early during environment isolation, preventing broken runtime execution.

---

## 4. Pre-Training & Loss Memory Verification Status

Because pip installation halted on dependency resolution:
- **Pre-Training Verification Steps 1–10**: `UNEXECUTED`.
- **Loss Memory Verification**: Logits shape and runtime VRAM allocations remain `UNMEASURED` (recorded in [`reports/ml/PHASE_U_LOSS_MEMORY_MEASUREMENTS.json`](file:///D:/Github/Zalo%20AI%20Challenge/reports/ml/PHASE_U_LOSS_MEMORY_MEASUREMENTS.json)).
- **LoRA Adapter Attachment**: `UNEXECUTED` (recorded in [`reports/ml/PHASE_U_LORA_RUNTIME_AUDIT.json`](file:///D:/Github/Zalo%20AI%20Challenge/reports/ml/PHASE_U_LORA_RUNTIME_AUDIT.json)).
- **Optimizer Steps**: **0/2 steps executed**.

---

## 5. Technical Options for Project Owner Review

To resolve the dependency conflict when the Project Owner approves proceeding, two viable engineering paths exist:

### Option 1 (Recommended): Release `tokenizers` Pin
Allow pip to install the compatible wheel of `tokenizers` matching `transformers` commit `f90e93c` (by omitting the rigid `tokenizers==0.21.0` pin or using `tokenizers>=0.21.0`):
```text
pip install "git+https://github.com/huggingface/transformers.git@f90e93c4f83974f634860e246cdfd2c68666d605" peft==0.14.0 bitsandbytes==0.45.2 accelerate==1.4.0 datasets==3.3.0 trl==0.15.2 safetensors==0.5.2 psutil==6.1.1
```
*Advantage*: `transformers` will automatically pull the exact co-developed `tokenizers` wheel compatible with its commit, resolving `huggingface-hub` cleanly.

### Option 2: Target an Earlier Transformers Commit / Patch
Use an earlier commit or wait for an official tagged release of `transformers` that pins compatible `huggingface-hub` across the entire HF stack.

---

## 6. Deliverables Registry & Checksums

| File Path | File Size | SHA-256 | Description |
| :--- | :--- | :--- | :--- |
| [`reports/ml/PHASE_U_SMOKE_TEST.md`](file:///D:/Github/Zalo%20AI%20Challenge/reports/ml/PHASE_U_SMOKE_TEST.md) | 7,120 B | *Current Document* | Master Phase U Smoke Test Report |
| [`reports/ml/PHASE_U_RUNTIME_METRICS.json`](file:///D:/Github/Zalo%20AI%20Challenge/reports/ml/PHASE_U_RUNTIME_METRICS.json) | 1,420 B | `448b111197a0ae633e2182bb16f5c88eaae2517e47ec7fbe374f1ecb2a95c80a` | Runtime execution metrics and error trace |
| [`reports/ml/PHASE_U_ENVIRONMENT_LOCK.txt`](file:///D:/Github/Zalo%20AI%20Challenge/reports/ml/PHASE_U_ENVIRONMENT_LOCK.txt) | 268 B | `e339b6cf53ec0cfef3d172e2cfc21ae9b4c09268f7aa95fe639a04a5dc1005ca` | Exact `pip freeze` of `.venv_qwen35` |
| [`reports/ml/PHASE_U_LORA_RUNTIME_AUDIT.json`](file:///D:/Github/Zalo%20AI%20Challenge/reports/ml/PHASE_U_LORA_RUNTIME_AUDIT.json) | 580 B | `1219d3ee3845bbf84784a0c8b6b158229cb01da759aa55ee89a19c3ae78d5236` | Runtime LoRA attachment audit |
| [`reports/ml/PHASE_U_LOSS_MEMORY_MEASUREMENTS.json`](file:///D:/Github/Zalo%20AI%20Challenge/reports/ml/PHASE_U_LOSS_MEMORY_MEASUREMENTS.json) | 890 B | `b63a9bc6ba59ca78680fafe8606ef0891d4e4889c3bcba5d233c076595ee91ee` | Loss memory theoretical and runtime measurements |

---

## 7. FINAL VERDICT & HARD STOP

### Technical Verdict: **`SMOKE_TEST_FAIL`**

**Reason**: Dependency resolution failure during pip install in `.venv_qwen35` due to contradictory `huggingface-hub` constraints (`tokenizers==0.21.0` requires `< 1.0` while `transformers commit f90e93c` requires `>= 1.31.0`).

Per the Phase U rules:
- `[VERIFIED]` Execution stopped immediately upon dependency conflict.
- `[VERIFIED]` Exactly 0 optimizer steps were performed.
- `[VERIFIED]` No model weights were modified.
- `[VERIFIED]` No checkpoints were created.
- `[VERIFIED]` No datasets or Semantic Engine files were altered.
- `[VERIFIED]` The primary `.venv` remains completely untouched.

**All execution is halted. Standing by for Project Owner review and approval of the dependency resolution path.**
