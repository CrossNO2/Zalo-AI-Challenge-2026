# PHASE T-R1: ISOLATED TINY SMOKE TEST PROTOCOL & PLAN

**Project:** DataMate — Zalo AI Challenge  
**Evaluation Role:** Principal ML Engineer & Training Safety Architect  
**Repository:** `D:\Github\Zalo AI Challenge`  
**Execution Date:** 2026-11-02  
**Execution Status:** STOPPED — AWAITING EXPLICIT PROJECT OWNER APPROVAL  

---

## 1. Objective & Purpose

The Tiny Smoke Test is an **isolated hardware compatibility and sanity check**. Its sole objective is to verify that the PyTorch, CUDA, Transformers, BitsAndBytes, and PEFT stack can successfully:
1. Load `Qwen/Qwen3.5-4B` in 4-bit NF4 without crashing.
2. Initialize LoRA adapters across both standard attention and Gated DeltaNet linear attention projections.
3. Compute a forward pass on real DataMate prompt-response pairs.
4. Compute backward gradients and perform an optimizer update without NaN/Inf loss or CUDA illegal memory access.
5. Confirm that Peak VRAM stays comfortably below the 5,000 MB safety threshold.

> [!WARNING]
> This smoke test is strictly NOT a model training run, NOT a quality benchmark, and does NOT generate a reusable or deployable model checkpoint. No optimizer steps shall be run until the Project Owner explicitly approves execution.

---

## 2. Test Configuration & Resource Limits

| Parameter | Smoke Test Setting | Full Training Setting | Rationale |
| :--- | :--- | :--- | :--- |
| **Dataset Size** | **4 samples** | 360 samples | Minimal set covering revenue, cancel, ranking, unanswerable |
| **Optimizer Steps** | **2 steps** | ~90 steps / 4 epochs | Validates step 1 and step 2 weight updates |
| **Batch Size** | **1** | 1 | Minimal activation footprint |
| **Gradient Accumulation** | **1** | 16 | Immediate backward pass execution on every sample |
| **Max Sequence Length** | **512 tokens** | 1024 tokens | Limits cross-entropy logits buffer to ~254 MB |
| **Optimizer** | `paged_adamw_8bit` | `paged_adamw_8bit` | Paging safety on Windows |
| **Gradient Checkpointing**| `true` (`use_reentrant: false`) | `true` | Matches full training architecture |
| **Target Modules** | Full 12 linear projection types | Full 12 types | Complete architecture verification |
| **VRAM Abort Ceiling** | **5,000 MB** | 5,500 MB | Immediate hard kill if VRAM spikes |
| **Execution Timeout** | **180 seconds** | N/A | Failsafe against infinite loops |
| **Checkpoint Saving** | **DISABLED (`save_strategy="no"`)** | Enabled per epoch | Zero disk clutter or checkpoint generation |

---

## 3. Step-by-Step Verification Protocol

```
[Phase 1: Environment & CUDA Check]
  │  Verify device 0 is RTX 3050 Laptop GPU (6GB).
  │  Record baseline idle VRAM (must be < 1,000 MB).
  ▼
[Phase 2: Model Loading in 4-bit NF4]
  │  Load Qwen/Qwen3.5-4B using BitsAndBytesConfig(load_in_4bit=True, bnb_4bit_quant_type="nf4").
  │  Verify base parameters are in torch.uint8 / 4-bit representation.
  │  Record VRAM: Must be between 2,200 MB and 2,600 MB.
  ▼
[Phase 3: Gradient Checkpointing & LoRA Attachment]
  │  Call model.enable_input_require_grads().
  │  Attach LoraConfig with target_modules = [q_proj, k_proj, v_proj, o_proj, gate_proj, up_proj, down_proj, in_proj_qkv, in_proj_z, in_proj_b, in_proj_a, out_proj].
  │  Verify trainable parameters count (~28M parameters, ~0.7% of backbone).
  ▼
[Phase 4: Forward Pass Execution (Step 1)]
  │  Feed Sample 1 (s_q_674d53d4124d - gross revenue).
  │  Compute causal language modeling loss.
  │  Assert loss is finite: math.isfinite(loss.item()) and loss.item() > 0.
  ▼
[Phase 5: Backward Pass & Gradient Verification]
  │  Execute loss.backward().
  │  Assert all adapter parameter gradients (.grad) are non-null, finite, and have non-zero norm.
  ▼
[Phase 6: Optimizer Step (Step 1 & Step 2)]
  │  Execute optimizer.step() and optimizer.zero_grad().
  │  Repeat forward/backward for Sample 2.
  │  Execute second optimizer.step().
  │  Assert loss decreases or remains stable.
  ▼
[Phase 7: Resource Accounting & Teardown]
  │  Record peak VRAM allocation via torch.cuda.max_memory_allocated().
  │  Delete model and optimizer tensors.
  │  Call torch.cuda.empty_cache().
  │  Verify VRAM returns to baseline.
```

---

## 4. Hard Stop Enforcement

- Script preparation: [`scripts/tiny_smoke_test_qlora.py`](file:///D:/Github/Zalo%20AI%20Challenge/scripts/tiny_smoke_test_qlora.py) is drafted as a standalone executable.
- **Execution prohibition**: The script has NOT been executed and will NOT be executed until the Project Owner provides explicit authorization.
