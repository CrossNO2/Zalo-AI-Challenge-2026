# HANDOFF REPORT — Infrastructure & GPU / Forward Test Survey

**Agent**: Explorer 1 (`explorer_survey_1`)  
**Parent Orchestrator ID**: `3adf9c39-c8aa-4fb0-a56f-d6245ccd66b8`  
**Date**: 2026-11-12T03:59:00Z  
**Target Repository**: `D:\Github\Zalo AI Challenge`  
**Working Mode**: Read-Only Survey & Architectural Investigation  

---

## 1. OBSERVATIONS

### 1.1. Survey of `scratch/forward_test.py`
* **File Location**: `D:\Github\Zalo AI Challenge\scratch\forward_test.py` (333 lines total).
* **Target & Platform Constraints**:
  * Line 3: `"DataMate Forward Test for Qwen3.5-9B on Google Colab T4."`
  * Line 122-124:
    ```python
    is_t4 = any(sub in gpu_name for sub in ["T4", "Tesla T4", "NVIDIA T4"])
    gate_1_gpu_t4 = is_t4 and (total_vram_gb >= 14.0)
    ```
  * Lines 271-275:
    ```python
    gate_1_gpu = bool(is_t4 and total_vram_gb >= 14.0)
    gate_2_vram = bool(peak_allocated_gb < 12.0 and remaining_headroom_gb >= 2.0)
    gate_3_forward = bool(forward_passed)
    gate_4_modules = bool(len(recommended_target_modules) > 0)
    overall_pass = bool(gate_1_gpu and gate_2_vram and gate_3_forward and gate_4_modules)
    ```
  * Line 144: `MODEL_ID = "Qwen/Qwen3.5-9B"`
  * Lines 150-155: Configures 4-bit NF4 (`load_in_4bit=True`, `bnb_4bit_quant_type="nf4"`, `bnb_4bit_compute_dtype=torch.float16`).
  * Lines 182-194: Iterates through `model.named_modules()` to discover leaf names of linear modules (`Linear`, `Linear4bit`, `Linear8bitLt`) and compiles `recommended_target_modules`.
* **Direct Finding**: `scratch/forward_test.py` was written specifically for a Google Colab Tesla T4 environment (16 GB VRAM). Running it on the local RTX 3050 (6 GB VRAM) as-is will fail Gate 1 (`is_t4 and total_vram_gb >= 14.0`) and Gate 2 (`remaining_headroom_gb >= 2.0`), regardless of model execution.

---

### 1.2. Local GPU Hardware Specifications
* **Command Executed**: `nvidia-smi`
* **Verbatim Tool Output**:
  ```
  +-----------------------------------------------------------------------------------------+
  | NVIDIA-SMI 596.08                 Driver Version: 596.08         CUDA Version: 13.2     |
  +-----------------------------------------+------------------------+----------------------+
  | GPU  Name                  Driver-Model | Bus-Id          Disp.A | Volatile Uncorr. ECC |
  | Fan  Temp   Perf          Pwr:Usage/Cap |           Memory-Usage | GPU-Util  Compute M. |
  |=========================================+========================+======================|
  |   0  NVIDIA GeForce RTX 3050 ...  WDDM  |   00000000:01:00.0 Off |                  N/A |
  | N/A   37C    P0             10W /   95W |       0MiB /   6144MiB |      0%      Default |
  +-----------------------------------------+------------------------+----------------------+
  ```
* **Key Observations**:
  * GPU: **NVIDIA GeForce RTX 3050 6GB Laptop GPU** (Compute Capability SM 8.6, Ampere).
  * Total Physical VRAM: **6,144 MiB (6.00 GB)**.
  * Driver Version: `596.08` | Driver CUDA: `13.2`.
  * Initial GPU Utilization: **0%**, Memory-Usage: **0 MiB / 6144 MiB** (GPU is completely idle, dedicated solely to this pipeline).

---

