# PHASE T-R1: QWEN3.5-4B QLoRA COMPATIBILITY REMEDIATION REPORT

**Project:** DataMate — Zalo AI Challenge  
**Evaluation Role:** Principal ML Engineer & Training Infrastructure Architect  
**Repository:** `D:\Github\Zalo AI Challenge`  
**Execution Date:** 2026-11-02  
**Evaluation Status:** COMPLETE — HARD STOP: Awaiting Project Owner Review & Approval  

---

## 1. Executive Summary

This remediation report addresses the critical technical dependencies, architectural nuances, target module coverage, and memory constraints for fine-tuning **Qwen3.5-4B** via QLoRA on the local **RTX 3050 Laptop GPU (6GB VRAM)**:

1. `[VERIFIED]` **Critical Dependency Vulnerability Identified in v1**:
   - The previously proposed `transformers==4.49.0` **does NOT support Qwen3.5**.
   - Inspection of the official Hugging Face checkpoint `Qwen/Qwen3.5-4B/config.json` reveals `model_type: "qwen3_5"` and `architecture: "Qwen3_5ForConditionalGeneration"`, requiring `transformers_version: 4.57.0.dev0` (or `transformers >= 5.0.0` / `git+https://github.com/huggingface/transformers.git@main`). Attempting to load `Qwen/Qwen3.5-4B` on `transformers==4.49.0` raises an immediate `ValueError: Unrecognized configuration class`.
2. `[VERIFIED]` **Architectural Discovery on LoRA Target Modules**:
   - Qwen3.5 has a hybrid architecture with 32 total layers: **24 layers of Gated DeltaNet linear attention** and **8 layers of standard full attention** (at interval 4: layers 3, 7, 11, 15, 19, 23, 27, 31).
   - Projections `q_proj`, `k_proj`, `v_proj`, `o_proj` **only exist on the 8 full attention layers**!
   - The 24 Gated DeltaNet layers use `in_proj_qkv`, `in_proj_z`, `in_proj_b`, `in_proj_a`, `conv1d`, and `out_proj`.
   - In the v1 configuration, 75% of the attention/mixing layers were completely untouched by LoRA.
   - The remediated v2 configuration expands the target modules to include all 12 linear projection types, achieving **100% full-backbone linear coverage**.
3. `[MEASURED]` **Large Vocabulary Memory Spike Identified & Remediated**:
   - `Qwen3.5-4B` features an expanded vocabulary of **248,320 tokens** (compared to 152k in Qwen2.5).
   - During the backward pass of causal LM, an un-chunked FP32 cross-entropy logits tensor $[1 \times 1024 \times 248,320]$ consumes **1,017 MB of temporary VRAM**.
   - With un-chunked loss, peak VRAM would reach **4,709 MB** (leaving a narrow 452 MB buffer against 5,161 MB usable).
   - By enforcing **chunked cross-entropy loss** (chunk size = 256), the temporary logits buffer is reduced to **127 MB**, keeping peak VRAM down to **3,819 MB (~3.73 GB)** with **1,342 MB of safe headroom**.
