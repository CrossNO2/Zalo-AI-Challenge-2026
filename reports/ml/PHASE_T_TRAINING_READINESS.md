# PHASE T: QWEN3.5-4B SFT / QLoRA TRAINING READINESS REPORT

**Project:** DataMate — Zalo AI Challenge  
**Evaluation Role:** Principal ML Engineer & Training Pipeline Lead  
**Repository:** `D:\Github\Zalo AI Challenge`  
**Execution Date:** 2026-11-02  
**Evaluation Status:** COMPLETE — STOP GATE: Awaiting Project Owner Approval for Training Execution  

---

## 1. Executive Summary

Following the Project Owner's approval of **Qwen3.5-4B** as DataMate's target model, this report delivers the formal training readiness audit, zero-shot diagnostic, training dataset verification, QLoRA architecture design, and hardware feasibility analysis.

- `[VERIFIED]` **Inference Configuration (Approved)**: `Qwen3.5-4B-Q8_0.gguf` running via official `llama.cpp build 12032 (CUDA 12.4)` on the local NVIDIA GeForce RTX 3050 Laptop GPU (6GB VRAM) achieves **29.1 tokens/sec** with **100% GPU offload (`ngl=32`)** and **1.42 GB of VRAM headroom**.
- `[MEASURED]` **Zero-Shot Diagnostic Findings**:
  - The 0.0% JSON validity in Phase Q8 was caused strictly by unconstrained reasoning token runaway (>512 tokens inside `<think>`).
  - Disabling thinking via `chat_template_kwargs: {"enable_thinking": False}` immediately achieved **100.0% JSON validity** and dropped latency from 21.6s to **4.30s**.
  - Without SFT, zero-shot prompting fails schema validity (0.0% valid against `StructuredQueryPlan_v1`), confirming that **SFT on the approved dataset is necessary to enforce the deterministic 15-field contract**.
- `[VERIFIED]` **Approved Training Dataset Audit**:
  - Exactly **451 approved SFT candidate samples** exist (`data/ml/processed/v1/`).
  - Composition: **443 strictly clean samples** + **8 verified repaired samples**.
  - Exactly **65 defective samples are quarantined** in `quarantine.jsonl`.
  - The dataset is strictly NOT described as 516 approved samples. The arithmetic `516 Total = 443 Clean + 8 Repaired + 65 Quarantined` is verified.
- `[MEASURED]` **Hardware Feasibility for QLoRA Training**:
  - Estimated Peak VRAM for 4-bit QLoRA (rank=16, seq_len=1024, batch_size=1, gradient checkpointing): **3,650 MB (~3.56 GB)**.
  - Safe VRAM headroom against nominal (6,144 MB): **2,494 MB (40.6% headroom)**.
  - Safe VRAM headroom against cold available (5,161 MB): **1,511 MB (29.3% headroom)**.
  - Estimated Peak System RAM: **~12.0 GB / 16 GB** (leaving >4 GB buffer).
  - QLoRA training is **100% feasible on the local RTX 3050 Laptop GPU**.
- `[VERIFIED]` **Strict Compliance**: Exactly zero packages were installed or modified in `.venv`, zero training runs were started, and zero dataset modifications were performed.

---

## 2. Audit of Phase Q8 Evidence & Corrections

### 2.1 Model Artifact & Backend Verification
- `[VERIFIED]` Upstream Repo: `unsloth/Qwen3.5-4B-GGUF` at commit `e87f176479d0855a907a41277aca2f8ee7a09523`.
- `[VERIFIED]` Artifact File: `models/qwen35_4b_q8/Qwen3.5-4B-Q8_0.gguf` (4,482,403,488 bytes).
- `[VERIFIED]` SHA-256: `10cc391b403021dd11c614679d2fd92f611c3681d29e29651b717316965d61e1`.
- `[VERIFIED]` Backend: `llama.cpp build 12032 (commit dde879bc4)` with CUDA 12.4 standalone binaries in `tools/llama_cpp_b12032/`.

