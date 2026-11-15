# -*- coding: utf-8 -*-
"""Score a Docker submission against the train gold, with per-question verdicts.

Usage:
  python eval/score_train.py \
    --submission eval/run_train_dayc/submission.jsonl \
    --questions  train/train/questions.jsonl \
    --answers    train/train/answers.jsonl \
    --norm       eval/run_train_dayc/normalized \
    --out-jsonl  eval/train_scored_dayc.jsonl \
    --out-summary eval/train_scored_dayc.summary.json
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import re
import sys
import unicodedata
from collections import Counter, defaultdict
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO))


def fold(s):
    s = unicodedata.normalize("NFD", str(s or "").lower())
    s = "".join(c for c in s if unicodedata.category(c) != "Mn")
    s = s.replace("đ", "d")
    s = re.sub(r"[^a-z0-9]+", " ", s)
    return re.sub(r"\s+", " ", s).strip()


def num(v):
    if isinstance(v, bool):
        return None
    if isinstance(v, (int, float)):
        return float(v)
    if not isinstance(v, str):
        return None
    s = v.strip().replace("\u00a0", " ")
    mult = 1.0
    if re.search(r"triệu|trieu", s, re.I):
        mult = 1_000_000
    elif re.search(r"nghìn|nghin|k\b", s, re.I):
        mult = 1_000
    s = re.sub(r"(triệu|trieu|nghìn|nghin|vnđ|vnd|đ|%)", "", s, flags=re.I)
    s = s.replace(" ", "")
    # 1.234.567 (vi) vs 1,234,567 (en)
    if re.fullmatch(r"-?\d{1,3}([.,]\d{3})+", s):
        s = s.replace(".", "").replace(",", ".")
    else:
        s = s.replace(",", ".")
    try:
        return float(s) * mult
    except Exception:
        return None


def dates(v):
    if not isinstance(v, str):
        return None
    s = v.strip()
    for fmt in ("%Y-%m-%d", "%Y-%m", "%d/%m/%Y", "%d-%m-%Y", "%m/%Y", "%d/%m/%y"):
        try:
            return dt.datetime.strptime(s, fmt).date().replace(day=1) if fmt in ("%Y-%m", "%m/%Y") else dt.datetime.strptime(s, fmt).date()
        except Exception:
            pass
    m = re.fullmatch(r"(\d{4})-(\d{2})", s)
    if m:
        return dt.date(int(m.group(1)), int(m.group(2)), 1)
    return None


def fmt_ok(pred, typ):
    if typ == "number":
        return isinstance(pred, (int, float)) and not isinstance(pred, bool)
    if typ == "percent":
        return isinstance(pred, (int, float)) and not isinstance(pred, bool)
    if typ == "date":
        return isinstance(pred, str) and bool(re.fullmatch(r"\d{4}-\d{2}(-\d{2})?", pred))
    if typ == "boolean":
        return isinstance(pred, bool)
    if typ == "string":
        return isinstance(pred, str)
    if typ == "list":
        return isinstance(pred, list)
    if typ == "table":
        return isinstance(pred, dict) and isinstance(pred.get("columns"), list) and isinstance(pred.get("rows"), list)
    return False


def val_match(pred, gold, typ, alias=None):
    if typ in ("number", "percent"):
        p, g = num(pred), num(gold)
        if p is None or g is None:
            return False
        if typ == "percent" and 0 < abs(p) <= 1 and abs(g) > 1:
            p *= 100
        return abs(p - g) <= max(1e-6, abs(g) * 1e-9)
    if typ == "date":
        return dates(pred) == dates(gold)
    if typ == "boolean":
        return isinstance(pred, bool) and pred == gold
    if typ == "string":
        cands = [gold] + [a for a in (alias or []) if isinstance(a, str)]
        return any(fold(pred) == fold(c) for c in cands)
    if typ == "list":
        if isinstance(pred, str):
            pred = [x for x in re.split(r",|;", pred) if x.strip()]
        if not isinstance(pred, list) or len(pred) != len(gold):
            return False
        for i, (p, g) in enumerate(zip(pred, gold)):
            al = alias[i] if alias and i < len(alias) and isinstance(alias[i], list) else []
            if isinstance(g, (int, float)) and not isinstance(g, bool):
                if num(p) is None or abs(num(p) - float(g)) > 1e-6:
                    return False
            else:
                cands = [str(g)] + [str(a) for a in al]
                if not any(fold(p) == fold(c) for c in cands):
                    return False
        return True
    if typ == "table":
        if not isinstance(pred, dict):
            return False
        pcols = [fold(c) for c in pred.get("columns") or []]
        gcols = [fold(c) for c in (gold.get("columns") or [])]
        grows = gold.get("rows") or []
        prows = pred.get("rows") or []
        if len(prows) != len(grows) or len(pcols) != len(gcols):
            return False
        if pcols != gcols:
            return False
        # match rows order-insensitively by first-column value/alias
        used = set()
        for ri, gr in enumerate(grows):
            al = alias[ri] if alias and ri < len(alias) else []
            cands = [str(gr[0])] + [str(a) for a in al]
            hit = None
            for j, pr in enumerate(prows):
                if j in used or not isinstance(pr, list) or not pr:
                    continue
                if any(fold(pr[0]) == fold(c) for c in cands):
                    hit = j
                    break
            if hit is None:
                return False
            used.add(hit)
            pr = prows[hit]
            if len(pr) != len(gr):
                return False
            for c, (pv, gv) in enumerate(zip(pr[1:], gr[1:])):
                if isinstance(gv, (int, float)) and not isinstance(gv, bool):
                    if num(pv) is None or abs(num(pv) - float(gv)) > 1e-6:
                        return False
                elif fold(pv) != fold(gv):
                    return False
        return True
    return False


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--submission", required=True)
    ap.add_argument("--questions", required=True)
    ap.add_argument("--answers", required=True)
    ap.add_argument("--norm", required=True)
    ap.add_argument("--out-jsonl", required=True)
    ap.add_argument("--out-summary", required=True)
    ap.add_argument("--route", action="store_true", help="recompute engine route/metric per question")
    args = ap.parse_args()

    qs = {json.loads(l)["id"]: json.loads(l) for l in open(args.questions, encoding="utf-8")}
    gold = {json.loads(l)["id"]: json.loads(l) for l in open(args.answers, encoding="utf-8")}
    sub = {}
    for l in open(args.submission, encoding="utf-8"):
        r = json.loads(l)
        sub[r["id"]] = r

    routes = {}
    if args.route:
        sys.path.insert(0, str(REPO / "engine_v5"))
        from dm.build_sql_sft import dataset_from_db
        from dm.engine import answer as engine_answer
        ds_cache = {}

    rows = []
    for qid, g in gold.items():
        q = qs.get(qid, {})
        p = sub.get(qid, {"id": qid, "type": "abstain"})
        ptype = p.get("type", "abstain")
        gtype = g["type"]
        route = ""
        if args.route and ptype != "abstain":
            try:
                sid = q["business_id"]
                db = Path(args.norm) / f"{sid}.sqlite"
                if sid not in ds_cache:
                    ds_cache[sid] = dataset_from_db(db, sid)
                _, ev = engine_answer(ds_cache[sid], q["question"],
                                      dt.date.fromisoformat(q["as_of_date"]))
                route = ev.metric or ""
            except Exception:
                route = "ROUTE_ERROR"

        if ptype == "abstain":
            verdict = "abstain"
        elif gtype == "unanswerable":
            verdict = "correct" if ptype == "unanswerable" else "wrong_value"
        elif ptype != gtype:
            verdict = "wrong_format" if val_match(p.get("answer"), g["answer"], gtype, g.get("alias")) else "wrong_value"
        elif not fmt_ok(p.get("answer"), gtype):
            verdict = "wrong_format" if val_match(p.get("answer"), g["answer"], gtype, g.get("alias")) else "wrong_value"
        elif val_match(p.get("answer"), g["answer"], gtype, g.get("alias")):
            verdict = "correct"
        else:
            verdict = "wrong_value"

        rows.append({
            "qid": qid, "store": q.get("business_id"), "gold_type": gtype,
            "pred_type": ptype, "route": route, "archetype": "",
            "pred": p.get("answer"), "gold": g.get("answer"), "verdict": verdict,
        })

    out = Path(args.out_jsonl)
    out.parent.mkdir(parents=True, exist_ok=True)
    with open(out, "w", encoding="utf-8") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")

    c = Counter(r["verdict"] for r in rows)
    net = c["correct"] - c["wrong_value"] - c["wrong_format"]
    summary = {"n": len(rows), **c,
               "answered": sum(1 for r in rows if r["pred_type"] != "abstain"),
               "net": net, "accuracy": round(c["correct"] / len(rows), 4),
               "pa_1000": round(net / len(rows), 4)}
    Path(args.out_summary).write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
