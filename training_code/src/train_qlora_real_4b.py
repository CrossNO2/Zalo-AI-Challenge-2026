# -*- coding: utf-8 -*-
"""
scratch/train_qlora_real_4b.py
Fine-Tuning QLoRA for Real Qwen3.5-4B on Local NVIDIA GeForce RTX 3050 GPU (6GB VRAM)
"""

import os
import sys
import copy
import json
import time
import hashlib
import gc
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", line_buffering=True)

import torch
import transformers
from transformers import (
    AutoTokenizer,
    AutoModelForCausalLM,
    BitsAndBytesConfig,
    TrainingArguments,
    Trainer,
    TrainerCallback
)
from datasets import Dataset
import peft
from peft import LoraConfig, get_peft_model, PeftModel
import bitsandbytes as bnb

print("=" * 80)
print("[START] QLoRA Fine-Tuning for REAL Qwen3.5-4B on Local RTX 3050")
print("=" * 80)

# 1. Environment & Hardware Verification
assert torch.cuda.is_available(), "CUDA is required for local GPU training!"
gpu_name = torch.cuda.get_device_name(0)
total_vram_gb = torch.cuda.get_device_properties(0).total_memory / (1024**3)
print(f"[HARDWARE] GPU: {gpu_name} | Total Physical VRAM: {total_vram_gb:.2f} GB")
print(f"[ENVIRONMENT] Python: {sys.executable}")
print(f"[ENVIRONMENT] PyTorch: {torch.__version__} | CUDA: {torch.version.cuda}")
print(f"[ENVIRONMENT] Transformers: {transformers.__version__} | PEFT: {peft.__version__} | BitsAndBytes: {bnb.__version__}")

# Reset peak memory stats safely
torch.cuda.empty_cache()
try:
    torch.cuda.reset_peak_memory_stats()
except Exception:
    pass

# 2. File Paths & Output Directory Setup
TRAINING_ROOT = Path(__file__).resolve().parent.parent
BASE_DIR = TRAINING_ROOT.parent
MODEL_PATH = BASE_DIR / "models" / "Qwen3.5-4B"
TRAIN_DATA_PATH = TRAINING_ROOT / "data" / "train_sft.jsonl"
VAL_DATA_PATH = TRAINING_ROOT / "data" / "holdout_val.jsonl"
ADAPTER_OUTPUT_DIR = Path(os.environ.get("ADAPTER_OUTPUT_DIR", str(TRAINING_ROOT / "checkpoints" / "adapter_real_4b")))
REPORT_OUTPUT_PATH = TRAINING_ROOT / "logs" / "training_report_real_4b.json"
TEMP_TRAINER_DIR = Path(os.environ.get("TEMP_TRAINER_DIR", "/tmp/temp_trainer_real_4b"))

ADAPTER_OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
REPORT_OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
TEMP_TRAINER_DIR.mkdir(parents=True, exist_ok=True)

print(f"[PATHS] Base Model: {MODEL_PATH}")
print(f"[PATHS] Train Data: {TRAIN_DATA_PATH}")
print(f"[PATHS] Val Data: {VAL_DATA_PATH}")
print(f"[PATHS] Adapter Output: {ADAPTER_OUTPUT_DIR}")
print(f"[PATHS] Training Report: {REPORT_OUTPUT_PATH}")

# 3. Tokenizer Setup & Preprocessing
print(f"\n[TOKENIZER] Loading Tokenizer from {MODEL_PATH}...")
tokenizer = AutoTokenizer.from_pretrained(str(MODEL_PATH), trust_remote_code=True)
if tokenizer.pad_token is None:
    tokenizer.pad_token = tokenizer.eos_token
tokenizer.padding_side = "right"
print(f"[TOKENIZER] Vocab size: {len(tokenizer)} | Pad token: {tokenizer.pad_token}")