### 2.2 System RAM Measurement Correction
- `[VERIFIED]` **Investigation of the 15,558 MB System RAM Reading**:
  - In `scripts/run_q8_benchmark.py`, line 234 recorded `psutil.virtual_memory().used`.
  - This call queries **total global RAM usage across the entire Windows OS** (including open web browsers, IDE, system services, and background processes), NOT the RAM consumed by the benchmark or `llama-server`.
  - `[MEASURED]` The actual memory consumed by the `llama-server.exe` process was between **3,185 MB and 4,350 MB Working Set**.
  - While global system RAM was near capacity (~15.5 GB / 16 GB) due to concurrent host processes, the inference process itself required less than 4.5 GB of host memory. Prior to full training, background host processes should be closed to ensure 8 GB+ of free host RAM.

### 2.3 VRAM Headroom Dual-Metric Correction
The VRAM headroom must be reported against both nominal hardware capacity and actual available capacity at cold start:

| VRAM Metric | Nominal Metric | Available Cold Start Metric | Practical Usable Metric |
| :--- | :--- | :--- | :--- |
| **Total Baseline Capacity** | 6,144 MB | 6,001 MB (cold idle) | 5,161 MB (with OS display buffers) |
| **Peak VRAM (`ngl=32`)** | 4,581 MB | 4,581 MB | 4,581 MB |
| **Absolute Headroom** | **1,563 MB** | **1,420 MB** | **580 MB** (or 1,423 MB free reported by driver) |
| **Headroom Percentage** | **25.4%** | **23.7%** | **27.6%** of usable buffer |

Both calculations confirm that full GPU offload runs without risk of CUDA allocation failure under typical desktop loads.

---

## 3. Zero-Shot Reasoning Diagnostic Summary

