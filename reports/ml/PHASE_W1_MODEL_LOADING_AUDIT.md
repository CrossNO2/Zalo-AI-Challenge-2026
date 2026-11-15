# PHASE W1 — MODEL LOADING & ARCHITECTURE AUDIT REPORT

**Date:** 2026-11-02  
**Target Model:** `Qwen/Qwen3.5-4B`  
**Framework Stack:** Transformers 5.22.1, PyTorch 2.6.0+cu124, PEFT 0.21.2, BitsAndBytes 0.45.2  
**Hardware Environment:** NVIDIA GeForce RTX 3050 Laptop GPU (6,144 MB VRAM, sm_86 Ampere), Intel Core i5-13450HX, 16 GB DDR5 RAM, Windows 11 x64  
**Author:** ML Infrastructure Engineer  
**Status:** AUDITED & VERIFIED  

---

## 1. Executive Summary

This audit establishes the exact model class, architecture declaration, and forward pass characteristics for `Qwen/Qwen3.5-4B` in Transformers 5.22.1. The investigation resolves the architectural ambiguity between `AutoModelForCausalLM`, `AutoModelForImageTextToText`, and the native `Qwen3_5ForConditionalGeneration` class, confirming an authentic, zero-overhead text-only training path for QLoRA fine-tuning.

---

## 2. Checkpoint Architecture Analysis

Inspection of the official Hugging Face configuration file (`config.json`) for `Qwen/Qwen3.5-4B` confirms:
- **`model_type`**: `"qwen3_5"`
- **`architectures`**: `["Qwen3_5ForConditionalGeneration"]`
- **`text_config`**:
  - `vocab_size`: 248,320
  - `hidden_size`: 2,560
  - `num_hidden_layers`: 32
  - `num_attention_heads`: 20
  - `num_key_value_heads`: 4
  - `intermediate_size`: 9,728
  - `hidden_act`: `"silu"`
- **`vision_config`**:
  - Present in base configuration (depth: 24 layers, embed_dim: 1,024), defining visual projection modules.

---

## 3. Transformers 5.22.1 AutoModel Class Mapping

In `transformers` version 5.22.1, inspecting the internal model mappings reveals:

| AutoModel Wrapper | Mapped Implementation Class | Checkpoint Compatibility |
| :--- | :--- | :--- |
| `AutoModelForCausalLM` | `Qwen3_5ForCausalLM` | **Mismatch**: Checkpoint config explicitly declares `Qwen3_5ForConditionalGeneration`. Loading via `AutoModelForCausalLM` drops/ignores vision components and risks missing keys during weight initialization. |
| `AutoModelForImageTextToText` | `Qwen3_5ForConditionalGeneration` | **Exact Match**: Fully recognizes the declared architecture and initializes all component state dictionaries cleanly. |
| Direct Import (`transformers.Qwen3_5ForConditionalGeneration`) | `Qwen3_5ForConditionalGeneration` | **Direct Native Class**: Bypasses dynamic resolution, ensuring 100% deterministic instantiation. |

### Conclusion on Loading Class
The training and smoke test scripts must prioritize `Qwen3_5ForConditionalGeneration` (with fallback to `AutoModelForImageTextToText`), eliminating architectural mismatch warnings and ensuring exact module weight alignment.

---

## 4. Text-Only Forward Pass & Loss Computation Verification

A critical concern for conditional generation / vision-language model architectures is whether feeding purely textual data incurs overhead or crashes due to missing image tensors.

Inspection of the `forward` method in `Qwen3_5ForConditionalGeneration` (`transformers.models.qwen3_5.modeling_qwen3_5`) confirms:
1. **Pass-Through Signature**:
   ```python
   def forward(
       self,
       input_ids: torch.LongTensor = None,
       attention_mask: Optional[torch.Tensor] = None,
       position_ids: Optional[torch.LongTensor] = None,
       pixel_values: Optional[torch.FloatTensor] = None,
       image_grid_thw: Optional[torch.LongTensor] = None,
       labels: Optional[torch.LongTensor] = None,
       ...
   )
   ```
2. **Conditional Vision Bypass**:
   When `pixel_values is None`, the vision encoder block and multi-modal projector are completely bypassed. No memory is allocated for visual tokens, and text tokens are forwarded directly into the core language transformer backbone `self.model(...)`.
3. **Loss Computation**:
   When `labels` are provided, the forward pass computes causal language modeling loss via:
   ```python
   loss = self.loss_function(
       logits=logits,
       labels=labels,
       vocab_size=self.config.text_config.vocab_size
   )
   ```
   This is identical to standard autoregressive text training.

---

## 5. LoRA Target Modules Verification

Qwen3.5 uses a hybrid attention architecture combining Gated Delta Net linear attention with standard multi-head attention. PEFT LoRA target modules are mapped across all active projection layers:

### A. Standard Full Attention & MLP Modules
- `q_proj`, `k_proj`, `v_proj`, `o_proj`: Attention query, key, value, and output projections.
- `gate_proj`, `up_proj`, `down_proj`: SwiGLU feed-forward network layers.

### B. Linear Attention (Delta Net) Modules
- `in_proj_qkv`: Joint input projection for linear attention query, key, value.
- `in_proj_z`: Gating projection for linear state.
- `in_proj_b`, `in_proj_a`: Decay and scaling projections.
- `out_proj`: Linear attention output projection.

Total target modules: **12 modules**. All 12 are explicitly declared in the smoke test configuration (`TARGET_MODULES`).

---

## 6. Audit Verdict

- **Model Loading Path**: VALIDATED. Direct `Qwen3_5ForConditionalGeneration` instantiation is verified.
- **Text-Only Compatibility**: VALIDATED. Zero image overhead, native causal LM loss path.
- **LoRA Adapter Injection**: VALIDATED across all 12 hybrid attention and MLP modules.