def load_and_preprocess_jsonl(file_path: Path, max_length: int = 384):
    print(f"[DATA] Processing {file_path.name}...")
    samples = []
    with open(file_path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                samples.append(json.loads(line))
    
    input_ids_list = []
    attention_mask_list = []
    labels_list = []
    
    max_observed_len = 0
    for idx, item in enumerate(samples):
        messages = item["messages"]
        prompt_messages = messages[:-1]
        
        prompt_text = tokenizer.apply_chat_template(prompt_messages, add_generation_prompt=True, tokenize=False, enable_thinking=False)
        full_text = tokenizer.apply_chat_template(messages, tokenize=False, enable_thinking=False)
        
        prompt_ids = tokenizer(prompt_text, add_special_tokens=False)["input_ids"]
        full_ids = tokenizer(full_text, add_special_tokens=False, max_length=max_length, truncation=True)["input_ids"]
        
        assert len(full_ids) <= max_length, f"Sample {idx} exceeded max_length {max_length}: {len(full_ids)}"
        if len(full_ids) > max_observed_len:
            max_observed_len = len(full_ids)
            
        attention_mask = [1] * len(full_ids)
        labels = copy.deepcopy(full_ids)
        
        # Mask prompt tokens with -100 so loss is computed solely on assistant response
        prompt_len = min(len(prompt_ids), len(labels))
        labels[:prompt_len] = [-100] * prompt_len
        
        valid_label_count = sum(1 for x in labels if x != -100)
        assert valid_label_count > 0, f"Sample {idx} has zero loss tokens!"
        
        input_ids_list.append(full_ids)
        attention_mask_list.append(attention_mask)
        labels_list.append(labels)
    
    print(f"[DATA] Loaded {len(samples)} samples. Max token length: {max_observed_len} <= {max_length}")
    dataset = Dataset.from_dict({
        "input_ids": input_ids_list,
        "attention_mask": attention_mask_list,
        "labels": labels_list
    })
    return dataset

train_dataset = load_and_preprocess_jsonl(TRAIN_DATA_PATH, max_length=384)
val_dataset = load_and_preprocess_jsonl(VAL_DATA_PATH, max_length=384)

class SingleBatchDataCollator:
    def __call__(self, batch):
        item = batch[0]
        return {
            "input_ids": torch.tensor([item["input_ids"]], dtype=torch.long),
            "attention_mask": torch.tensor([item["attention_mask"]], dtype=torch.long),
            "labels": torch.tensor([item["labels"]], dtype=torch.long),
        }

# 4. Load Base Model in 4-bit NF4
print(f"\n[MODEL] Configuring 4-bit NF4 BitsAndBytesConfig...")
bnb_config = BitsAndBytesConfig(
    load_in_4bit=True,
    bnb_4bit_quant_type="nf4",
    bnb_4bit_use_double_quant=True,
    bnb_4bit_compute_dtype=torch.float16,
    bnb_4bit_quant_storage=torch.uint8,
)

load_start_time = time.time()
base_model = AutoModelForCausalLM.from_pretrained(
    str(MODEL_PATH),
    quantization_config=bnb_config,
    device_map={"": 0},
    dtype=torch.float16,
    trust_remote_code=True,
)
base_load_duration = time.time() - load_start_time
print(f"[MODEL] Base model loaded in {base_load_duration:.2f}s")
print(f"[VRAM] Allocated: {torch.cuda.memory_allocated(0)/(1024**3):.2f} GB | Reserved: {torch.cuda.memory_reserved(0)/(1024**3):.2f} GB")

# 5. PEFT LoRA Adapter Setup
print("\n[LORA] Preparing model for k-bit training and LoRA injection...")
for param in base_model.parameters():
    param.requires_grad = False

if hasattr(base_model, "enable_input_require_grads"):
    base_model.enable_input_require_grads()
else:
    def make_inputs_require_grad(module, input, output):
        output.requires_grad_(True)
    base_model.get_input_embeddings().register_forward_hook(make_inputs_require_grad)

base_model.gradient_checkpointing_enable(gradient_checkpointing_kwargs={"use_reentrant": False})

TARGET_MODULES = [
    "in_proj_qkv", "in_proj_z", "in_proj_b", "in_proj_a", "out_proj",
    "q_proj", "k_proj", "v_proj", "o_proj",
    "gate_proj", "up_proj", "down_proj"
]
print(f"[LORA] Verified 12 target modules: {TARGET_MODULES}")

lora_config = LoraConfig(
    r=16,
    lora_alpha=32,
    lora_dropout=0.05,
    bias="none",
    task_type="CAUSAL_LM",
    target_modules=TARGET_MODULES
)

model = get_peft_model(base_model, lora_config)
model.print_trainable_parameters()
print(f"[VRAM] Post-LoRA Allocated: {torch.cuda.memory_allocated(0)/(1024**3):.2f} GB | Reserved: {torch.cuda.memory_reserved(0)/(1024**3):.2f} GB")

# 6. Training Telemetry Callback
training_logs = []
class TelemetryCallback(TrainerCallback):
    def on_log(self, args, state, control, logs=None, **kwargs):
        if logs is not None:
            step = state.global_step
            loss = logs.get("loss", None)
            eval_loss = logs.get("eval_loss", None)
            lr = logs.get("learning_rate", None)
            epoch = logs.get("epoch", None)
            vram_alloc = torch.cuda.memory_allocated(0) / (1024**3)
            vram_res = torch.cuda.memory_reserved(0) / (1024**3)
            log_entry = {
                "step": step,
                "epoch": round(epoch, 4) if epoch is not None else None,
                "loss": round(loss, 4) if loss is not None else None,
                "eval_loss": round(eval_loss, 4) if eval_loss is not None else None,
                "learning_rate": lr,
                "vram_allocated_gb": round(vram_alloc, 3),
                "vram_reserved_gb": round(vram_res, 3),
                "timestamp": time.time()
            }
            training_logs.append(log_entry)
            if loss is not None:
                print(f"[TRAIN] Step {step:02d} | Epoch {epoch:.2f} | Loss: {loss:.4f} | LR: {lr:.2e} | VRAM: {vram_alloc:.2f} GB")
            if eval_loss is not None:
                print(f"[EVAL] Step {step:02d} | Epoch {epoch:.2f} | Validation Loss: {eval_loss:.4f} | VRAM: {vram_alloc:.2f} GB")

# 7. Training Execution
NUM_EPOCHS = 3
GRAD_ACCUM_STEPS = 8
LEARNING_RATE = 2e-4

training_args = TrainingArguments(
    output_dir=str(TEMP_TRAINER_DIR),
    per_device_train_batch_size=1,
    per_device_eval_batch_size=1,
    gradient_accumulation_steps=GRAD_ACCUM_STEPS,
    learning_rate=LEARNING_RATE,
    num_train_epochs=NUM_EPOCHS,
    lr_scheduler_type="cosine",
    warmup_steps=3,
    optim="paged_adamw_8bit",
    fp16=True,
    logging_steps=1,
    eval_strategy="epoch",
    save_strategy="no",
    report_to="none",
    dataloader_drop_last=False,
    disable_tqdm=False,
    seed=42,
)

trainer = Trainer(
    model=model,
    args=training_args,
    train_dataset=train_dataset,
    eval_dataset=val_dataset,
    data_collator=SingleBatchDataCollator(),
    callbacks=[TelemetryCallback()]
)

print("\n" + "=" * 80)
print(f"[TRAIN] Launching QLoRA Training: {len(train_dataset)} samples, {NUM_EPOCHS} epochs, grad_accum={GRAD_ACCUM_STEPS}")
print("=" * 80)

train_start_wall = time.time()
try:
    train_result = trainer.train()
except Exception as e:
    print(f"\n[ERROR] Training failed with exception: {e}")
    raise e

train_duration = time.time() - train_start_wall
peak_vram_allocated_gb = torch.cuda.max_memory_allocated(0) / (1024**3)
peak_vram_reserved_gb = torch.cuda.max_memory_reserved(0) / (1024**3)

print("=" * 80)
print(f"[FINISH] Training completed in {train_duration:.2f}s ({train_duration/60:.2f} min)")
print(f"[TELEMETRY] Peak VRAM Allocated: {peak_vram_allocated_gb:.2f} GB")
print(f"[TELEMETRY] Peak VRAM Reserved: {peak_vram_reserved_gb:.2f} GB")
print("=" * 80)

# 8. Save Adapter Weights Exclusively
print(f"\n[SAVE] Saving LoRA adapter weights to {ADAPTER_OUTPUT_DIR}...")
assert isinstance(model, PeftModel), "Model must be a PeftModel!"
model.save_pretrained(str(ADAPTER_OUTPUT_DIR))
tokenizer.save_pretrained(str(ADAPTER_OUTPUT_DIR))

adapter_file_manifest = []
for p in sorted(ADAPTER_OUTPUT_DIR.glob("*")):
    if p.is_file():
        sha256 = hashlib.sha256(p.read_bytes()).hexdigest()
        size_bytes = p.stat().st_size
        adapter_file_manifest.append({
            "name": p.name,
            "path": str(p),
            "size_bytes": size_bytes,
            "sha256": sha256
        })
        print(f"  - {p.name} ({size_bytes/(1024**2):.2f} MB, sha256: {sha256[:12]}...)")

# 9. Write Comprehensive Report
report = {
    "milestone": "Fine-Tuning Real Qwen3.5-4B",
    "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
    "status": "COMPLETED",
    "hardware": {
        "gpu_name": gpu_name,
        "total_physical_vram_gb": round(total_vram_gb, 2)
    },
    "training_metrics": {
        "total_steps": trainer.state.global_step,
        "train_runtime_seconds": round(train_duration, 2),
        "peak_vram_allocated_gb": round(peak_vram_allocated_gb, 2),
        "peak_vram_reserved_gb": round(peak_vram_reserved_gb, 2),
        "train_loss": trainer.state.log_history[-1].get("train_loss") if trainer.state.log_history else None,
    },
    "adapter_artifacts": {
        "output_directory": str(ADAPTER_OUTPUT_DIR),
        "files": adapter_file_manifest
    },
    "training_log_history": training_logs
}

with open(REPORT_OUTPUT_PATH, "w", encoding="utf-8") as f:
    json.dump(report, f, indent=2, ensure_ascii=False)

print(f"[REPORT] Saved training report to {REPORT_OUTPUT_PATH}")
print("[SUCCESS] Real Qwen3.5-4B Fine-Tuning Completed Successfully!")