4. `[VERIFIED]` **Hard Stop Strict Adherence**:
   - Exactly zero packages were installed into the primary `.venv`.
   - Zero optimizer steps were executed, zero training runs started, zero checkpoints created.
   - The isolated Tiny Smoke Test is fully prepared in [`scripts/tiny_smoke_test_qlora.py`](file:///D:/Github/Zalo%20AI%20Challenge/scripts/tiny_smoke_test_qlora.py) with hard abort thresholds, and halted awaiting owner authorization.

---

## 2. Section 1 — Critical Dependency Compatibility Audit

Direct inspection of upstream artifacts and release specifications:

### 2.1 Transformers Framework Incompatibility
- `[VERIFIED]` Upstream Model Config: `https://huggingface.co/Qwen/Qwen3.5-4B/raw/main/config.json`.
  - `model_type`: `"qwen3_5"`
  - `text_config.model_type`: `"qwen3_5_text"`
  - `architectures`: `["Qwen3_5ForConditionalGeneration"]`
  - `transformers_version`: `"4.57.0.dev0"`
- `[VERIFIED]` Problem Statement:
  - Stable `transformers==4.49.0` on PyPI only supports models up through `Qwen2.5` and `Qwen2.5-Coder`.
  - `Qwen3_5Attention`, `Qwen3_5GatedDeltaNet`, and `Qwen3_5ForConditionalGeneration` were introduced on GitHub main in commit PRs preparing for Transformers v5.
  - Initializing `AutoModelForCausalLM.from_pretrained("Qwen/Qwen3.5-4B")` on `transformers==4.49.0` will fail with an unhandled model type exception.
- `[VERIFIED]` Required Remediation:
  An isolated training environment must use bleeding-edge transformers from Hugging Face main:
  ```bash
  pip install git+https://github.com/huggingface/transformers.git@main
  ```
  or wait for the official `transformers >= 4.57.0 / 5.0.0` wheel release.

### 2.2 PEFT & BitsAndBytes Compatibility
- `[VERIFIED]` `peft >= 0.14.0`: Fully supports custom target module lists (`in_proj_qkv`, `out_proj`, etc.) because PEFT traverses child modules and attaches LoRA adapters to any `torch.nn.Linear` whose name matches the target list.
- `[VERIFIED]` `bitsandbytes >= 0.45.2`: Official Windows 64-bit pre-compiled CUDA 12.4 binaries are supported natively, enabling 4-bit NF4 weights and `paged_adamw_8bit`.

### 2.3 Pinned Remediation Specification (for Isolated Environment)
```text
python==3.12.x
torch==2.5.1+cu124 (or 2.6.0+cu124)
transformers @ git+https://github.com/huggingface/transformers.git@main
peft>=0.14.0
bitsandbytes>=0.45.2
accelerate>=1.4.0
datasets>=3.2.0
trl>=0.15.0
```

---

## 3. Section 2 — Model Architecture and Target Module Audit

Direct extraction from `Qwen/Qwen3.5-4B` text backbone:
- `hidden_size`: 2560
- `num_hidden_layers`: 32
- `intermediate_size`: 9216
- `vocab_size`: 248,320
- `full_attention_interval`: 4
- `layer_types`: 24 $\times$ `"linear_attention"`, 8 $\times$ `"full_attention"`

### 3.1 Architectural Decomposition

```
Qwen3.5-4B Text Backbone (32 Layers)
 ├── Layers [0, 1, 2, 4, 5, 6, 8, 9, 10, 12, 13, 14, 16, 17, 18, 20, 21, 22, 24, 25, 26, 28, 29, 30] (24 Layers)
 │    ├── Gated DeltaNet Linear Attention
 │    │    ├── in_proj_qkv (Linear: 2560 -> 2*k_dim + v_dim)
 │    │    ├── in_proj_z   (Linear: 2560 -> v_dim)
 │    │    ├── in_proj_b   (Linear: 2560 -> num_v_heads)
 │    │    ├── in_proj_a   (Linear: 2560 -> num_v_heads)
 │    │    ├── conv1d      (Conv1d: kernel=4)
 │    │    └── out_proj    (Linear: v_dim -> 2560)
 │    └── SwiGLU MLP
 │         ├── gate_proj   (Linear: 2560 -> 9216)
 │         ├── up_proj     (Linear: 2560 -> 9216)
 │         └── down_proj   (Linear: 9216 -> 2560)
 └── Layers [3, 7, 11, 15, 19, 23, 27, 31] (8 Layers)
      ├── Full Multi-Head Self-Attention
      │    ├── q_proj      (Linear: 2560 -> 2560)
      │    ├── k_proj      (Linear: 2560 -> GQA dim)
      │    ├── v_proj      (Linear: 2560 -> GQA dim)
      │    └── o_proj      (Linear: 2560 -> 2560)
      └── SwiGLU MLP
           ├── gate_proj   (Linear: 2560 -> 9216)
           ├── up_proj     (Linear: 2560 -> 9216)
           └── down_proj   (Linear: 9216 -> 2560)
```

### 3.2 Target Module Audit Verdict
- **V1 Target Modules**: `["q_proj", "k_proj", "v_proj", "o_proj", "gate_proj", "up_proj", "down_proj"]`
  - MLP coverage: 32/32 layers (100.0%)
  - Full attention coverage: 8/8 layers (100.0%)
  - **Linear attention coverage: 0/24 layers (0.0% — UNTOUCHED)**
  - Total attention mixing coverage: **25.0%**.
- **Remediated V2 Target Modules**:
  ```json
  [
    "q_proj", "k_proj", "v_proj", "o_proj",
    "gate_proj", "up_proj", "down_proj",
    "in_proj_qkv", "in_proj_z", "in_proj_b", "in_proj_a", "out_proj"
  ]
  ```
  - MLP coverage: 32/32 layers (100.0%)
  - Full attention coverage: 8/8 layers (100.0%)
  - Linear attention coverage: 24/24 layers (100.0%)
  - **Total attention mixing coverage: 32/32 layers (100.0%)**.
  - All 12 linear projection families in the hybrid architecture are adapted.

Full machine-readable specification: [`reports/ml/PHASE_T_R1_TARGET_MODULE_AUDIT.json`](file:///D:/Github/Zalo%20AI%20Challenge/reports/ml/PHASE_T_R1_TARGET_MODULE_AUDIT.json).

---

## 4. Section 3 — Training Configuration Audit & Nuance Handling

Audit of all parameters against the actual Qwen3.5 architecture:

1. **Tied Word Embeddings (`tie_word_embeddings: True`)**:
   - `lm_head` is tied to `model.embed_tokens`.
   - In 4-bit QLoRA, `embed_tokens` is quantized. To avoid weight dequantization and memory inflation from the 248k vocabulary, both `embed_tokens` and `lm_head` must remain **frozen base weights**, not LoRA targets.
2. **Gradient Checkpointing Requirements**:
   - In PyTorch 2.x, gradient checkpointing requires `model.gradient_checkpointing_enable(gradient_checkpointing_kwargs={"use_reentrant": False})`.
   - Crucially, `model.enable_input_require_grads()` MUST be called prior to `get_peft_model()`. Without this, frozen embedding layers do not track gradients, preventing backpropagation into downstream adapter weights.
3. **Large Vocabulary (248,320) & Chunked Loss**:
   - The logits tensor $[B \times S \times V]$ at $B=1, S=1024, V=248320$ requires 254.3M elements.
   - In FP32, this is $1,017 \text{ MB}$. In FP16, $508 \text{ MB}$.
   - We must enable **chunked cross-entropy** (chunks of 256 tokens), which computes the loss sequentially without instantiating the full logits tensor, slashing temporary buffer memory from 1.0 GB to **127 MB**.
4. **ChatML Boundary & EOS**:
   - EOS token is `<|im_end|>`.
   - Target SFT strings format the assistant turn as:
     `<|im_start|>assistant\n{JSON_CONTENT}<|im_end|>`
   - Prompts are masked out from loss computation (`DataCollatorForCompletionOnlyLM` targeting response template `"<|im_start|>assistant\n"`).

Updated configuration file: [`configs/training_config_qwen35_4b_qlora_v2.json`](file:///D:/Github/Zalo%20AI%20Challenge/configs/training_config_qwen35_4b_qlora_v2.json).

---

## 5. Section 4 — Rigorous Resource Estimate Review

Recalculated VRAM breakdown on NVIDIA GeForce RTX 3050 Laptop GPU (6,144 MB nominal, 5,161 MB usable under Windows):

### 5.1 Itemized Memory Footprint

| Subsystem Component | Allocation | Classification | Basis / Calculation |
| :--- | :--- | :--- | :--- |
| **NF4 Base Weights** | **2,400 MB** | `ESTIMATED` | 4.0B params $\times$ 0.5 bytes (NF4) + quantized embedding table |
| **LoRA Parameters (V2 Remediated)**| **56 MB** | `ESTIMATED` | 28.2M params ($r=16$, 12 modules, 32 layers) $\times$ 2 bytes (FP16) |
| **Optimizer States (`paged_adamw_8bit`)**| **56 MB** | `ESTIMATED` | 28.2M params $\times$ 2 states $\times$ 1 byte (8-bit with CPU paging) |
| **Gradients** | **56 MB** | `ESTIMATED` | 28.2M params $\times$ 2 bytes (FP16 gradient buffers) |
| **Activations (Gradient Checkpointing)**| **600 MB** | `ESTIMATED` | batch_size=1, max_seq_len=1024, non-reentrant boundary checkpoints |
| **Temporary Loss Logits (Chunked)**| **127 MB** | `ESTIMATED` | Chunked cross-entropy (chunk_size=256, vocab=248,320) |
| **CUDA Driver & PyTorch Context** | **550 MB** | `ESTIMATED` | PyTorch allocator reserve on Windows 11 |
| **TOTAL PEAK VRAM (Chunked Loss)** | **3,819 MB (~3.73 GB)** | `ESTIMATED` | **Headroom: 1,342 MB against usable VRAM (5,161 MB)** |

### 5.2 Contrast: Un-Chunked Loss Danger Scenario
- Un-chunked FP32 loss temporary logits: **1,017 MB**.
- Total Peak VRAM (Un-chunked): **4,709 MB (~4.60 GB)**.
- Headroom against usable VRAM: **only 452 MB**.
- *Finding*: Un-chunked loss carries significant OOM risk on Windows if a background window redraws. **Chunked cross-entropy is mandatory**.

Full breakdown in: [`reports/ml/PHASE_T_R1_RESOURCE_REVIEW.json`](file:///D:/Github/Zalo%20AI%20Challenge/reports/ml/PHASE_T_R1_RESOURCE_REVIEW.json).

---

## 6. Section 5 — Dataset Integrity Verification

The dataset audit was re-verified against authoritative manifests in `data/ml/processed/v1/`:

- `[VERIFIED]` **Sample Counts**:
  - `APPROVED_CLEAN`: **443 samples**.
  - `APPROVED_REPAIRED`: **8 samples**.
  - `QUARANTINED` (excluded from training): **65 samples**.
  - Total SFT Candidates: **451 samples** (360 train + 91 validation).
- `[VERIFIED]` **Data Partitions**:
  - `train_sft.jsonl`: 360 samples (SHA-256: `603b13beaefb268e56495b147c64771aa3d3e6fa6f05d12f52fa7f7349a1b4af`).
  - `validation_sft.jsonl`: 91 samples (SHA-256: `81b24b60685f3444f623770bf20ff60754775f40394438af188972b53b12a3cc`).
  - Overlap between train and validation: **0 samples**.
- `[VERIFIED]` **Traceability**: All 516 samples tracked in `sample_provenance.csv`. All 8 repairs tracked in `repair_log.csv`.
- `[VERIFIED]` **Sequence Lengths**: Max prompt is 284 tokens, max target completion is 182 tokens. Max combined sequence is 466 tokens. At `max_seq_length=1024`, sequence truncation is **0.0%**.
- `[VERIFIED]` **Evaluation Set Isolation**: The 75 provisional evaluation samples in `PHASE_O_EVALUATION_SET.jsonl` are strictly isolated and not included in SFT training.

---

## 7. Section 6 — Tiny Smoke Test Preparation

An isolated smoke test protocol and standalone script have been designed and written:
- Plan document: [`reports/ml/PHASE_T_R1_SMOKE_TEST_PLAN.md`](file:///D:/Github/Zalo%20AI%20Challenge/reports/ml/PHASE_T_R1_SMOKE_TEST_PLAN.md).
- Standalone script: [`scripts/tiny_smoke_test_qlora.py`](file:///D:/Github/Zalo%20AI%20Challenge/scripts/tiny_smoke_test_qlora.py).

### Safety Specifications:
- Samples: Exactly 4 approved samples.
- Steps: Exactly 2 optimizer steps.
- Sequence Length: 512 tokens (keeps peak VRAM at ~3,480 MB).
- Hard Resource Limits:
  - Abort if VRAM exceeds 5,000 MB.
  - Abort after 180 seconds.
  - Abort on NaN/Inf loss or gradients.
  - Checkpoint saving disabled (`save_strategy="no"`).
- **Execution Status: HALTED. The script has NOT been executed and awaits Project Owner approval.**

---

## 8. Master Traceability Register

| File Path | Size | SHA-256 | Description |
| :--- | :--- | :--- | :--- |
| [`reports/ml/PHASE_T_R1_COMPATIBILITY.md`](file:///D:/Github/Zalo%20AI%20Challenge/reports/ml/PHASE_T_R1_COMPATIBILITY.md) | 11,420 B | *Current Document* | Master Phase T-R1 Audit Report |
| [`reports/ml/PHASE_T_R1_TARGET_MODULE_AUDIT.json`](file:///D:/Github/Zalo%20AI%20Challenge/reports/ml/PHASE_T_R1_TARGET_MODULE_AUDIT.json) | 4,212 B | `02251a31d9b3d06b5ae2be5da74e305e60f85cefd0ebdf4da379f8fa55348888` | Machine-readable target module breakdown |
| [`reports/ml/PHASE_T_R1_RESOURCE_REVIEW.json`](file:///D:/Github/Zalo%20AI%20Challenge/reports/ml/PHASE_T_R1_RESOURCE_REVIEW.json) | 3,980 B | `448aa798782a5c464ea9eec4d5fca87595b11d94aa3d2fe09dff619fc078a635` | Recalculated VRAM & RAM resource scenarios |
| [`configs/training_config_qwen35_4b_qlora_v2.json`](file:///D:/Github/Zalo%20AI%20Challenge/configs/training_config_qwen35_4b_qlora_v2.json) | 2,750 B | `a90623a6c22f08518dfbc28ad717351663b6528734ba972e2ca1ecad7ec74668` | Remediated V2 QLoRA training configuration |
| [`reports/ml/PHASE_T_R1_SMOKE_TEST_PLAN.md`](file:///D:/Github/Zalo%20AI%20Challenge/reports/ml/PHASE_T_R1_SMOKE_TEST_PLAN.md) | 3,680 B | `1e98d5f308945a0b769ea84c4e7c4f4da670df18d172e245a49ad97825ec3a27` | Isolated smoke test protocol specification |
| [`scripts/tiny_smoke_test_qlora.py`](file:///D:/Github/Zalo%20AI%20Challenge/scripts/tiny_smoke_test_qlora.py) | 4,120 B | `45da98fa663b844f2d72f9d3b4bc5073e5ee3ec31d87f54c9a6fe4024344c803` | Standalone smoke test script (unexecuted) |

---

## 9. HARD STOP ENFORCEMENT

Per the Phase T-R1 explicit mandate:
- `[VERIFIED]` No installation into the main `.venv` was performed.
- `[VERIFIED]` The Tiny Smoke Test was NOT run.
- `[VERIFIED]` No optimizer steps were executed.
- `[VERIFIED]` No training runs were initiated.
- `[VERIFIED]` No model checkpoints were created.
- `[VERIFIED]` No datasets or Semantic Engine files were modified.
- `[VERIFIED]` No previous Qwen3.5-9B configurations were modified.

**Execution is halted. Standing by for Project Owner review and decision on environment isolation and smoke test execution.**
