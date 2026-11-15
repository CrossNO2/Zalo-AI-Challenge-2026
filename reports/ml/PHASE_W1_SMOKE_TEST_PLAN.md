# PHASE W1 — TINY QLORA SMOKE TEST EXECUTION PLAN

**Target Execution Phase:** Phase W2  
**Target Model:** `Qwen/Qwen3.5-4B`  
**Execution Environment:** `.venv_qwen35` (PyTorch 2.6.0+cu124, Transformers 5.22.1, PEFT 0.21.2, BitsAndBytes 0.45.2)  
**Target Hardware:** NVIDIA GeForce RTX 3050 Laptop GPU (6,144 MB VRAM, sm_86 Ampere), Intel Core i5-13450HX, 16 GB DDR5 RAM, Windows 11 x64  
**Author:** ML Infrastructure Engineer  
**Status:** READY FOR OWNER APPROVAL  

---

## 1. Objectives & Scope

The purpose of the Tiny QLoRA Smoke Test is to conclusively prove that the local hardware and software environment can train `Qwen/Qwen3.5-4B` using QLoRA 4-bit NF4 without runtime exceptions, kernel incompatibilities, or Out-Of-Memory (OOM) crashes.

### Approved Scope Boundary
- **Batch Size**: 1
- **Gradient Accumulation**: 1
- **Sequence Length**: Max 512 tokens
- **Optimizer Steps**: Exactly 1 step
- **Data Source**: A single synthetic structured query sample (no production dataset accessed)
- **Execution Script**: `scripts/tiny_smoke_test_qlora.py`

---

## 2. Hardware Safety Guardrails

| Safety Parameter | Value | Enforcement Mechanism |
| :--- | :--- | :--- |
| **Pre-Flight Free VRAM Threshold** | $\ge 4,200 \text{ MB}$ | Hard check before model initialization via `torch.cuda.mem_get_info()`. |
| **Hard VRAM Ceiling** | $\le 5,000 \text{ MB}$ | Continuous monitoring of `memory_reserved` and `memory_allocated`. |
| **Execution Timeout** | 180 seconds | Watchdog timer across execution. |
| **Cleanup Protocol** | `try...finally` | Guaranteed `del`, `gc.collect()`, `torch.cuda.empty_cache()` execution. |

---

## 3. Synthetic Test Sample

To isolate training mechanics from dataset loading dependencies, the smoke test utilizes an isolated synthetic prompt formatted with Qwen ChatML syntax:

```text
<|im_start|>system
You are DataMate.<|im_end|>
<|im_start|>user
Doanh thu hom qua?<|im_end|>
<|im_start|>assistant
{"intent":"METRIC_AGGREGATE"}<|im_end|>
```

Tokenized length: ~35 tokens (well within the 512 token context window limit).

---

## 4. Eleven Assertion Checkpoints

The smoke test must pass all eleven sequential checkpoints to receive a passing grade:

```
[ Checkpoint 1: Tokenizer Loaded ]
              │
[ Checkpoint 2: Base Model Loaded (4-bit NF4) ]
              │
[ Checkpoint 3: Linear4bit Layers Verified ]
              │
[ Checkpoint 4: LoRA Adapter Attached (12 modules) ]
              │
[ Checkpoint 5: Trainable Parameters > 0 ]
              │
[ Checkpoint 6: Forward Pass Successful ]
              │
[ Checkpoint 7: Loss Is Finite (Not NaN / Inf) ]
              │
[ Checkpoint 8: Backward Pass Successful ]
              │
[ Checkpoint 9: Gradients Exist, Finite & Non-Zero ]
              │
[ Checkpoint 10: Optimizer Step Updates Parameter Weights ]
              │
[ Checkpoint 11: Peak VRAM Remains Under 5,000 MB ]
```

### Detailed Checkpoint Criteria

1. **`1_tokenizer_loaded`**:
   `AutoTokenizer.from_pretrained("Qwen/Qwen3.5-4B")` instantiates without error and produces valid vocabulary mappings.
2. **`2_model_loaded_nf4`**:
   `Qwen3_5ForConditionalGeneration` instantiates on `cuda:0` with `BitsAndBytesConfig(load_in_4bit=True, bnb_4bit_quant_type="nf4", bnb_4bit_use_double_quant=True, bnb_4bit_compute_dtype=torch.float16)`.
3. **`3_linear4bit_verified`**:
   At least one `bitsandbytes.nn.Linear4bit` instance exists in `model.modules()`.
4. **`4_lora_attached`**:
   `peft.get_peft_model` injects LoRA adapters across all 12 target modules:
   `["q_proj", "k_proj", "v_proj", "o_proj", "gate_proj", "up_proj", "down_proj", "in_proj_qkv", "in_proj_z", "in_proj_b", "in_proj_a", "out_proj"]`.
5. **`5_trainable_params_verified`**:
   $\sum \text{numel}(p) \text{ for } p \in \text{model.parameters}() \text{ if } p.\text{requires\_grad} > 0$.
6. **`6_forward_pass_ok`**:
   `model(**inputs, labels=labels)` executes and returns an output object containing `.loss`.
7. **`7_loss_finite`**:
   `math.isfinite(loss.item()) == True`.
8. **`8_backward_pass_ok`**:
   `loss.backward()` executes without CUDA kernel errors or graph disconnection.
9. **`9_gradients_valid`**:
   Every trainable parameter has a valid, non-None, finite gradient tensor (`torch.isfinite(p.grad).all() == True`), and at least one gradient tensor has non-zero values.
10. **`10_optimizer_step_updated_weights`**:
    `PagedAdamW8bit` executes `optimizer.step()`. A captured reference LoRA parameter exhibits a positive L1 weight change: $\|W_{\text{after}} - W_{\text{before}}\|_1 > 0$.
11. **`11_vram_within_limit`**:
    Throughout all stages (post-load, post-forward, post-backward, post-step), peak reserved VRAM and peak allocated VRAM remain $\le 5,000.0 \text{ MB}$.

---

## 5. Execution Invocation (Reserved for Phase W2)

When authorized by the Project Owner, execution will be triggered via PowerShell in `.venv_qwen35`:

```powershell
& "D:\Github\Zalo AI Challenge\.venv_qwen35\Scripts\python.exe" -c "
import sys; sys.path.insert(0, 'D:\\Github\\Zalo AI Challenge');
from scripts.tiny_smoke_test_qlora import run_tiny_smoke_test;
res = run_tiny_smoke_test();
print(res)
"
```

---

## 6. Hard Stop Commitment

**Zero execution permitted during Phase W1.** Neither model weight downloading nor test execution shall occur until explicit approval is granted by the Project Owner.