### 1.3. Python Environment & Library Audit
* **Check on `experiments/overnight_autonomous_qlora/.venv`**:
  * Junction inspection (`Get-Item 'experiments/overnight_autonomous_qlora/.venv' | Select-Object LinkType, Target`):
    * `LinkType`: Junction
    * `Target`: `{D:\Github\Zalo AI Challenge\.venv_qwen35}`
    * `Test-Path 'D:\Github\Zalo AI Challenge\.venv_qwen35'`: Returned `False`. The target folder `.venv_qwen35` does not exist on disk.
* **Active Primary Environment**: `D:\Github\Zalo AI Challenge\.venv\Scripts\python.exe`
  * Python Version: `3.12.10 (64-bit AMD64)`
  * PyTorch: `2.11.0+cu128` (CUDA 12.8 runtime, `torch.cuda.is_available() == True`, recognizes RTX 3050 6GB).
  * Transformers: `5.22.1`
  * Accelerate: `1.15.0`
  * Datasets: `5.1.0`
  * PEFT: `NOT INSTALLED` in active `.venv`.
  * BitsAndBytes: `NOT INSTALLED` in active `.venv`.
  * TRL: `NOT INSTALLED` in active `.venv`.
  * Unsloth: `NOT INSTALLED` in active `.venv`.
* **Pip Resolution Verification (`pip install --dry-run`)**:
  * Command: `& 'D:\Github\Zalo AI Challenge\.venv\Scripts\pip.exe' install --dry-run bitsandbytes peft trl`
  * Output: Successfully resolved with code 0:
    * `bitsandbytes-0.50.2-py3-none-win_amd64.whl` (native Windows wheel available and verified).
    * `peft-0.21.2-py3-none-any.whl`
    * `trl-1.17.1-py3-none-any.whl`
* **Unsloth Compatibility Verification**:
  * Command: `pip install --dry-run unsloth`
  * Output: Resolves `unsloth-2026.11.4`, but forces a downgrade of `transformers` from `5.22.1` down to `5.17.0`, requires `triton-windows-3.9.0.post30`, `cut-cross-entropy`, and `xformers`.
  * Caveat: Transformers 5.17.0 does NOT have native support for `Qwen3_5` (`modeling_qwen3_5` was integrated in later 5.x releases). Downgrading breaks native Qwen3.5 Gated DeltaNet support in Hugging Face.

---

### 1.4. Location of Base Model Weights & Workspace Storage
* **Drive Storage Available**:
  * Drive `D:`: **63.28 GB Free** (`173,324,713,984 bytes used / 63,281,213,440 bytes free`).
  * Drive `C:`: **18.74 GB Free** (System drive).
* **Hugging Face Cache Environment Variable**:
  * `[System.Environment]::GetEnvironmentVariable('HF_HOME', 'User')`:
    Returned `D:\Github\Zalo AI Challenge\models\huggingface`.
* **Local Weights Search**:
  * Searched `D:\Github\Zalo AI Challenge\models\huggingface`: Contains only `.agent_harnesses.json`.
  * Searched entire `D:` drive for `*.safetensors`, `*.gguf`, `*.bin`:
    * No base model weights for Qwen 9B (or 4B) are currently cached locally.
    * Base weights must be streamed/downloaded from Hugging Face Hub (`Qwen/Qwen3.5-9B` or `Qwen/Qwen3.5-4B`).
  * Existing LoRA Artifacts:
    * `experiments/overnight_autonomous_qlora/checkpoints/final_adapter/adapter_model.safetensors` (129,927,008 bytes ~ 124 MB)
    * `experiments/overnight_autonomous_qlora/checkpoints/final_adapter/adapter_config.json`

---

### 1.5. Architecture of Qwen3.5-9B & Gated DeltaNet Introspection
* **Direct Inspection of `Qwen/Qwen3.5-9B` via HF Hub Config**:
  * Model Type: `qwen3_5_text` (nested in `Qwen3_5ForConditionalGeneration`)
  * Parameters: `hidden_size = 4096`, `num_hidden_layers = 32`, `intermediate_size = 12288`, `vocab_size = 248320`.
  * Layer Distribution (`layer_types`): Exactly 32 layers configured in an interleaved pattern:
    * 24 layers of `linear_attention` (Gated DeltaNet)
    * 8 layers of `full_attention` (Gated Full Attention)
    * Repeating pattern: `[linear, linear, linear, full] * 8`
