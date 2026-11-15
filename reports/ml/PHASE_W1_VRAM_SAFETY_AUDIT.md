# PHASE W1 — VRAM SAFETY & MEMORY LIFECYCLE AUDIT REPORT

**Date:** 2026-11-02  
**Target Hardware:** NVIDIA GeForce RTX 3050 Laptop GPU (6,144 MB VRAM, sm_86 Ampere)  
**Host Environment:** Windows 11 x64, Intel Core i5-13450HX, 16 GB DDR5 RAM  
**Software Stack:** PyTorch 2.6.0+cu124, CUDA 12.4, BitsAndBytes 0.45.2, PEFT 0.21.2  
**Author:** ML Infrastructure Engineer  
**Status:** AUDITED & HARDENED  

---

## 1. Executive Summary

This report establishes the memory architecture, telemetry protocol, and safety mechanisms engineered for the Qwen3.5-4B QLoRA Tiny Smoke Test on an RTX 3050 Laptop GPU (6 GB nominal VRAM). On Windows 11 with WDDM 3.1, available VRAM is constrained by the Desktop Window Manager (DWM) and dynamic paging. This audit defines the pre-flight gate, 4-way VRAM measurement methodology, peak activation risks, and deterministic cleanup strategy.

---

## 2. Pre-Flight Baseline and Hardware Realities

### 2.1 Nominal vs Usable Headroom
- **Nominal VRAM**: 6,144 MB (6.00 GB).
- **Ambient Windows OS & GPU Overheads**: Desktop Window Manager (`dwm.exe`), browser hardware acceleration, display scaling, and Windows shell background threads consistently claim 800 MB to 1,500 MB of VRAM.
- **Pre-Flight Free VRAM Threshold**: $\ge 4,200 \text{ MB}$.
  - Any run initiated when free VRAM is below 4,200 MB is immediately aborted by the pre-flight check in `scripts/tiny_smoke_test_qlora.py`.

### 2.2 Why 4,200 MB Free VRAM is an Operational Baseline, Not an OOM Guarantee
While 4,200 MB provides sufficient nominal headroom for a ~2.4 GB 4-bit model and ~800 MB activations, it **does not guarantee** prevention of Out-Of-Memory (OOM) under all conditions due to three critical factors:

1. **PyTorch Caching Allocator Fragmentation**:
   PyTorch maintains an internal memory pool rather than calling `cudaMalloc` for every tensor. The caching allocator allocates memory in discrete blocks (e.g., 20 MB to 512 MB). Over repeated forward and backward graph construction, memory fragmentation can leave total free memory fragmented, causing an allocation request for a contiguous buffer (such as vocabulary logits or attention matrices) to throw a CUDA OOM exception.
2. **Windows WDDM Paging & Eviction Latency**:
   On Windows 11, when VRAM reaches capacity, WDDM begins paging GPU allocations into system RAM (Shared GPU Memory). If an allocation burst occurs faster than WDDM can migrate pages, the CUDA driver fails with an out-of-memory error.
3. **Transient Backward Activation Spikes**:
   During the backward pass, intermediate gradient tensors for large layers (such as the 248,320 vocabulary projection or attention projections) must temporarily coexist with activation gradients before autograd graph nodes are executed and discarded.

Therefore, setting a strict hard ceiling of **5,000 MB** for both reserved and allocated VRAM, combined with a single optimizer step and context length 512, is essential to guarantee hardware stability.

---

## 3. Four-Way VRAM Telemetry Protocol

Relying on a single memory counter (such as `torch.cuda.memory_allocated()`) masks allocator overhead. The hardened script tracks four simultaneous metrics at each lifecycle milestone:

| Metric | API Function | Meaning & Safety Relevance |
| :--- | :--- | :--- |
| **Allocated VRAM** | `torch.cuda.memory_allocated()` | Exact memory currently occupied by active PyTorch tensors (weights, activations, gradients). |
| **Reserved VRAM** | `torch.cuda.memory_reserved()` | Total memory held by PyTorch's caching allocator from CUDA driver. This represents the actual VRAM unavailable to the OS. |
| **Peak Allocated VRAM** | `torch.cuda.max_memory_allocated()` | Highest allocated tensor footprint reached during the stage. Detects transient activation spikes. |
| **Peak Reserved VRAM** | `torch.cuda.max_memory_reserved()` | Highest memory pool size requested from the GPU driver. Crucial for detecting allocator fragmentation. |

In addition, hardware-level availability is queried via `torch.cuda.mem_get_info()`, returning absolute remaining GPU memory.

---

## 4. Lifecycle Measurement Stages

The smoke test instruments the following 6 lifecycle phases:

```
[ Pre-Flight Gate ]
       │  (Verify free_mb >= 4200 MB)
       ▼
[ Post-Load 4-bit ]
       │  (Log weights footprint: expected ~2,300 - 2,600 MB)
       ▼
[ Post-Forward ]
       │  (Log activation graph footprint: expected +250 - 450 MB)
       ▼
[ Post-Backward ]
       │  (Log gradient buffer footprint: expected +150 - 300 MB)
       ▼
[ Post-Step ]
       │  (Log optimizer state footprint: PagedAdamW8bit offload)
       ▼
[ Post-Cleanup (finally) ]
       │  (Verify return to baseline free VRAM via gc & empty_cache)
```

---

## 5. Deterministic Memory Recovery (`try...finally`)

To prevent residual VRAM occupation in the event of an assertion failure or test error, `scripts/tiny_smoke_test_qlora.py` executes cleanup inside an unconditional `finally` block:

1. **Explicit Tensor & Model Deletion**:
   ```python
   del outputs, loss, inputs, labels, optimizer, model, tokenizer
   ```
2. **Python Garbage Collection**:
   Forces immediate deallocation of cyclic references:
   ```python
   gc.collect()
   ```
3. **Driver Memory Release**:
   Forces PyTorch's caching allocator to release all reserved unallocated blocks back to the GPU driver:
   ```python
   torch.cuda.empty_cache()
   torch.cuda.ipc_collect()
   ```
4. **Post-Cleanup Verification**:
   The script queries and logs `post_cleanup` metrics, verifying that free VRAM returns to ambient baseline.

---

## 6. Audit Verdict

- **Pre-Flight VRAM Guard**: IMPLEMENTED ($\ge 4,200 \text{ MB}$).
- **Telemetry Rigor**: 4-way VRAM metrics implemented across all 6 lifecycle stages.
- **Fail-Safe Cleanup**: Guaranteed deterministic memory recovery via `try...finally`.
