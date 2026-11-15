# -*- coding: utf-8 -*-
"""Model-as-router evaluation on train (Task 03, 1a)."""
from __future__ import annotations

import argparse
import datetime as dt
import json
import re
import sys
from pathlib import Path

import torch
from transformers import AutoModelForCausalLM, AutoTokenizer, BitsAndBytesConfig

REPO = Path("/app")
sys.path.insert(0, str(REPO / "engine_v5"))
from dm.build_sql_sft import dataset_from_db
from dm.engine import answer as engine_answer

ROUTES = ["REVENUE", "ORDER_COUNT", "CANCEL_COUNT", "PEAK_DAY", "DAYS_ABOVE",
          "ORDERS_ABOVE", "ITEM_REVENUE", "ITEM_QTY", "AOV", "PERCENT",
          "TRADEIN_SUM", "WARRANTY_COUNT", "USED_PHONE_QTY", "LIST", "UNANSWERABLE"]

SYSTEM = (
    "You are a Vietnamese business-question router. Return ONLY JSON "
    "{\"route\": one of " + str(ROUTES) + ", \"answer_type\": one of "
    "[\"number\",\"percent\",\"date\",\"list\",\"string\",\"boolean\",\"table\",\"unanswerable\"]}. "
    "No prose."
)


def parse(text):
    a, b = text.find("{"), text.rfind("}")
    if a < 0 or b <= a:
        return None
    try:
        return json.loads(text[a:b + 1])
    except Exception:
        return None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--questions", required=True)
    ap.add_argument("--norm", required=True)
    ap.add_argument("--model", default="/models/Qwen3.5-4B")
    ap.add_argument("--n", type=int, default=100)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    qs = [json.loads(l) for l in open(args.questions, encoding="utf-8")][:args.n]
    ds = {}
    recs = []
    for q in qs:
        sid = q["business_id"]
        db = Path(args.norm) / f"{sid}.sqlite"
        if not db.exists():
            continue
        if sid not in ds:
            ds[sid] = dataset_from_db(db, sid)
        v, ev = engine_answer(ds[sid], q["question"], dt.date.fromisoformat(q["as_of_date"]))
        recs.append({"q": q, "engine": ev.metric if v is not None else "ABSTAIN"})

    tok = AutoTokenizer.from_pretrained(args.model, trust_remote_code=True, local_files_only=True)
    if tok.pad_token is None:
        tok.pad_token = tok.eos_token
    tok.padding_side = "left"
    bnb = BitsAndBytesConfig(load_in_4bit=True, bnb_4bit_quant_type="nf4",
                             bnb_4bit_use_double_quant=True, bnb_4bit_compute_dtype=torch.bfloat16)
    model = AutoModelForCausalLM.from_pretrained(args.model, quantization_config=bnb,
                                                 device_map={"": 0}, dtype=torch.bfloat16,
                                                 trust_remote_code=True, local_files_only=True)
    model.eval()
    out = []
    for i, r in enumerate(recs):
        q = r["q"]
        msg = [{"role": "system", "content": SYSTEM},
               {"role": "user", "content": q["question"] + "\nas_of=" + q["as_of_date"]}]
        text = tok.apply_chat_template(msg, tokenize=False, add_generation_prompt=True,
                                       enable_thinking=False)
        inp = tok(text, return_tensors="pt").to("cuda:0")
        with torch.no_grad():
            gen = model.generate(**inp, max_new_tokens=32, do_sample=False,
                                 pad_token_id=tok.pad_token_id, eos_token_id=tok.eos_token_id)
        pred = tok.decode(gen[0][inp["input_ids"].shape[1]:], skip_special_tokens=True)
        obj = parse(pred) or {}
        out.append({"id": q["id"], "store": q["business_id"], "engine_route": r["engine"],
                    "model_route": obj.get("route"), "model_type": obj.get("answer_type"),
                    "raw": pred[:200], "agree": obj.get("route") == r["engine"]})
        if i % 10 == 0:
            print(i, sum(x["agree"] for x in out), flush=True)
    Path(args.out).write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
    print("n", len(out), "agree", sum(x["agree"] for x in out),
          "rate", round(sum(x["agree"] for x in out) / max(len(out), 1), 3))


if __name__ == "__main__":
    main()
