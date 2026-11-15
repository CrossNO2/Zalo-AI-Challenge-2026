# PHASE U-R4: VRAM GUARD ARCHITECTURE AUDIT

**Project:** DataMate — Zalo AI Challenge  
**Role:** Principal ML Infrastructure Engineer  
**Script Audited:** `scripts/tiny_smoke_test_qlora.py`  
**Target Hardware:** NVIDIA GeForce RTX 3050 Laptop GPU (6144 MB Nominal VRAM, sm_86)  
**Date:** 2026-11-02  
**Audit Outcome:** VRAM_GUARD_DEFICIENCIES_IDENTIFIED  

---

## 1. Executive Summary

A critical audit of the VRAM protection mechanisms implemented in `scripts/tiny_smoke_test_qlora.py` was conducted. While the script implements basic post-load and post-step memory assertions against a static `HARD_VRAM_LIMIT_MB = 5000` ceiling, the guard mechanism contains several systemic vulnerabilities:
1. It measures only `max_memory_allocated()`, completely ignoring `max_memory_reserved()`.
2. It lacks baseline ambient VRAM pre-flight checks before model weights are loaded.
3. It does not monitor VRAM between forward and backward passes.
4. It lacks exception handling and cleanup (`try...finally`, `del model`, `torch.cuda.empty_cache()`), leaving tensors pinned in GPU memory upon failure.
5. **The 5000 MB threshold does NOT guarantee immunity from CUDA OOM**, particularly under Windows WDDM.

---

## 2. Detailed Technical Findings

### 2.1 VRAM Inspection Timing
- **Check 1 (Line 64–67):** Executed immediately after `AutoModelForCausalLM.from_pretrained()`.
- **Check 2 (Line 127–130):** Executed at the conclusion of each sample iteration, **after** forward pass, loss calculation, backward pass, and `optimizer.step()`.
- **Check 3 (Line 133):** Logged once at the end of the script.

### 2.2 Baseline Pre-Flight Check (Omission)
- **Status:** **NOT PERFORMED**.
- In Line 42, the script calls `torch.cuda.reset_peak_memory_stats()`. However, it does not query ambient VRAM consumed by external Windows processes (Desktop Window Manager, browsers, Discord, GPU background tasks).
- If background processes already consume 1.5–2.0 GB of VRAM, the script proceeds blindly to load the 4-bit model, leading to an immediate out-of-memory crash.

### 2.3 Intra-Step Timing (Forward vs. Backward)
- **Status:** **NOT PERFORMED**.
- Between `outputs = model(**inputs, labels=labels)` and `loss.backward()`, intermediate activations are stored in memory. Peak activation memory is neither measured nor checked before triggering backpropagation. Memory is only queried after `optimizer.step()` has already completed.

### 2.4 Cleanup & Exception Handling
- **Status:** **ABSENT**.
- In Lines 67 and 130, if memory exceeds 5000 MB, the script raises `raise MemoryError(...)`.
- There is **no `try...finally` block**, no explicit `del model`, `del optimizer`, or `torch.cuda.empty_cache()` / `gc.collect()`.
- On Windows WDDM, uncollected CUDA tensors remain pinned until the Python interpreter process terminates, preventing subsequent recovery attempts.

### 2.5 Allocated vs. Reserved Memory Metric
- **Status:** **INCOMPLETE METRIC**.
- In Lines 20–27:
  ```python
  def get_vram_used_mb() -> float:
      try:
          import torch
          if torch.cuda.is_available():
              return torch.cuda.max_memory_allocated() / (1024 * 1024)
      except Exception:
          pass
      return 0.0
  ```
- The function only reports `max_memory_allocated()`.
- **Why this is critical:** PyTorch's caching allocator reserves memory blocks from CUDA in chunks (`torch.cuda.max_memory_reserved()`). Due to memory fragmentation, reserved memory can easily be 500 MB to 1500 MB higher than allocated memory. A hard CUDA OOM occurs when `reserved_memory` reaches the physical limit, even if `allocated_memory` is well below 5000 MB.

---

## 3. Why the 5000 MB Threshold is NOT an OOM Guarantee

Claiming that `HARD_VRAM_LIMIT_MB = 5000` provides guaranteed protection against OOM on a 6GB (6144 MB) GPU is technically invalid for five reasons:

1. **Ambient WDDM Overhead:** Under Windows 11, the WDDM desktop compositor, display subsystem, and background applications consume an ambient baseline of 600 MB to 1200 MB of VRAM. If ambient VRAM is 1200 MB, adding 5000 MB allocated requires $1200 + 5000 = 6200 \text{ MB} > 6144 \text{ MB}$.
2. **Windows WDDM Shared Memory Paging:** When VRAM allocation exceeds dedicated GPU memory on Windows, WDDM does not always crash immediately; instead, it pages tensors into system RAM across PCIe. This causes training throughput to collapse by 50x–100x without raising a Python exception.
3. **Allocator Fragmentation:** Small intermediate tensor allocations during attention computation create uncoalesced memory blocks. `max_memory_reserved()` may exceed 6000 MB while `max_memory_allocated()` reads 4500 MB.
4. **Transient Activation Spikes:** During the backward pass of hybrid attention (combining full softmax attention and Gated DeltaNet state updates), instantaneous gradient allocations can spike VRAM by several hundred megabytes for microseconds before being deallocated.
5. **Driver Context Size:** The CUDA driver and runtime context itself requires approximately 250–350 MB of VRAM just to initialize.

---

## 4. Hardening Recommendations for Phase V

Prior to executing the Tiny Smoke Test in Phase V, `scripts/tiny_smoke_test_qlora.py` should incorporate:
1. **Pre-flight Check:** Query `torch.cuda.mem_get_info()` before loading weights. Require at least 4200 MB of *free* VRAM before proceeding.
2. **Dual Telemetry:** Record both `torch.cuda.max_memory_allocated()` AND `torch.cuda.max_memory_reserved()`.
3. **Deterministic Cleanup:** Wrap the test in `try...finally` with `del model`, `del optimizer`, `gc.collect()`, and `torch.cuda.empty_cache()`.
4. **Dynamic Ceiling:** Base the abort condition on `torch.cuda.memory_reserved() > 5200 MB` or free VRAM $< 500 \text{ MB}$.
