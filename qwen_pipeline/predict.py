# -*- coding: utf-8 -*-
"""Offline inference: Qwen writes SQL, a deterministic executor answers.

Usage:
  python qwen_pipeline/predict.py --split public_test --out qwen_pipeline/out/public.jsonl
"""
import argparse
import datetime as dt
import json
import os
import re
import sqlite3
import sys
import time
from pathlib import Path

import torch
from peft import PeftModel
from transformers import AutoModelForCausalLM, AutoTokenizer, BitsAndBytesConfig

REPO = Path(__file__).resolve().parent.parent
CACHE = REPO / "experiments" / "overnight_autonomous_qlora" / "cache"
NORM = REPO / "engine_v5" / "reports" / "normalized"
if not NORM.exists():
    NORM = REPO / "datamate" / "reports" / "normalized"

SYSTEM = (
    "You are DataMate, a Vietnamese tabular QA planner. Convert the question into ONE read-only SQLite SELECT query "
    "over the normalized schema. Output ONLY compact JSON: {\"sql\": \"SELECT ...\", \"type\": \"number|date\"}. "
    "Never invent columns. Use the provided as-of date for relative periods. Reply abstain when the schema cannot answer.\n\n"
)
BAD_SQL = re.compile(r"\b(insert|update|delete|drop|alter|attach|detach|pragma|create|replace)\b", re.I)


def schema_text(card):
    items = ", ".join(card.get("top_items") or [])[:1600]
    staff = ", ".join(card.get("staff") or [])[:500]
    statuses = ", ".join(card.get("statuses") or [])
    return (
        "NORMALIZED SQLITE SCHEMA\n"
        "orders(order_id TEXT, date TEXT 'YYYY-MM-DD', revenue REAL, status TEXT, staff TEXT, customer TEXT)\n"
        "lines(order_id TEXT, date TEXT, item TEXT, qty_base REAL, qty_sold REAL, unit TEXT, revenue REAL, status TEXT, staff TEXT)\n"
        "Rules: revenue is after line-level discount; exclude status 'cancel' and 'return' for revenue and order counts; "
        "order date is the order's date column; dates are inclusive; money is integer VND.\n"
        f"business={card['business_id']} range={card['date_min']}..{card['date_max']} "
        f"orders={card['n_orders']} lines={card['n_lines']} statuses=[{statuses}]\n"
        f"items_sample=[{items}]\nstaff_sample=[{staff}]"
    )


def extract_json(text):
    text = text.strip()
    if "```" in text:
        text = re.sub(r"^```[a-zA-Z]*", "", text).split("```")[0].strip()
    a, b = text.find("{"), text.rfind("}")
    if a >= 0 and b > a:
        text = text[a:b + 1]
    try:
        return json.loads(text)
    except Exception:
        return None


def execute(db, sql):
    if not sql or not re.match(r"^\s*(select|with)\b", sql, re.I) or BAD_SQL.search(sql) or ";" in sql.strip().rstrip(";"):
        return None
    con = sqlite3.connect(f"file:{db}?mode=ro", uri=True)
    con.execute("PRAGMA query_only = ON")
    try:
        row = con.execute(sql).fetchone()
        return None if row is None else row[0]
    except Exception:
        return None
    finally:
        con.close()


def fmt(value, typ):
    if value is None:
        return None
    if typ == "date":
        return str(value)
    if isinstance(value, (int, float)) and not isinstance(value, bool):
        return int(value) if abs(value - round(value)) < 1e-6 else round(float(value), 2)
    return str(value)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", default="Qwen/Qwen3.5-4B")
    ap.add_argument("--adapter", default=str(REPO / "qwen_pipeline" / "checkpoints" / "run1" / "final_adapter"))
    ap.add_argument("--questions", default=str(REPO / "public_test" / "public_test" / "questions.jsonl"))
    ap.add_argument("--norm", default=str(NORM / "public"))
    ap.add_argument("--out", default=str(REPO / "qwen_pipeline" / "out" / "public.jsonl"))
    ap.add_argument("--log-dir", default=str(REPO / "qwen_pipeline" / "out" / "logs"))
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--max-new-tokens", type=int, default=220)
    args = ap.parse_args()

    qs = [json.loads(l) for l in open(args.questions, encoding="utf-8") if l.strip()]
    if args.limit:
        qs = qs[:args.limit]
    out_path = Path(args.out)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    Path(args.log_dir).mkdir(parents=True, exist_ok=True)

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

    cards = {}
    for p in Path(args.norm).glob("*.schema.json"):
        cards[p.name.replace(".schema.json", "")] = json.loads(p.read_text(encoding="utf-8"))

    answered = abstained = 0
    with open(out_path, "w", encoding="utf-8") as out, \
            open(Path(args.log_dir) / f"{out_path.stem}_log.jsonl", "w", encoding="utf-8") as log:
        for i, q in enumerate(qs):
            t0 = time.time()
            card = cards.get(q["business_id"])
            rec = {"id": q["id"], "type": "abstain"}
            detail = {"id": q["id"], "business_id": q["business_id"], "question": q["question"]}
            if card:
                msgs = [{"role": "system", "content": SYSTEM + schema_text(card)},
                        {"role": "user", "content": f"Câu hỏi: {q['question']}\nNgày neo (as-of): {q['as_of_date']}"}]
                text = tok.apply_chat_template(msgs, tokenize=False, add_generation_prompt=True,
                                               enable_thinking=False)
                inputs = tok(text, return_tensors="pt").to("cuda:0")
                with torch.no_grad():
                    gen = model.generate(**inputs, max_new_tokens=args.max_new_tokens,
                                         do_sample=False, pad_token_id=tok.pad_token_id,
                                         eos_token_id=tok.eos_token_id)
                pred = tok.decode(gen[0][inputs["input_ids"].shape[1]:], skip_special_tokens=True)
                obj = extract_json(pred)
                detail["raw"] = pred[:1000]
                if obj:
                    sql = obj.get("sql", "")
                    db = Path(args.norm) / f"{q['business_id']}.sqlite"
                    val = execute(db, sql) if db.exists() else None
                    typ = obj.get("type", "number")
                    if val is not None:
                        rec = {"id": q["id"], "type": typ, "answer": fmt(val, typ)}
                        answered += 1
                    detail.update({"sql": sql, "value": val})
            if rec["type"] == "abstain":
                abstained += 1
            detail["elapsed_s"] = round(time.time() - t0, 2)
            out.write(json.dumps(rec, ensure_ascii=False) + "\n")
            log.write(json.dumps(detail, ensure_ascii=False) + "\n")
            if (i + 1) % 20 == 0:
                print(f"[{i+1}/{len(qs)}] answered={answered} abstain={abstained}", flush=True)
    print(f"done answered={answered} abstain={abstained} -> {out_path}")


if __name__ == "__main__":
    main()
