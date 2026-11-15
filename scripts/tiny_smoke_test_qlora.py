# -*- coding: utf-8 -*-
"""
Isolated Tiny Smoke Test Script for Qwen3.5-4B QLoRA.
DO NOT RUN WITHOUT EXPLICIT OWNER APPROVAL.

Prepared per Phase W1 for Phase W2 execution.
Verifies loading, 4-bit NF4 quantization, LoRA target module injection,
forward pass, finite loss, backward pass, gradient flow, single optimizer step,
and VRAM footprint within strict hardware safety limits.
"""
import os
import sys
import gc
import time
import math
import json
import logging
from typing import Dict, Any, List

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger("SmokeTest")

# Hardware & Execution Safety Constraints (RTX 3050 Laptop GPU 6GB)
HARD_VRAM_LIMIT_MB = 5000.0         # Absolute ceiling for reserved/allocated memory
MIN_PREFLIGHT_FREE_VRAM_MB = 4200.0 # Required free VRAM before execution start
TIMEOUT_SECONDS = 180               # Timeout threshold for the entire test
TARGET_MODULES = [
    "q_proj", "k_proj", "v_proj", "o_proj",
    "gate_proj", "up_proj", "down_proj",
    "in_proj_qkv", "in_proj_z", "in_proj_b", "in_proj_a", "out_proj"
]

def get_vram_metrics() -> Dict[str, float]:
    """Capture full 4-way VRAM metrics plus device availability."""
    try:
        import torch
        if torch.cuda.is_available():
            free_b, total_b = torch.cuda.mem_get_info()
            return {
                "allocated_mb": round(torch.cuda.memory_allocated() / (1024 * 1024), 2),
                "reserved_mb": round(torch.cuda.memory_reserved() / (1024 * 1024), 2),
                "max_allocated_mb": round(torch.cuda.max_memory_allocated() / (1024 * 1024), 2),
                "max_reserved_mb": round(torch.cuda.max_memory_reserved() / (1024 * 1024), 2),
                "free_mb": round(free_b / (1024 * 1024), 2),
                "total_mb": round(total_b / (1024 * 1024), 2),
            }
    except Exception as exc:
        logger.warning(f"Could not read VRAM metrics: {exc}")
    return {
        "allocated_mb": 0.0,
        "reserved_mb": 0.0,
        "max_allocated_mb": 0.0,
        "max_reserved_mb": 0.0,
        "free_mb": 0.0,
        "total_mb": 0.0,
    }