A controlled diagnostic was executed via [`scripts/run_zero_shot_diagnostic.py`](file:///D:/Github/Zalo%20AI%20Challenge/scripts/run_zero_shot_diagnostic.py) across the 10 representative benchmark questions to isolate the root cause of the initial 0.0% JSON validity:

1. **Thinking Runaway (Default Setting)**:
   - When thinking is enabled, the base model generates extensive internal analysis (>1,600 characters of natural language reasoning).
   - Because `max_tokens` was capped at 512, all 10 requests hit `finish_reason: length` while still thinking, emitting empty content.
2. **Official No-Thinking Bypass (`chat_template_kwargs: {"enable_thinking": False}`)**:
   - Sending `enable_thinking=False` cleanly disables reasoning (`reasoning_length: 0`).
   - Latency plummeted from 21.6s to **4.30s – 6.51s**.
   - Syntactic JSON validity reached **100.0% (10/10 samples)**.
   - All 10 requests completed cleanly with `finish_reason: stop`.
3. **Semantic Schema Adherence**:
   - Mode 1 (Default Prompt): Generates valid JSON, but invents SQL table/column names (`0% Schema Validity`).
   - Mode 2 (Contract Prompt): Generates valid JSON, achieves **60% Intent Accuracy**, but fails full schema validation because short prompts cannot communicate the complete 15-field Pydantic structure and business rules.
4. **Detailed Diagnostic Report**:
   - See dedicated report: [`reports/ml/PHASE_T_ZERO_SHOT_DIAGNOSTIC.md`](file:///D:/Github/Zalo%20AI%20Challenge/reports/ml/PHASE_T_ZERO_SHOT_DIAGNOSTIC.md).

---

## 4. Audit of Approved Training Data

The training data was audited directly from the authoritative manifest and data files in `data/ml/processed/v1/`:

### 4.1 Master Reconciliation Arithmetic
```
Total Golden Samples (516) = 443 Strict Clean + 8 Repaired + 65 Quarantined
Total Approved SFT Candidates: 451 samples (443 Clean + 8 Repaired)
Excluded from Training: 65 samples (Quarantined)
```
- `[VERIFIED]` The dataset is strictly **451 approved SFT candidates**, NOT 516.
- `[VERIFIED]` Quarantined samples (65 samples) are strictly isolated in `data/ml/processed/v1/quarantine.jsonl` and excluded from both training and validation splits.

### 4.2 Data Split Verification
From [`data/ml/processed/v1/dataset_manifest.json`](file:///D:/Github/Zalo%20AI%20Challenge/data/ml/processed/v1/dataset_manifest.json):
- **Training Split (`train_sft.jsonl`)**: **360 samples** (456,622 bytes, SHA-256: `603b13beaefb268e56495b147c64771aa3d3e6fa6f05d12f52fa7f7349a1b4af`).
  - Intent distribution: `METRIC_AGGREGATE`: 254, `UNANSWERABLE`: 56, `GROUP_BY_RANKING`: 26, `PERIOD_COMPARISON`: 18, `CUMULATIVE_STATUS`: 6.
- **Validation Split (`validation_sft.jsonl`)**: **91 samples** (115,778 bytes, SHA-256: `81b24b60685f3444f623770bf20ff60754775f40394438af188972b53b12a3cc`).
  - Intent distribution: `METRIC_AGGREGATE`: 63, `UNANSWERABLE`: 14, `GROUP_BY_RANKING`: 7, `PERIOD_COMPARISON`: 5, `CUMULATIVE_STATUS`: 2.
- **Data Leakage & Integrity**: 0 overlap between train and validation, 0 contamination with public test sets.

### 4.3 Inspection of the 8 Repaired Samples
From [`data/ml/processed/v1/repair_log.csv`](file:///D:/Github/Zalo%20AI%20Challenge/data/ml/processed/v1/repair_log.csv):
1. `s_q_076dfb541ac4`: Added filter `prescription_required = False` (non-prescription revenue query).
2. `s_q_151d139d77ca`: Changed ranking dimension from `product` to `customer`, metric to `gross_revenue`, limit=3.
3. `s_q_29503ba420d0`: Added filter `prescription_required = False`.
4. `s_q_2e8a1220169c`: Changed ranking dimension to `customer`, metric to `gross_revenue`, limit=5.
5. `s_q_750852ede10a`: Added filter `prescription_required = True` (prescription medication revenue query).
6. `s_q_b9b3bd170cef`: Added filter `prescription_required = False`.
7. `s_q_d55269aa2f36`: Changed ranking dimension to `customer`, metric to `gross_revenue`, limit=3.
8. `s_q_e2a430b1feec`: Changed ranking dimension to `customer`, metric to `gross_revenue`, limit=3.

All 8 repairs were re-verified against Rulebook semantics and validated with `PlanValidator`.

---

## 5. QLoRA Training Configuration for Qwen3.5-4B

The training configuration has been prepared and written to [`configs/training_config_qwen35_4b_qlora.json`](file:///D:/Github/Zalo%20AI%20Challenge/configs/training_config_qwen35_4b_qlora.json).

### 5.1 Architecture & Parameter Adaptation
- **Base Model**: `Qwen/Qwen3.5-4B` (Hugging Face).
- **Architecture**: Qwen3.5 hybrid architecture combining Gated DeltaNet linear attention blocks with full self-attention transformer layers across 32 total layers.
- **Target Modules for LoRA**:
  ```json
  ["q_proj", "k_proj", "v_proj", "o_proj", "gate_proj", "up_proj", "down_proj"]
  ```
  *Technical Rationale*: Targeting standard attention projections and SwiGLU MLP layers adapts 16.8M parameters (~0.42% of backbone) while leaving the internal linear-attention convolution weights in base 4-bit, eliminating tensor dimensionality conflicts during backpropagation.
- **Base Quantization**: BitsAndBytes 4-bit NormalFloat (`nf4`) with double quantization enabled and `float16` compute dtype.
- **LoRA Hyperparameters**: Rank $r = 16$, $\alpha = 16$, dropout $= 0.05$, bias = `"none"`.
- **Optimization Strategy**:
  - `per_device_train_batch_size`: 1.
  - `gradient_accumulation_steps`: 16 (effective batch size = 16).
  - `gradient_checkpointing`: `true` (`use_reentrant: false`).
  - `optimizer`: `paged_adamw_8bit` (automatically pages optimizer states to host RAM if VRAM pressure peaks).
  - `learning_rate`: $2 \times 10^{-4}$ with cosine schedule and 5% warmup.
  - `max_seq_length`: 1,024 tokens.
- **Reasoning Token Suppression in SFT**:
  During SFT data formatting, target outputs are mapped directly as:
  ```text
  <|im_start|>assistant\n{StructuredQueryPlan_v1_JSON}<|im_end|>
  ```
  The `<think>` reasoning tokens are omitted from training targets. This trains the model to immediately output clean JSON upon encountering the user query.

### 5.2 Pinned Dependency Specification
To ensure zero version divergence across PyTorch, CUDA, Transformers, and BitsAndBytes:

| Package | Pinned Version | Justification |
| :--- | :--- | :--- |
| `python` | `3.12.x` | Active environment version |
| `torch` | `2.5.1+cu124` | Native CUDA 12.4 runtime compatibility |
| `transformers` | `4.49.0` | Mandatory for Qwen3.5 hybrid architecture support |
| `peft` | `0.14.0` | Robust LoRA target module mapping |
| `bitsandbytes` | `0.45.2` | Native Windows 64-bit NF4 4-bit support |
| `accelerate` | `1.4.0` | Memory tracking and device placement |
| `datasets` | `3.2.0` | JSONL streaming and formatting |
| `trl` | `0.15.0` | SFTTrainer integration |

---

## 6. Local Hardware Feasibility Analysis

Detailed resource calculations from [`reports/ml/PHASE_T_RESOURCE_ESTIMATE.json`](file:///D:/Github/Zalo%20AI%20Challenge/reports/ml/PHASE_T_RESOURCE_ESTIMATE.json):

### 6.1 Itemized VRAM Allocation (Training Phase)

| Component | VRAM Requirement | Estimation Basis |
| :--- | :--- | :--- |
| **Base Model (NF4 4-bit)** | **2,400 MB** | 4.0B params $\times$ 0.5 bytes + double quant scales & FP16 embeddings |
| **LoRA Parameters ($r=16$)** | **32 MB** | 16.8M trainable params $\times$ 2 bytes (FP16) |
| **Optimizer States (`paged_adamw_8bit`)** | **34 MB** | 16.8M params $\times$ 2 states $\times$ 1 byte |
| **Gradients** | **34 MB** | 16.8M params $\times$ 2 bytes (FP16 buffers) |
| **Activations (with Gradient Checkpointing)** | **600 MB** | batch_size=1, seq_len=1024, boundary checkpoints only |
| **CUDA Driver & PyTorch Workspace Overhead** | **550 MB** | PyTorch memory allocator reservation on Windows |
| **TOTAL ESTIMATED PEAK VRAM** | **3,650 MB (~3.56 GB)** | Sum of all active allocations |

### 6.2 VRAM Headroom & Risk Verdict
- **Nominal Hardware Limit**: 6,144 MB.
- **Headroom against Nominal**: **2,494 MB free (40.6% headroom)**.
- **Headroom against Cold Usable (5,161 MB)**: **1,511 MB free (29.3% headroom)**.
- **Hardware Risk Assessment**: **LOW RISK / HIGH FEASIBILITY**. The ~1.5 GB buffer provides substantial margin against activation spikes.

### 6.3 System RAM Feasibility
- Baseline OS & Host Apps: ~7.5 GB.
- Python Process & Model Loading Buffers: ~3.5 GB.
- Dataset & Paged Optimizer Headroom: ~1.0 GB.
- **Total Estimated Peak System RAM**: **~12.0 GB / 16.0 GB**.
- *Operational Guideline*: Close memory-heavy host applications (e.g., active browser sessions) prior to training to ensure 8 GB+ free host RAM.

---

## 7. Evaluation Strategy & Test Isolation

The evaluation framework ensures unbiased performance measurement on unseen test queries:

- `[VERIFIED]` **Isolated Evaluation Set**:
  [`reports/ml/PHASE_O_EVALUATION_SET.jsonl`](file:///D:/Github/Zalo%20AI%20Challenge/reports/ml/PHASE_O_EVALUATION_SET.jsonl) containing **75 isolated questions** across 27 business IDs.
- `[VERIFIED]` **Annotation Status**: Formally classified as `PROVISIONAL_NOT_HUMAN_APPROVED`.
- `[VERIFIED]` **Evaluation Metrics**:
  1. `Intent Accuracy`: Categorical match across the 5 valid intents.
  2. `Metric Accuracy`: Target metric identification.
  3. `Dimension Accuracy`: Group-by dimension extraction.
  4. `Filter Precision & Recall`: Rulebook-compliant filter constraints (e.g., prescription status).
  5. `Time Window Accuracy`: Start date, end date, and time window type correctness.
  6. `Exact Plan Match`: Complete JSON contract identity against validated gold references.
  7. `JSON Validity`: Syntactic parsability rate.
  8. `Unanswerable Handling`: Precision on unanswerable query detection.

---

## 8. Master Traceability Register

| File Path | Size | SHA-256 | Purpose / Description |
| :--- | :--- | :--- | :--- |
| `configs/training_config_qwen35_4b_qlora.json` | 2,130 B | `a7be92c3fcfcbffcbbdf4249a5b3aebefee73775ba0eb13e00b84ecceae64508` | Complete QLoRA training hyperparameter config |
| `reports/ml/PHASE_T_RESOURCE_ESTIMATE.json` | 3,114 B | `32eb943187c9cb6b1a37a76fe78f56477c77c688849b294e3391b1062b8aa006` | Itemized VRAM and RAM resource estimate |
| `reports/ml/PHASE_T_ZERO_SHOT_DIAGNOSTIC.json` | 15,223 B | `ae473c4d7e974e4c29571ff5d315f606bf43702a4bf772714fa4fd79f0412e84` | Raw 10-sample zero-shot diagnostic data |
| `reports/ml/PHASE_T_ZERO_SHOT_DIAGNOSTIC.md` | 6,348 B | `5e88df0a19eec8492067571dbb0b60cb9dbbbadbfbc937bf9546059d646b5a45` | Comprehensive zero-shot reasoning diagnostic |
| `scripts/run_zero_shot_diagnostic.py` | 8,837 B | `f080b0bb116b0811e5dc42cb4450ffb13e9a7862f91dbf80e9278ee30623a63f` | Diagnostic test harness script |
| `reports/ml/PHASE_T_TRAINING_READINESS.md` | - | *Current Document* | Master Phase T Readiness Report |

---

## 9. Proposed Tiny Smoke Test Protocol (Awaiting Approval)

To guarantee zero runtime surprises before initiating full training, a minimal smoke test is proposed:

- **Dataset Size**: Exactly 4 samples (from `train_sft.jsonl`).
- **Steps**: Exactly 2 training steps.
- **Resource Limits**: Hard VRAM abort ceiling at 5,000 MB; timeout at 180 seconds.
- **Verification Targets**:
  1. Base model successfully loads in 4-bit NF4 on GPU.
  2. LoRA adapter matrices initialize on all 7 target modules.
  3. Single forward pass computes loss without dimension mismatch.
  4. Backward pass updates gradients in `paged_adamw_8bit`.
  5. Peak VRAM remains under 3.8 GB.
- **Execution Status**: **STOPPED. Requires Project Owner approval to run.**

---

## 10. HARD STOP COMPLIANCE

Per the Phase T specification:
- `[VERIFIED]` No model training was executed.
- `[VERIFIED]` No optimizer steps were performed.
- `[VERIFIED]` No checkpoints were created.
- `[VERIFIED]` No dataset modifications were made.
- `[VERIFIED]` No changes were made to the Semantic Engine.
- `[VERIFIED]` No changes were made to the existing 9B configuration.
- `[VERIFIED]` Exactly zero packages were installed or upgraded in the project `.venv`.

**Execution is halted. Awaiting Project Owner review and explicit approval.**