* **Direct Inspection of `transformers.models.qwen3_5.modeling_qwen3_5`**:
  * `Qwen3_5DecoderLayer`:
    * If `block_type == "linear_attention"`: instantiates `self.linear_attn = Qwen3_5GatedDeltaNet(config, layer_idx)`
    * If `block_type == "full_attention"`: instantiates `self.self_attn = Qwen3_5Attention(config, layer_idx)`
    * All layers instantiate `self.mlp = Qwen3_5MLP(config)`
  * **Module Projections in `Qwen3_5GatedDeltaNet`** (24 layers):
    1. `self.in_proj_qkv = nn.Linear(self.hidden_size, self.key_dim * 2 + self.value_dim, bias=False)`
    2. `self.in_proj_z = nn.Linear(self.hidden_size, self.value_dim, bias=False)` (output gate)
    3. `self.in_proj_b = nn.Linear(self.hidden_size, self.num_v_heads, bias=False)` (beta retention parameter)
    4. `self.in_proj_a = nn.Linear(self.hidden_size, self.num_v_heads, bias=False)` (alpha recurrent decay parameter)
    5. `self.out_proj = nn.Linear(self.value_dim, self.hidden_size, bias=False)`
    *(Non-linear components: `self.conv1d = nn.Conv1d(...)`, `self.dt_bias`, `self.A_log`, `self.norm`)*
  * **Module Projections in `Qwen3_5Attention`** (8 layers):
    1. `self.q_proj = nn.Linear(...)`
    2. `self.k_proj = nn.Linear(...)`
    3. `self.v_proj = nn.Linear(...)`
    4. `self.o_proj = nn.Linear(...)`
  * **Module Projections in `Qwen3_5MLP`** (all 32 layers):
    1. `self.gate_proj = nn.Linear(...)`
    2. `self.up_proj = nn.Linear(...)`
    3. `self.down_proj = nn.Linear(...)`
* **Linear Module Census**:
  * In each of the 24 `linear_attention` layers: 5 linear attention + 3 MLP = 8 linear modules. ($24 \times 8 = 192$).
  * In each of the 8 `full_attention` layers: 4 attention + 3 MLP = 7 linear modules. ($8 \times 7 = 56$).
  * **Grand Total Linear Modules**: $192 + 56 = \mathbf{248}$ linear modules across the entire model.
* **Exact Recommended `target_modules` for QLoRA**:
  ```json
  [
    "in_proj_qkv",
    "in_proj_z",
    "in_proj_b",
    "in_proj_a",
    "out_proj",
    "q_proj",
    "k_proj",
    "v_proj",
    "o_proj",
    "gate_proj",
    "up_proj",
    "down_proj"
  ]
  ```
  *(Verified against `experiments/overnight_autonomous_qlora/checkpoints/final_adapter/adapter_config.json` line 34-47).*

---

### 1.6. VRAM Feasibility Analysis & Prior Experiment Profiling
* **Prior Experiment Verification** (`experiments/overnight_autonomous_qlora/reports/TRAINING_REPORT.md`):
  * Target: `Qwen/Qwen3.5-4B` in 4-bit NF4 on RTX 3050 Laptop GPU (6,143.5 MiB VRAM).
  * Config: sequence length 512, batch size 1, grad accumulation 16, gradient checkpointing ON, optimizer `paged_adamw_8bit`.
  * Observed Peak VRAM: **5,046.3 MiB** (82.1% utilization, **1,097.2 MiB headroom**). Zero OOM errors. Duration: 63.53 minutes.
