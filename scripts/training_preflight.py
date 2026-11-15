# -*- coding: utf-8 -*-
"""
Training Preflight Check for DataMate Qwen3.5-9B QLoRA SFT.
Checks Python version, CUDA availability, package versions, and VRAM feasibility.
"""
import sys
import os
import json

def check_env():
    results = {
        "python_version": sys.version,
        "python_ok": sys.version_info >= (3, 10),
        "torch_available": False,
        "cuda_available": False,
        "device_name": None,
        "vram_total_mb": 0,
        "vram_free_mb": 0,
        "packages": {},
        "feasibility": "UNKNOWN",
        "blocking_reasons": []
    }

    # 1. PyTorch & CUDA
    try:
        import torch
        results["torch_available"] = True
        results["packages"]["torch"] = torch.__version__
        if torch.cuda.is_available():
            results["cuda_available"] = True
            results["device_name"] = torch.cuda.get_device_name(0)
            vram_bytes = torch.cuda.get_device_properties(0).total_memory
            results["vram_total_mb"] = round(vram_bytes / (1024 * 1024), 2)
            results["vram_free_mb"] = round(torch.cuda.mem_get_info()[0] / (1024 * 1024), 2)
        else:
            results["blocking_reasons"].append("CUDA is not available in PyTorch build.")
    except ImportError:
        results["blocking_reasons"].append("PyTorch is not installed.")

    # 2. Transformers, PEFT, BitsAndBytes, TRL, Flash-Attn
    pkgs = ["transformers", "peft", "bitsandbytes", "trl", "flash_attn", "accelerate"]
    for p in pkgs:
        try:
            mod = __import__(p)
            ver = getattr(mod, "__version__", "installed")
            results["packages"][p] = ver
        except ImportError:
            results["packages"][p] = None
            if p in ["transformers", "peft", "bitsandbytes", "trl"]:
                results["blocking_reasons"].append(f"Missing required training package: {p}")

    # 3. Hardware Feasibility Calculation
    # Qwen3.5-9B NF4:
    # 9B * 0.5 bytes = ~4.5 GB base weights in 4-bit.
    # LoRA adapters: ~0.2 GB.
    # Optimizer states (AdamW for LoRA): ~0.4 GB.
    # Activation cache & KV (seq_len 2048, batch 1): ~2.5 GB.
    # Minimum total VRAM required: ~7.6 - 8.5 GB.
    vram_mb = results["vram_total_mb"]
    if vram_mb > 0:
        if vram_mb < 7500:
            results["feasibility"] = "LOCAL_HARDWARE_CONSTRAINED_OOM"
            results["blocking_reasons"].append(
                f"Local GPU VRAM ({vram_mb} MB) is below the minimum required ~8,000 MB for Qwen3.5-9B QLoRA. "
                "Local training will encounter Out-Of-Memory (OOM)."
            )
        else:
            results["feasibility"] = "FEASIBLE_LOCAL"
    else:
        results["feasibility"] = "NO_GPU"

    return results

if __name__ == "__main__":
    res = check_env()
    print(json.dumps(res, indent=2))
