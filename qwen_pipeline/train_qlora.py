# -*- coding: utf-8 -*-
"""DataMate Qwen3.5-4B QLoRA trainer for the SQL-plan pipeline.

Run from the repository root with the experiment venv:
  python qwen_pipeline/train_qlora.py --train qwen_pipeline/data/train.jsonl \
      --val qwen_pipeline/data/val.jsonl --out qwen_pipeline/checkpoints/run1
"""
import argparse
import json
import os
import sys
import time

import torch
from datasets import Dataset
from peft import LoraConfig, get_peft_model, prepare_model_for_kbit_training
from transformers import (AutoModelForCausalLM, AutoTokenizer, BitsAndBytesConfig,
                          TrainerCallback)
from trl import SFTConfig, SFTTrainer

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CACHE = os.path.join(REPO, "experiments", "overnight_autonomous_qlora", "cache")
os.environ.setdefault("HF_HOME", CACHE)
os.environ.setdefault("TOKENIZERS_PARALLELISM", "false")
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")


class VRAM(TrainerCallback):
    def on_step_end(self, args, state, control, **kwargs):
        if state.global_step % 10 == 0 and torch.cuda.is_available():
            print(f"[VRAM] step={state.global_step} "
                  f"peak={torch.cuda.max_memory_allocated(0)/2**20:.0f}MiB", flush=True)


def load_data(path, tok, max_len):
    rows = [json.loads(l) for l in open(path, encoding="utf-8") if l.strip()]
    out = []
    for r in rows:
        text = tok.apply_chat_template(r["messages"], tokenize=False,
                                       add_generation_prompt=False, enable_thinking=False)
        ids = tok(text, add_special_tokens=False)["input_ids"]
        if len(ids) > max_len:
            continue
        out.append({"text": text, "custom_id": r.get("custom_id", "")})
    return Dataset.from_list(out)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", default="Qwen/Qwen3.5-4B")
    ap.add_argument("--train", default="qwen_pipeline/data/train.jsonl")
    ap.add_argument("--val", default="qwen_pipeline/data/val.jsonl")
    ap.add_argument("--out", default="qwen_pipeline/checkpoints/run1")
    ap.add_argument("--max-length", type=int, default=1024)
    ap.add_argument("--epochs", type=float, default=3.0)
    ap.add_argument("--batch", type=int, default=1)
    ap.add_argument("--grad-accum", type=int, default=8)
    ap.add_argument("--lr", type=float, default=1e-4)
    ap.add_argument("--max-steps", type=int, default=-1)
    args = ap.parse_args()

    tok = AutoTokenizer.from_pretrained(args.model, cache_dir=CACHE, trust_remote_code=True)
    if tok.pad_token is None:
        tok.pad_token = tok.eos_token
    tok.padding_side = "right"
    train = load_data(args.train, tok, args.max_length)
    val = load_data(args.val, tok, args.max_length)
    print(f"[DATA] train={len(train)} val={len(val)} max_len={args.max_length}")

    bnb = BitsAndBytesConfig(load_in_4bit=True, bnb_4bit_quant_type="nf4",
                             bnb_4bit_use_double_quant=True,
                             bnb_4bit_compute_dtype=torch.bfloat16,
                             bnb_4bit_quant_storage=torch.uint8)
    model = AutoModelForCausalLM.from_pretrained(
        args.model, quantization_config=bnb, device_map={"": 0},
        dtype=torch.bfloat16, cache_dir=CACHE, trust_remote_code=True)
    model = prepare_model_for_kbit_training(model, use_gradient_checkpointing=True)
    model.config.use_cache = False

    targets = ["q_proj", "k_proj", "v_proj", "o_proj", "gate_proj", "up_proj",
               "down_proj", "in_proj_qkv", "in_proj_z", "in_proj_b", "in_proj_a", "out_proj"]
    names = {n for n, _ in model.named_modules()}
    targets = [t for t in targets if any(t in n for n in names)]
    model = get_peft_model(model, LoraConfig(
        task_type="CAUSAL_LM", r=16, lora_alpha=32, lora_dropout=0.05,
        bias="none", target_modules=targets))
    model.print_trainable_parameters()

    os.makedirs(args.out, exist_ok=True)
    cfg = SFTConfig(
        output_dir=args.out, num_train_epochs=args.epochs, max_steps=args.max_steps,
        per_device_train_batch_size=args.batch, per_device_eval_batch_size=1,
        gradient_accumulation_steps=args.grad_accum, learning_rate=args.lr,
        lr_scheduler_type="cosine", warmup_steps=5, weight_decay=0.01,
        max_grad_norm=0.3, gradient_checkpointing=True,
        gradient_checkpointing_kwargs={"use_reentrant": False},
        fp16=False, bf16=True, optim="paged_adamw_8bit",
        logging_steps=5, eval_strategy="no", save_strategy="no",
        save_total_limit=1, load_best_model_at_end=False,
        seed=42, max_length=args.max_length, dataset_text_field="text",
        report_to="none")
    trainer = SFTTrainer(model=model, args=cfg, train_dataset=train,
                         eval_dataset=val, callbacks=[VRAM()])
    t0 = time.time()
    trainer.train()
    final = os.path.join(args.out, "final_adapter")
    trainer.save_model(final)
    tok.save_pretrained(final)
    metrics = {"train_time_s": round(time.time() - t0, 1),
               "train_samples": len(train), "val_samples": len(val),
               "final_adapter": final}
    with open(os.path.join(args.out, "run_metrics.json"), "w", encoding="utf-8") as fh:
        json.dump(metrics, fh, ensure_ascii=False, indent=2)
    print(json.dumps(metrics, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