* **Configuration Assessment for Qwen 9B on 6GB VRAM**:
  * Config in Request: sequence length $\le 384$, batch size = 1, gradient accumulation = 8, gradient checkpointing ON.
  * Memory Budget Breakdown for 9B:
    1. Base Model 4-bit NF4 weights (~8.5-9.1B parameters): $\sim 4,500 - 4,800\text{ MiB}$.
    2. PyTorch CUDA context & runtime overhead: $\sim 600\text{ MiB}$.
    3. Subtotal Base Footprint: $\sim 5,100 - 5,400\text{ MiB}$ (Leaving only $700 - 1,000\text{ MiB}$ free on a 6,144 MiB GPU).
    4. Cross-entropy loss buffer over vocabulary ($384\text{ tokens} \times 248,320\text{ vocab} \times 4\text{ bytes}$): $\sim 381\text{ MiB}$.
    5. LoRA Adapter parameters and backward gradients ($r=16$, 248 modules): $\sim 180\text{ MiB}$.
    6. `paged_adamw_8bit` optimizer states: $\sim 320\text{ MiB}$.
    7. Activation memory & caching allocator fragmentation (15%): $\sim 800 - 1,000\text{ MiB}$.
    8. **Estimated Peak VRAM for 9B QLoRA**: $\sim \mathbf{7,200 - 7,600\text{ MiB}}$.
  * Existing Project Evidence (`configs/training_config_qwen9b_qlora.json` line 60):
    * `"local_feasibility": "INFEASIBLE_OOM (Estimated peak VRAM > 7.5GB vs 6.0GB physical)"`
    * `"local_gpu_status": "RTX 3050 (6GB) - INSUFFICIENT FOR 9B (OOM)"`

---

## 2. LOGIC CHAIN

1. **Premise 1**: The user requires a forward test script verification and QLoRA training on local GPU hardware (NVIDIA GeForce RTX 3050 Laptop GPU, 6GB VRAM).
   * *Observation*: `nvidia-smi` confirms 6,144 MiB physical VRAM. `scratch/forward_test.py` was authored for Google Colab T4 ($\ge 14\text{ GB}$) and will reject the local GPU if run unmodified.
2. **Premise 2**: Target modules for LoRA must match the actual physical architecture of the model and cannot be copied from standard Llama or Qwen2 tutorials.
   * *Observation*: Inspection of `Qwen/Qwen3.5-9B` config and `transformers.models.qwen3_5.modeling_qwen3_5` confirms that Qwen3.5 is a hybrid network with 24 Gated DeltaNet layers and 8 Gated Attention layers.
   * *Deduction*: Standard Llama/Qwen2 `target_modules` (`q, k, v, o, gate, up, down`) only target full attention layers and MLPs. This misses 96 linear projections in the 24 Gated DeltaNet layers (`in_proj_qkv`, `in_proj_z`, `in_proj_b`, `in_proj_a`, `out_proj`). Adapting all linear layers requires the comprehensive 12-target module list covering all 248 linear modules.
3. **Premise 3**: QLoRA fine-tuning requires keeping total peak VRAM consumption strictly under 6,144 MiB to avoid Windows CUDA OOM crashes.
   * *Observation*: Qwen 9B base model weights in 4-bit require $\sim 4.5\text{ GB}$, leaving $<1.0\text{ GB}$ before optimizer states, LoRA gradients, and cross-entropy loss over 248,320 vocabulary tokens are allocated. Total peak memory is $\sim 7.2 - 7.6\text{ GB}$.
   * *Observation*: Qwen 4B base model in 4-bit requires $\sim 2.2\text{ GB}$, and was empirically verified to peak at 5,046 MiB with identical Gated DeltaNet architecture on this exact machine.
   * *Deduction*: Fine-tuning Qwen 9B locally on RTX 3050 6GB is infeasible due to hardware VRAM limitations. However, Qwen 4B is 100% feasible, verified, and retains the exact same Gated DeltaNet architecture and 12-target module structure. If Qwen 9B is strictly required, training must occur on cloud hardware ($\ge 16\text{ GB}$ VRAM), while inference/forward pass or Qwen 4B runs locally.

