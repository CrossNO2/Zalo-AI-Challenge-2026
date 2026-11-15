# -*- coding: utf-8 -*-
"""Apply the OracleDSL router to Public and merge onto the v4b baseline."""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import joblib
import numpy as np
from scipy import sparse

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "engine_v5"))
from dm.question_features import all_features  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", required=True)
    ap.add_argument("--questions", required=True)
    ap.add_argument("--engine", required=True, help="public ungated submission with types")
    ap.add_argument("--engine-log", required=True, help="per_question log with route")
    ap.add_argument("--norm", required=True)
    ap.add_argument("--v4b", required=True)
    ap.add_argument("--sweep", required=True)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    art = joblib.load(args.model)
    qs = [json.loads(l) for l in open(args.questions, encoding="utf-8")]
    eng = {r["id"]: r for r in map(json.loads, open(args.engine, encoding="utf-8"))}
    logs = [json.loads(l) for l in open(args.engine_log, encoding="utf-8")]
    route = {r["id"]: r.get("route", "") for r in logs if r.get("route")}
    cards = {p.name.replace(".schema.json", ""): json.loads(p.read_text(encoding="utf-8"))
             for p in Path(args.norm).glob("*.schema.json")}
    base = {r["id"]: r for r in map(json.loads, open(args.v4b, encoding="utf-8"))}
    sweep = json.loads(Path(args.sweep).read_text(encoding="utf-8"))
    tier = sweep["tier1"]  # tier1 and tier2 have the same selected groups
    texts = [q["question"] for q in qs]
    X = sparse.hstack([art["word"].transform(texts), art["char"].transform(texts),
                       art["enc"].transform([[route.get(q["id"], "")] for q in qs]),
                       sparse.csr_matrix([[all_features(q["question"], cards.get(q["business_id"])).get(k, 0)
                                           for k in art["flag_keys"]] for q in qs])]).tocsr()
    prob = art["model"].predict_proba(X)
    classes = list(art["model"].classes_)
    out = []
    added = 0
    for i, q in enumerate(qs):
        qid = q["id"]
        if base[qid]["type"] != "abstain":
            out.append(base[qid])
            continue
        er = route.get(qid, "")
        k = int(np.argmax(prob[i]))
        pred = classes[k]
        p = float(prob[i][k])
        if pred not in tier or pred != er:
            out.append({"id": qid, "type": "abstain"})
            continue
        spec = tier[pred]
        if p < spec["tau"]:
            out.append({"id": qid, "type": "abstain"})
            continue
        e = eng.get(qid, {"id": qid, "type": "abstain"})
        if e["type"] == "abstain":
            out.append({"id": qid, "type": "abstain"})
            continue
        out.append(e)
        added += 1
    Path(args.out).write_text("\n".join(json.dumps(r, ensure_ascii=False) for r in out) + "\n", encoding="utf-8")
    from collections import Counter
    print("added", added, Counter(r["type"] for r in out))


if __name__ == "__main__":
    main()
