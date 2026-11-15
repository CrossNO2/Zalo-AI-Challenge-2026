# -*- coding: utf-8 -*-
"""Evaluate the SQL-writing adapter on a held-out business split."""
import argparse
import json
import os
import sys
import time
from pathlib import Path

import torch
from peft import PeftModel
from transformers import AutoModelForCausalLM, AutoTokenizer, BitsAndBytesConfig

from predict import CACHE, NORM, execute, extract_json, fmt

REPO = Path(__file__).resolve().parent.parent


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", default="Qwen/Qwen3.5-4B")
    ap.add_argument("--adapter", default=str(REPO / "qwen_pipeline" / "checkpoints" / "run1" / "final_adapter"))
    ap.add_argument("--data", default=str(REPO / "qwen_pipeline" / "data" / "val.jsonl"))
    ap.add_argument("--norm", default=str(NORM / "train"))
    ap.add_argument("--out", default=str(REPO / "qwen_pipeline" / "out" / "val_eval.json"))
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--max-new-tokens", type=int, default=120)
    args = ap.parse_args()

    rows = [json.loads(l) for l in open(args.data, encoding="utf-8") if l.strip()]
    if args.limit:
        rows = rows[:args.limit]
    tok = AutoTokenizer.from_pretrained(args.model, cache_dir=str(CACHE), trust_remote_code=True)
    if tok.pad_token is None:
        tok.pad_token = tok.eos_token
    tok.padding_side = "left"
    bnb = BitsAndBytesConfig(load_in_4bit=True, bnb_4bit_quant_type="nf4",
                             bnb_4bit_use_double_quant=True,
                             bnb_4bit_compute_dtype=torch.bfloat16,
                             bnb_4bit_quant_storage=torch.uint8)
    model = AutoModelForCausalLM.from_pretrained(
        args.model, quantization_config=bnb, device_map={"": 0}, dtype=torch.bfloat16,
        cache_dir=str(CACHE), trust_remote_code=True)
    if Path(args.adapter).exists():
        model = PeftModel.from_pretrained(model, args.adapter)
    model.eval()

    correct = wrong = abstain = 0
    details = []
    for i, r in enumerate(rows):
        msgs = r["messages"][:-1]
        text = tok.apply_chat_template(msgs, tokenize=False, add_generation_prompt=True,
                                       enable_thinking=False)
        inputs = tok(text, return_tensors="pt").to("cuda:0")
        with torch.no_grad():
            gen = model.generate(**inputs, max_new_tokens=args.max_new_tokens, do_sample=False,
                                 pad_token_id=tok.pad_token_id, eos_token_id=tok.eos_token_id)
        pred = tok.decode(gen[0][inputs["input_ids"].shape[1]:], skip_special_tokens=True)
        obj = extract_json(pred)
        got = None
        if obj:
            db = Path(args.norm) / f"{r['store']}.sqlite"
            got = execute(db, obj.get("sql", "")) if db.exists() else None
        gold = json.loads(r["messages"][-1]["content"])
        # gold answer is not stored in messages; recover from the SQL result of the gold query
        gold_val = execute(Path(args.norm) / f"{r['store']}.sqlite", gold["sql"])
        if got is None:
            abstain += 1
            status = "abstain"
        elif str(fmt(got, r["type"])) == str(fmt(gold_val, r["type"])):
            correct += 1
            status = "correct"
        else:
            wrong += 1
            status = "wrong"
        details.append({"id": r["custom_id"], "store": r["store"], "status": status,
                        "got": got, "gold": gold_val, "raw": pred[:500]})
        if (i + 1) % 20 == 0:
            print(f"{i+1}/{len(rows)} correct={correct} wrong={wrong} abstain={abstain}", flush=True)

    n = len(rows)
    pa = (correct - wrong) / n if n else 0.0
    out = {"n": n, "correct": correct, "wrong": wrong, "abstain": abstain,
           "coverage": (correct + wrong) / n if n else 0,
           "precision": correct / (correct + wrong) if correct + wrong else 0,
           "pa_on_answered_set": pa, "details": details}
    Path(args.out).parent.mkdir(parents=True, exist_ok=True)
    Path(args.out).write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({k: v for k, v in out.items() if k != "details"}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