---

## 3. CAVEATS

1. **Junction Inconsistency**: `experiments/overnight_autonomous_qlora/.venv` points to `.venv_qwen35` which is missing. The repo's active `.venv` at `D:\Github\Zalo AI Challenge\.venv` must be used, and requires `pip install bitsandbytes peft trl` before executing training scripts.
2. **Unsloth on Windows**: Unsloth currently requires Triton for Windows and attempts to downgrade Transformers to 5.17.0, which breaks native `transformers.models.qwen3_5`. Standard PEFT + `bitsandbytes` NF4 via `SFTTrainer` is recommended on native Windows.
3. **Base Model Download Size**: `Qwen/Qwen3.5-9B` base weights are $\sim 18\text{ GB}$ unquantized. Downloading it requires $\sim 18\text{ GB}$ of the $63.28\text{ GB}$ free disk space on `D:`.

---

## 4. CONCLUSION

1. **Forward Test Script (`scratch/forward_test.py`)**: Must be adapted for local execution by removing the hardcoded Tesla T4 checks (`is_t4` and `total_vram_gb >= 14.0`) and adjusting peak VRAM gate thresholds to fit within the 6GB envelope.
2. **Gated DeltaNet Layer Names & `target_modules`**: The exact, verified list of 12 target modules adapting all 248 linear modules is:
   `["in_proj_qkv", "in_proj_z", "in_proj_b", "in_proj_a", "out_proj", "q_proj", "k_proj", "v_proj", "o_proj", "gate_proj", "up_proj", "down_proj"]`.
3. **Hardware Feasibility Verdict**:
   * **Qwen 9B Local Training**: **INFEASIBLE on RTX 3050 6GB** (Estimated peak VRAM $>7.2\text{ GB}$ vs $6.0\text{ GB}$ physical; CUDA OOM guaranteed).
   * **Qwen 4B Local Training**: **100% FEASIBLE & EMPIRICALLY VERIFIED** (Observed peak VRAM $5,046.3\text{ MiB} \le 6,144\text{ MiB}$, headroom $1,097.2\text{ MiB}$, training time 63.5 minutes).
   * **Recommended Strategy**: Use Qwen3.5-4B as the local engine fallback on RTX 3050 6GB, or dispatch Qwen3.5-9B QLoRA training to Google Colab T4 / Cloud GPU.

---

## 5. VERIFICATION METHOD

To independently verify the observations and conclusions in this report:

1. **Verify GPU Hardware and Idle State**:
   ```powershell
   nvidia-smi
   ```
   *Expected*: NVIDIA GeForce RTX 3050 Laptop GPU, 6144 MiB total VRAM.
2. **Verify Python Environment and CUDA Support**:
   ```powershell
   & 'D:\Github\Zalo AI Challenge\.venv\Scripts\python.exe' -c "import torch; print('CUDA:', torch.cuda.is_available(), torch.cuda.get_device_name(0), 'PyTorch:', torch.__version__)"
   ```
   *Expected*: `CUDA: True NVIDIA GeForce RTX 3050 6GB Laptop GPU PyTorch: 2.11.0+cu128`.
3. **Verify Gated DeltaNet Submodules in Transformers**:
   ```powershell
   & 'D:\Github\Zalo AI Challenge\.venv\Scripts\python.exe' 'D:\Github\Zalo AI Challenge\.agents\teamwork\explorer_survey_1\inspect_qwen35_layers.py'
   ```
   *Expected*: Outputs `Qwen3_5GatedDeltaNet` with `in_proj_qkv`, `in_proj_z`, `in_proj_b`, `in_proj_a`, `out_proj`.
4. **Inspect Prior Empirical Training Report**:
   Inspect `D:\Github\Zalo AI Challenge\experiments\overnight_autonomous_qlora\reports\TRAINING_REPORT.md` and `configs/training_config_qwen9b_qlora.json`.
   *Expected*: Verifies 5,046 MiB peak VRAM on 4B and OOM warning on 9B.
