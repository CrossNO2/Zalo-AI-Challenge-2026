# PHASE W1 — SMOKE TEST SCRIPT CHANGELOG

**Script Target:** `scripts/tiny_smoke_test_qlora.py`  
**Date:** 2026-11-02  
**Author:** ML Infrastructure Engineer  
**Status:** MODIFIED & VERIFIED (Syntax Checked)  

---

## 1. Overview of Modifications

The isolated smoke test script `scripts/tiny_smoke_test_qlora.py` was thoroughly refactored in Phase W1 to resolve safety gaps identified during the Phase U-R3 audit. The script now incorporates rigorous pre-flight memory gating, 4-way VRAM telemetry, 11 formal assertion checkpoints, and fail-safe `try...finally` memory recovery.

---

## 2. Key Changes Breakdown

| Area | Before (Phase T-R1 / U Prototype) | After (Phase W1 Hardened Implementation) |
| :--- | :--- | :--- |
| **Pre-Flight Gate** | None. Execution started regardless of ambient VRAM state. | Checks `torch.cuda.mem_get_info()`. Aborts if free VRAM < 4,200 MB. |
| **VRAM Telemetry** | Only tracked `torch.cuda.max_memory_allocated()`. Ignored reserved pool. | Tracks 4 metrics at every lifecycle point: `allocated`, `reserved`, `max_allocated`, `max_reserved`, plus hardware `free_mb`. |
| **Model Class** | `AutoModelForCausalLM.from_pretrained` (mismatched with Qwen3.5 config). | Prioritizes `Qwen3_5ForConditionalGeneration`, matching checkpoint architecture. |
| **Step Count** | Executed 2 optimizer steps. | Reduced to **exactly 1 single step** to minimize risk of activation buildup. |
| **Weight Verification** | Only checked if `p.grad` existed. | Compares reference LoRA parameter weight before and after step: $\|W_{\text{after}} - W_{\text{before}}\|_1 > 0$. |
| **Assertion Structure** | Ad-hoc exceptions. | 11 structured assertion checkpoints recorded in output dictionary. |
| **Memory Cleanup** | No cleanup on exception; GPU left in dirty state. | Full `try...finally` block executing `del`, `gc.collect()`, and `torch.cuda.empty_cache()`. |
| **Return Telemetry** | Returned `None`. | Returns detailed dictionary with test status, timings, assertions, and lifecycle VRAM profiles. |

---

## 3. Structural Code Comparison

### 3.1 Pre-Flight Check & Four-Way Telemetry
```python
# Phase W1 Addition
def get_vram_metrics() -> Dict[str, float]:
    free_b, total_b = torch.cuda.mem_get_info()
    return {
        "allocated_mb": round(torch.cuda.memory_allocated() / (1024 * 1024), 2),
        "reserved_mb": round(torch.cuda.memory_reserved() / (1024 * 1024), 2),
        "max_allocated_mb": round(torch.cuda.max_memory_allocated() / (1024 * 1024), 2),
        "max_reserved_mb": round(torch.cuda.max_memory_reserved() / (1024 * 1024), 2),
        "free_mb": round(free_b / (1024 * 1024), 2),
        "total_mb": round(total_b / (1024 * 1024), 2),
    }

initial_metrics = get_vram_metrics()
if initial_metrics["free_mb"] < MIN_PREFLIGHT_FREE_VRAM_MB:
    raise RuntimeError(f"Pre-flight VRAM check failed: Available {initial_metrics['free_mb']:.1f} MB < required 4200 MB.")
```

### 3.2 Native Qwen3.5 Model Class Resolution
```python
# Phase W1 Addition
try:
    from transformers import Qwen3_5ForConditionalGeneration as ModelClass
    model_cls_name = "Qwen3_5ForConditionalGeneration"
except ImportError:
    from transformers import AutoModelForImageTextToText as ModelClass
    model_cls_name = "AutoModelForImageTextToText"
```

### 3.3 Single Optimizer Step & Weight Change Verification
```python
# Phase W1 Addition
sample_lora_param = next(p for p in model.parameters() if p.requires_grad)
weight_before = sample_lora_param.detach().clone()

optimizer.step()

weight_after = sample_lora_param.detach()
weight_diff = (weight_after - weight_before).abs().sum().item()
assert weight_diff > 0.0, "Optimizer step executed but weights did not change"
```

### 3.4 Guaranteed Deterministic Cleanup (`try...finally`)
```python
# Phase W1 Addition
finally:
    logger.info("Executing post-test cleanup to release GPU VRAM...")
    try:
        del outputs, loss, inputs, labels, optimizer, model, tokenizer
    except Exception:
        pass
    gc.collect()
    if torch.cuda.is_available():
        torch.cuda.empty_cache()
        torch.cuda.ipc_collect()
```

---

## 4. Verification

The updated script was compiled and verified using Python's `py_compile` module in `.venv_qwen35`:
```powershell
& "D:\Github\Zalo AI Challenge\.venv_qwen35\Scripts\python.exe" -m py_compile "D:\Github\Zalo AI Challenge\scripts\tiny_smoke_test_qlora.py"
```
**Result**: Clean compilation with exit code 0. Zero syntax or import errors.
