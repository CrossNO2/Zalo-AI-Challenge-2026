# -*- coding: utf-8 -*-
"""Apply the OracleDSL router on top of a v4b submission (Docker runtime)."""
from __future__ import annotations

import argparse
import datetime as dt
import json
import sys
from pathlib import Path

import joblib
import numpy as np
from scipy import sparse

REPO = Path("/app")
sys.path.insert(0, str(REPO / "engine_v5"))
from dm.build_sql_sft import dataset_from_db  # noqa: E402
from dm.engine import answer as engine_answer  # noqa: E402
from dm.question_features import all_features  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--questions", default="/data/questions.jsonl")
    ap.add_argument("--norm", default="/result/normalized")
    ap.add_argument("--base", default="/result/submission_base.jsonl")
    ap.add_argument("--out", default="/result/submission.jsonl")
    ap.add_argument("--model", default="/app/qwen_pipeline/oracle_router.joblib")
    ap.add_argument("--gate", default="/app/qwen_pipeline/gate_config_v5.json")
    ap.add_argument("--tier", default="tier1")
    args = ap.parse_args()
    art = joblib.load(args.model)
    qs = [json.loads(l) for l in open(args.questions, encoding="utf-8")]
    base = {r["id"]: r for r in map(json.loads, open(args.base, encoding="utf-8"))}
    cards = {p.name.replace(".schema.json", ""): json.loads(p.read_text(encoding="utf-8"))
             for p in Path(args.norm).glob("*.schema.json")}
    sweep = json.loads(Path(args.gate).read_text(encoding="utf-8"))
    tier = sweep[args.tier]
    datasets = {}
    routes = []
    vals = {}
    for q in qs:
        sid = q["business_id"]
        db = Path(args.norm) / f"{sid}.sqlite"
        if not db.exists():
            routes.append(""); continue
        if sid not in datasets:
            datasets[sid] = dataset_from_db(db, sid)
        v, ev = engine_answer(datasets[sid], q["question"],
                              dt.date.fromisoformat(q["as_of_date"]))
        routes.append(ev.metric if v is not None else "")
        if v is not None:
            typ = "date" if ev.metric == "PEAK_DAY" else ("percent" if ev.metric == "PERCENT" else "number")
            vals[q["id"]] = {"id": q["id"], "type": typ, "answer": v}
    X = sparse.hstack([art["word"].transform([q["question"] for q in qs]),
                       art["char"].transform([q["question"] for q in qs]),
                       art["enc"].transform([[routes[i]] for i in range(len(qs))]),
                       sparse.csr_matrix([[all_features(q["question"], cards.get(q["business_id"])).get(k, 0)
                                           for k in art["flag_keys"]] for q in qs])]).tocsr()
    prob = art["model"].predict_proba(X)
    classes = list(art["model"].classes_)
    out = []
    added = 0
    for i, q in enumerate(qs):
        b = base.get(q["id"], {"id": q["id"], "type": "abstain"})
        if b["type"] != "abstain":
            out.append(b); continue
        er = routes[i]
        k = int(np.argmax(prob[i])); pred = classes[k]; p = float(prob[i][k])
        if pred not in tier or pred != er or p < tier[pred]["tau"]:
            out.append({"id": q["id"], "type": "abstain"}); continue
        v = vals.get(q["id"])
        if not v:
            out.append({"id": q["id"], "type": "abstain"}); continue
        out.append(v); added += 1
    Path(args.out).write_text("\n".join(json.dumps(r, ensure_ascii=False) for r in out) + "\n", encoding="utf-8")
    print(json.dumps({"n": len(out), "added": added}))


if __name__ == "__main__":
    main()
