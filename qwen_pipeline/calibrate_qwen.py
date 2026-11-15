# -*- coding: utf-8 -*-
"""Day A: calibrate Qwen fallback precision/coverage on train abstain questions."""
from __future__ import annotations

import argparse
import datetime as dt
import json
import re
import sqlite3
import sys
from pathlib import Path

import torch
from transformers import AutoModelForCausalLM, AutoTokenizer, BitsAndBytesConfig

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "engine_v5"))
from dm.build_sql_sft import dataset_from_db  # noqa: E402
from dm.engine import answer as engine_answer  # noqa: E402

SYSTEM = (
    "You are DataMate. Convert the Vietnamese question into ONE read-only SQLite SELECT "
    "over orders(order_id,date,revenue,status,staff,customer) and "
    "lines(order_id,date,item,qty_base,qty_sold,unit,revenue,status,staff). "
    "Output ONLY JSON {\"sql\":\"SELECT ...\",\"type\":\"number|date\"}. "
    "Exclude status 'cancel'/'return' for revenue and counts. Use the as-of date.\n\n")
BAD = re.compile(r"\b(insert|update|delete|drop|alter|attach|pragma|create|replace)\b", re.I)


def schema_text(card):
    return (f"business={card['business_id']} range={card['date_min']}..{card['date_max']} "
            f"orders={card['n_orders']} lines={card['n_lines']} statuses=[{', '.join(card.get('statuses') or [])}]\n"
            f"items_sample=[{', '.join((card.get('top_items') or [])[:25])}]\n"
            f"staff_sample=[{', '.join((card.get('staff') or [])[:8])}]")


def extract_json(text):
    if "```" in text:
        text = re.sub(r"^```[a-zA-Z]*", "", text).split("```")[0]
    a, b = text.find("{"), text.rfind("}")
    if a >= 0 and b > a:
        text = text[a:b + 1]
    try:
        return json.loads(text)
    except Exception:
        return None


def exec_sql(db, sql):
    if not sql or not re.match(r"^\s*(select|with)\b", sql, re.I) or BAD.search(sql):
        return None
    con = sqlite3.connect(f"file:{db}?mode=ro", uri=True)
    con.execute("PRAGMA query_only=ON")
    try:
        row = con.execute(sql).fetchone()
        return None if row is None else row[0]
    except Exception:
        return None
    finally:
        con.close()


def same(a, b, typ):
    if a is None or b is None:
        return False
    if typ == "date":
        return str(a)[:10] == str(b)[:10]
    try:
        x, y = float(a), float(b)
        return abs(x - y) <= max(1e-6, abs(y) * 1e-6)
    except Exception:
        return str(a).strip().lower() == str(b).strip().lower()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--questions", required=True)
    ap.add_argument("--answers", required=True)
    ap.add_argument("--norm", required=True)
    ap.add_argument("--model", required=True)
    ap.add_argument("--n", type=int, default=100)
    ap.add_argument("--samples", type=int, default=2)
    ap.add_argument("--max-new-tokens", type=int, default=128)
    ap.add_argument("--out", default="reports/qwen_calibration_dayA.json")
    args = ap.parse_args()

    qs = [json.loads(l) for l in open(args.questions, encoding="utf-8") if l.strip()]
    ans = {json.loads(l)["id"]: json.loads(l) for l in open(args.answers, encoding="utf-8")}
    cards = {p.name.replace(".schema.json", ""): json.loads(p.read_text(encoding="utf-8"))
             for p in Path(args.norm).glob("*.schema.json")}
    ds = {}
    picked = []
    for q in qs:
        if q["business_id"] not in cards:
            continue
        db = Path(args.norm) / f"{q['business_id']}.sqlite"
        if not db.exists():
            continue
        if q["business_id"] not in ds:
            ds[q["business_id"]] = dataset_from_db(db, q["business_id"])
        val, ev = engine_answer(ds[q["business_id"]], q["question"],
                                dt.date.fromisoformat(q["as_of_date"]))
        if val is None and q["id"] in ans and ans[q["id"]]["type"] in ("number", "date"):
            picked.append(q)
        if len(picked) >= args.n:
            break
    print(f"picked={len(picked)}", flush=True)

    tok = AutoTokenizer.from_pretrained(args.model, trust_remote_code=True, local_files_only=True)
    if tok.pad_token is None:
        tok.pad_token = tok.eos_token
    tok.padding_side = "left"
    bnb = BitsAndBytesConfig(load_in_4bit=True, bnb_4bit_quant_type="nf4",
                             bnb_4bit_use_double_quant=True, bnb_4bit_compute_dtype=torch.bfloat16)
    model = AutoModelForCausalLM.from_pretrained(
        args.model, quantization_config=bnb, device_map={"": 0},
        dtype=torch.bfloat16, trust_remote_code=True, local_files_only=True)
    model.eval()

    rows = []
    for i, q in enumerate(picked):
        card = cards[q["business_id"]]
        db = Path(args.norm) / f"{q['business_id']}.sqlite"
        gold = ans[q["id"]]
        msgs = [{"role": "system", "content": SYSTEM + schema_text(card)},
                {"role": "user", "content": f"Câu hỏi: {q['question']}\nNgày neo: {q['as_of_date']}"}]
        text = tok.apply_chat_template(msgs, tokenize=False, add_generation_prompt=True, enable_thinking=False)
        inp = tok(text, return_tensors="pt").to("cuda:0")
        vals = []
        for _ in range(args.samples):
            with torch.no_grad():
                gen = model.generate(**inp, max_new_tokens=args.max_new_tokens, do_sample=True,
                                     temperature=0.7, top_p=0.9, pad_token_id=tok.pad_token_id,
                                     eos_token_id=tok.eos_token_id)
            pred = tok.decode(gen[0][inp["input_ids"].shape[1]:], skip_special_tokens=True)
            obj = extract_json(pred)
            if not obj or not obj.get("sql"):
                vals.append(None)
                continue
            v = exec_sql(db, obj["sql"])
            if obj.get("type") == "number" and not isinstance(v, (int, float)):
                v = None
            if obj.get("type") == "date" and not isinstance(v, str):
                v = None
            vals.append(v)
        valid = [v for v in vals if v is not None]
        agree = len(valid) == args.samples and all(same(v, valid[0], gold["type"]) for v in valid)
        correct = agree and same(valid[0], gold["answer"], gold["type"])
        rows.append({"id": q["id"], "store": q["business_id"], "type": gold["type"],
                     "gold": gold["answer"], "vals": vals, "agree": bool(agree), "correct": bool(correct)})
        if i % 10 == 0:
            print(f"{i}/{len(picked)} agree={sum(r['agree'] for r in rows)} "
                  f"correct={sum(r['correct'] for r in rows)}", flush=True)

    total = len(rows)
    out = {"n": total, "samples": args.samples, "thresholds": {}}
    for k in range(1, args.samples + 1):
        acc = [r for r in rows if r["agree"] and sum(v is not None for v in r["vals"]) >= k]
        ok = sum(1 for r in acc if r["correct"])
        out["thresholds"][f"agree>={k}"] = {
            "accepted": len(acc), "coverage": round(len(acc) / total, 4) if total else 0,
            "precision": round(ok / len(acc), 4) if acc else 0}
    out["rows"] = rows
    Path(args.out).parent.mkdir(parents=True, exist_ok=True)
    Path(args.out).write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({k: v for k, v in out.items() if k != "rows"}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