def run_tiny_smoke_test(repo_root: str = "") -> Dict[str, Any]:
    """
    Executes the hardened 1-step Qwen3.5-4B QLoRA Tiny Smoke Test.
    Enforces 11 assertion checkpoints and strict try...finally memory recovery.
    """
    logger.info("Initializing Phase W1 hardened Tiny Smoke Test for Qwen3.5-4B QLoRA...")
    t_start = time.perf_counter()
    results: Dict[str, Any] = {
        "assertions_passed": [],
        "assertions_failed": [],
        "vram_lifecycle": {},
        "status": "NOT_STARTED",
        "duration_seconds": 0.0,
    }

    import torch
    device = torch.device("cuda:0" if torch.cuda.is_available() else "cpu")
    if device.type != "cuda":
        raise RuntimeError("CUDA device not found! Smoke test requires local NVIDIA GPU.")

    device_name = torch.cuda.get_device_name(0)
    logger.info(f"Target GPU Device: {device_name}")

    # =========================================================================
    # PRE-FLIGHT SAFETY CHECK
    # =========================================================================
    initial_metrics = get_vram_metrics()
    results["vram_lifecycle"]["pre_flight"] = initial_metrics
    logger.info(f"Pre-flight VRAM: Free={initial_metrics['free_mb']} MB, Total={initial_metrics['total_mb']} MB, "
                f"Allocated={initial_metrics['allocated_mb']} MB, Reserved={initial_metrics['reserved_mb']} MB")

    if initial_metrics["free_mb"] < MIN_PREFLIGHT_FREE_VRAM_MB:
        msg = (f"Pre-flight VRAM check failed: Available {initial_metrics['free_mb']:.1f} MB < "
               f"operational baseline {MIN_PREFLIGHT_FREE_VRAM_MB:.1f} MB. "
               f"Please close background applications consuming VRAM before proceeding.")
        logger.error(msg)
        results["status"] = "FAIL_PREFLIGHT_VRAM"
        raise RuntimeError(msg)

    # Initialize variables for cleanup
    tokenizer = None
    model = None
    optimizer = None
    inputs = None
    labels = None
    outputs = None
    loss = None

    try:
        from transformers import AutoTokenizer, BitsAndBytesConfig
        from peft import LoraConfig, get_peft_model, TaskType
        from bitsandbytes.optim import PagedAdamW8bit
        import bitsandbytes as bnb

        # Attempt to import specific native Qwen3.5 class, fallback to AutoModelForImageTextToText / AutoModelForCausalLM
        try:
            from transformers import Qwen3_5ForConditionalGeneration as ModelClass
            model_cls_name = "Qwen3_5ForConditionalGeneration"
        except ImportError:
            try:
                from transformers import AutoModelForImageTextToText as ModelClass
                model_cls_name = "AutoModelForImageTextToText"
            except ImportError:
                from transformers import AutoModelForCausalLM as ModelClass
                model_cls_name = "AutoModelForCausalLM"

        logger.info(f"Selected model loading class: {model_cls_name}")

        model_id = "Qwen/Qwen3.5-4B"

        # ---------------------------------------------------------------------
        # ASSERTION 1: Tokenizer Loading
        # ---------------------------------------------------------------------
        logger.info(f"Checkpoint 1: Loading tokenizer from {model_id}...")
        tokenizer = AutoTokenizer.from_pretrained(model_id, trust_remote_code=True)
        assert tokenizer is not None, "Assertion 1 Failed: Tokenizer is None"
        results["assertions_passed"].append("1_tokenizer_loaded")
        logger.info("Assertion 1 Passed: Tokenizer loaded successfully.")

        # ---------------------------------------------------------------------
        # ASSERTION 2: 4-bit NF4 Model Loading
        # ---------------------------------------------------------------------
        bnb_config = BitsAndBytesConfig(
            load_in_4bit=True,
            bnb_4bit_quant_type="nf4",
            bnb_4bit_use_double_quant=True,
            bnb_4bit_compute_dtype=torch.float16
        )

        torch.cuda.reset_peak_memory_stats()
        logger.info(f"Checkpoint 2: Loading base model in 4-bit NF4 from {model_id}...")
        model = ModelClass.from_pretrained(
            model_id,
            quantization_config=bnb_config,
            device_map={"": 0},
            trust_remote_code=True
        )
        assert model is not None, "Assertion 2 Failed: Base model is None"
        results["assertions_passed"].append("2_model_loaded_nf4")
        logger.info("Assertion 2 Passed: Base model loaded successfully in 4-bit.")

        post_load_metrics = get_vram_metrics()
        results["vram_lifecycle"]["post_load"] = post_load_metrics
        logger.info(f"Post-load VRAM: Allocated={post_load_metrics['allocated_mb']} MB, "
                    f"Reserved={post_load_metrics['reserved_mb']} MB, PeakAlloc={post_load_metrics['max_allocated_mb']} MB")

        if post_load_metrics["reserved_mb"] > HARD_VRAM_LIMIT_MB or post_load_metrics["allocated_mb"] > HARD_VRAM_LIMIT_MB:
            raise MemoryError(f"Post-load VRAM exceeded limit: {post_load_metrics['reserved_mb']} MB > {HARD_VRAM_LIMIT_MB} MB")

        # ---------------------------------------------------------------------
        # ASSERTION 3: Linear4bit Module Existence Check
        # ---------------------------------------------------------------------
        logger.info("Checkpoint 3: Verifying BitsAndBytes Linear4bit layers...")
        has_linear4bit = any(isinstance(m, bnb.nn.Linear4bit) for m in model.modules())
        assert has_linear4bit, "Assertion 3 Failed: No bnb.nn.Linear4bit layers found in quantized model"
        results["assertions_passed"].append("3_linear4bit_verified")
        logger.info("Assertion 3 Passed: BitsAndBytes Linear4bit modules verified.")

        # ---------------------------------------------------------------------
        # ASSERTION 4: LoRA Adapter Attachment
        # ---------------------------------------------------------------------
        logger.info("Checkpoint 4: Configuring gradient checkpointing and attaching LoRA...")
        model.gradient_checkpointing_enable(gradient_checkpointing_kwargs={"use_reentrant": False})
        model.enable_input_require_grads()

        lora_config = LoraConfig(
            task_type=TaskType.CAUSAL_LM,
            r=16,
            lora_alpha=16,
            lora_dropout=0.05,
            bias="none",
            target_modules=TARGET_MODULES
        )

        model = get_peft_model(model, lora_config)
        assert model is not None, "Assertion 4 Failed: get_peft_model returned None"
        results["assertions_passed"].append("4_lora_attached")
        logger.info("Assertion 4 Passed: LoRA adapter attached successfully.")

        # ---------------------------------------------------------------------
        # ASSERTION 5: Trainable Parameters Check
        # ---------------------------------------------------------------------
        logger.info("Checkpoint 5: Checking trainable parameters...")
        trainable_params = sum(p.numel() for p in model.parameters() if p.requires_grad)
        all_params = sum(p.numel() for p in model.parameters())
        logger.info(f"Trainable params: {trainable_params:,} / {all_params:,} ({100 * trainable_params / all_params:.4f}%)")
        assert trainable_params > 0, "Assertion 5 Failed: Trainable parameters count is 0"
        results["assertions_passed"].append("5_trainable_params_verified")
        logger.info("Assertion 5 Passed: Trainable parameter count > 0.")

        # ---------------------------------------------------------------------
        # Optimizer Setup (PagedAdamW8bit)
        # ---------------------------------------------------------------------
        optimizer = PagedAdamW8bit(model.parameters(), lr=2e-4)

        # ---------------------------------------------------------------------
        # Synthetic Single Step Preparation
        # ---------------------------------------------------------------------
        synthetic_prompt = (
            "<|im_start|>system\nYou are DataMate.<|im_end|>\n"
            "<|im_start|>user\nDoanh thu hom qua?<|im_end|>\n"
            "<|im_start|>assistant\n{\"intent\":\"METRIC_AGGREGATE\"}<|im_end|>"
        )

        inputs = tokenizer(synthetic_prompt, return_tensors="pt", max_length=512, truncation=True).to(device)
        labels = inputs["input_ids"].clone()

        # Capture a reference trainable parameter weight before optimizer step
        sample_lora_param = None
        for p in model.parameters():
            if p.requires_grad:
                sample_lora_param = p
                break
        assert sample_lora_param is not None, "Could not find a trainable parameter for weight change verification"
        weight_before = sample_lora_param.detach().clone()

        # ---------------------------------------------------------------------
        # ASSERTION 6: Forward Pass
        # ---------------------------------------------------------------------
        logger.info("Checkpoint 6: Executing single forward pass...")
        model.train()
        optimizer.zero_grad()
        torch.cuda.reset_peak_memory_stats()

        outputs = model(**inputs, labels=labels)
        loss = outputs.loss
        assert outputs is not None and loss is not None, "Assertion 6 Failed: Forward pass produced no output or loss"
        results["assertions_passed"].append("6_forward_pass_ok")
        logger.info(f"Assertion 6 Passed: Forward pass succeeded. Raw loss = {loss.item():.4f}")

        post_fwd_metrics = get_vram_metrics()
        results["vram_lifecycle"]["post_forward"] = post_fwd_metrics
        logger.info(f"Post-forward VRAM: Allocated={post_fwd_metrics['allocated_mb']} MB, "
                    f"Reserved={post_fwd_metrics['reserved_mb']} MB, PeakAlloc={post_fwd_metrics['max_allocated_mb']} MB")

        # ---------------------------------------------------------------------
        # ASSERTION 7: Loss Finite Check
        # ---------------------------------------------------------------------
        logger.info("Checkpoint 7: Verifying loss value finiteness...")
        loss_val = loss.item()
        assert math.isfinite(loss_val), f"Assertion 7 Failed: Non-finite loss encountered: {loss_val}"
        results["assertions_passed"].append("7_loss_finite")
        logger.info(f"Assertion 7 Passed: Loss is finite ({loss_val:.4f}).")

        # ---------------------------------------------------------------------
        # ASSERTION 8: Backward Pass
        # ---------------------------------------------------------------------
        logger.info("Checkpoint 8: Executing backward pass...")
        loss.backward()
        results["assertions_passed"].append("8_backward_pass_ok")
        logger.info("Assertion 8 Passed: Backward pass executed without exception.")

        post_bwd_metrics = get_vram_metrics()
        results["vram_lifecycle"]["post_backward"] = post_bwd_metrics
        logger.info(f"Post-backward VRAM: Allocated={post_bwd_metrics['allocated_mb']} MB, "
                    f"Reserved={post_bwd_metrics['reserved_mb']} MB, PeakAlloc={post_bwd_metrics['max_allocated_mb']} MB")

        # ---------------------------------------------------------------------
        # ASSERTION 9: LoRA Parameter Gradients Check
        # ---------------------------------------------------------------------
        logger.info("Checkpoint 9: Checking gradient existence and validity...")
        trainable_grads = [p.grad for p in model.parameters() if p.requires_grad]
        assert len(trainable_grads) > 0, "Assertion 9 Failed: No trainable parameters found"
        all_grads_present = all(g is not None for g in trainable_grads)
        assert all_grads_present, "Assertion 9 Failed: Some trainable parameters have None gradient"
        all_grads_finite = all(torch.isfinite(g).all().item() for g in trainable_grads)
        assert all_grads_finite, "Assertion 9 Failed: Some gradients contain NaN or Inf"
        has_nonzero_grad = any((g != 0).any().item() for g in trainable_grads)
        assert has_nonzero_grad, "Assertion 9 Failed: All gradients are strictly zero"
        results["assertions_passed"].append("9_gradients_valid")
        logger.info("Assertion 9 Passed: LoRA parameter gradients exist, non-zero, and finite.")

        # ---------------------------------------------------------------------
        # ASSERTION 10: Optimizer Step Execution & Weight Update
        # ---------------------------------------------------------------------
        logger.info("Checkpoint 10: Executing single optimizer step...")
        optimizer.step()
        weight_after = sample_lora_param.detach()
        weight_diff = (weight_after - weight_before).abs().sum().item()
        logger.info(f"Sample LoRA parameter delta L1 norm: {weight_diff:.6e}")
        assert weight_diff > 0.0, "Assertion 10 Failed: Optimizer step executed but weights did not change"
        results["assertions_passed"].append("10_optimizer_step_updated_weights")
        logger.info("Assertion 10 Passed: Optimizer step completed and parameter updated.")

        post_step_metrics = get_vram_metrics()
        results["vram_lifecycle"]["post_step"] = post_step_metrics

        # ---------------------------------------------------------------------
        # ASSERTION 11: Peak Memory Within Limit
        # ---------------------------------------------------------------------
        logger.info(f"Checkpoint 11: Verifying overall peak VRAM < {HARD_VRAM_LIMIT_MB} MB...")
        peak_allocated = max(m["max_allocated_mb"] for m in results["vram_lifecycle"].values() if "max_allocated_mb" in m)
        peak_reserved = max(m["reserved_mb"] for m in results["vram_lifecycle"].values() if "reserved_mb" in m)
        logger.info(f"Lifecycle Peak Allocated: {peak_allocated:.2f} MB, Peak Reserved: {peak_reserved:.2f} MB")

        assert peak_reserved <= HARD_VRAM_LIMIT_MB, (
            f"Assertion 11 Failed: Peak reserved VRAM {peak_reserved:.2f} MB exceeded ceiling {HARD_VRAM_LIMIT_MB} MB"
        )
        assert peak_allocated <= HARD_VRAM_LIMIT_MB, (
            f"Assertion 11 Failed: Peak allocated VRAM {peak_allocated:.2f} MB exceeded ceiling {HARD_VRAM_LIMIT_MB} MB"
        )
        results["assertions_passed"].append("11_vram_within_limit")
        logger.info(f"Assertion 11 Passed: Peak VRAM {peak_reserved:.2f} MB strictly within {HARD_VRAM_LIMIT_MB} MB.")

        results["status"] = "ALL_ASSERTIONS_PASSED"

    except Exception as exc:
        logger.error(f"Smoke test failed with error: {exc}", exc_info=True)
        results["status"] = f"FAILED: {exc}"
        results["assertions_failed"].append(str(exc))
        raise

    finally:
        # =====================================================================
        # DETERMINISTIC MEMORY CLEANUP
        # =====================================================================
        logger.info("Executing post-test cleanup to release GPU VRAM...")
        try:
            del outputs
            del loss
            del inputs
            del labels
            del optimizer
            del model
            del tokenizer
        except Exception:
            pass

        gc.collect()
        if torch.cuda.is_available():
            torch.cuda.empty_cache()
            torch.cuda.ipc_collect()

        post_cleanup_metrics = get_vram_metrics()
        results["vram_lifecycle"]["post_cleanup"] = post_cleanup_metrics
        logger.info(f"Post-cleanup VRAM: Allocated={post_cleanup_metrics['allocated_mb']} MB, "
                    f"Reserved={post_cleanup_metrics['reserved_mb']} MB, Free={post_cleanup_metrics['free_mb']} MB")

    total_duration = round(time.perf_counter() - t_start, 2)
    results["duration_seconds"] = total_duration
    logger.info(f"Smoke test completed in {total_duration}s with status: {results['status']}")
    return results

if __name__ == "__main__":
    print("=" * 80)
    print(" [WARNING] DO NOT RUN THIS SCRIPT WITHOUT EXPLICIT OWNER APPROVAL.")
    print(" This script has been audited and prepared strictly per Phase W1 specifications.")
    print(" Running requires Phase W2 authorization from the Project Owner.")
    print("=" * 80)
