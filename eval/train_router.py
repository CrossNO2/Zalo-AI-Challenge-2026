# -*- coding: utf-8 -*-
"""Train a lightweight OracleDSL router and evaluate it out-of-fold by store.

Inputs: eval/oracle_dsl.jsonl labels, eval/train_scored_s1.jsonl engine routes.
Model: TF-IDF (word 1-3 + char 3-5) + engine-route one-hot + question/schema flags,
Calibrated LogisticRegression. No transformer training.
"""
from __future__ import annotations

import argparse
import json
import math
import sys
from collections import defaultdict
from pathlib import Path

import joblib
import numpy as np
from scipy import sparse
from sklearn.calibration import CalibratedClassifierCV
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import OneHotEncoder

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "engine_v5"))
from dm.question_features import all_features  # noqa: E402

INTENTS = ["OTHER", "REVENUE", "PERCENT", "ORDER_COUNT", "PEAK_DAY", "CANCEL_COUNT",
           "ITEM_QTY", "AOV", "UNANSWERABLE", "ITEM_REVENUE", "ORDERS_ABOVE", "DAYS_ABOVE"]


def wilson(k, n, z=1.96):
    if n == 0:
        return 0.0
    p = k / n
    d = 1 + z * z / n
    c = p + z * z / (2 * n)
    r = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return max(0.0, (c - r) / d)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--labels", required=True)
    ap.add_argument("--scored", required=True)
    ap.add_argument("--norm", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--report", required=True)
    args = ap.parse_args()
    labels = [json.loads(l) for l in open(args.labels, encoding="utf-8")]
    scored = {x["qid"]: x for x in map(json.loads, open(args.scored, encoding="utf-8"))}
    cards = {p.name.replace(".schema.json", ""): json.loads(p.read_text(encoding="utf-8"))
             for p in Path(args.norm).glob("*.schema.json")}
    rows = []
    for r in labels:
        s = scored.get(r["id"])
        if not s:
            continue
        rows.append({"x": r, "s": s})
    stores = sorted({r["x"]["store"] for r in rows})
    fold_of = {s: i % 5 for i, s in enumerate(stores)}

    texts = [r["x"]["question"] for r in rows]
    word = TfidfVectorizer(ngram_range=(1, 3), min_df=2, max_features=40000)
    char = TfidfVectorizer(analyzer="char_wb", ngram_range=(3, 5), min_df=2, max_features=60000)
    tw = word.fit_transform(texts)
    tc = char.fit_transform(texts)
    eng = np.array([[r["s"].get("route") or ""] for r in rows])
    enc = OneHotEncoder(handle_unknown="ignore")
    te = enc.fit_transform(eng)
    flags = np.array([[all_features(r["x"]["question"], cards.get(r["x"]["store"])).get(k, 0)
                       for k in ("period_day", "period_week", "period_month", "period_quarter",
                                 "period_year", "period_range", "period_relative", "doanh_thu",
                                 "ban_duoc", "has_item", "has_staff", "has_customer",
                                 "has_category", "has_channel", "multi_period")]
                      for r in rows])
    X = sparse.hstack([tw, tc, te, sparse.csr_matrix(flags)]).tocsr()
    y = np.array([r["x"]["intent"] for r in rows])

    oof_pred = np.empty(len(rows), dtype=object)
    oof_prob = np.zeros(len(rows))
    for f in range(5):
        tr = [i for i, r in enumerate(rows) if fold_of[r["x"]["store"]] != f]
        te_idx = [i for i, r in enumerate(rows) if fold_of[r["x"]["store"]] == f]
        clf = LogisticRegression(max_iter=2000, C=2.0, class_weight="balanced")
        clf.fit(X[tr], y[tr])
        prob = clf.predict_proba(X[te_idx])
        classes = list(clf.classes_)
        for j, i in enumerate(te_idx):
            k = int(np.argmax(prob[j]))
            oof_pred[i] = classes[k]
            oof_prob[i] = float(prob[j][k])

    oof = [{"id": rows[i]["x"]["id"], "store": rows[i]["x"]["store"],
            "gold_intent": y[i], "pred_intent": str(oof_pred[i]),
            "prob": float(oof_prob[i]), "engine_route": rows[i]["s"].get("route") or "",
            "verdict": rows[i]["s"]["verdict"], "pred_type": rows[i]["s"]["pred_type"]}
           for i in range(len(rows))]
    Path(args.report + ".oof.json").write_text(json.dumps(oof, ensure_ascii=False), encoding="utf-8")

    # OOF group evaluation: accept when pred == engine route, using engine answer.
    report = []
    for intent in INTENTS:
        best = None
        for tau in (0.30, 0.35, 0.40, 0.45, 0.50, 0.55, 0.60, 0.65, 0.70):
            sel = [i for i, r in enumerate(rows)
                   if oof_pred[i] == intent and oof_prob[i] >= tau
                   and (r["s"].get("route") or "") == intent
                   and r["s"]["pred_type"] != "abstain"]
            n = len(sel)
            if n < 12:
                continue
            c = sum(1 for i in sel if rows[i]["s"]["verdict"] == "correct")
            w = sum(1 for i in sel if rows[i]["s"]["verdict"] != "correct")
            by_store = defaultdict(lambda: [0, 0])
            by_fold = defaultdict(lambda: [0, 0])
            for i in sel:
                ok = rows[i]["s"]["verdict"] == "correct"
                by_store[rows[i]["x"]["store"]][0] += 1
                by_store[rows[i]["x"]["store"]][1] += ok
                by_fold[fold_of[rows[i]["x"]["store"]]][0] += 1
                by_fold[fold_of[rows[i]["x"]["store"]]][1] += ok
            worst = min((v[1] / v[0] for v in by_fold.values() if v[0]), default=0)
            wl = wilson(c, n)
            rec = {"intent": intent, "tau": tau, "n": n, "correct": c, "wrong": w,
                   "precision": c / n, "wilson": wl, "worst_fold": worst,
                   "stores": len(by_store)}
            rec["pass"] = bool(wl >= 0.58 and worst >= 0.55 and len(by_store) >= 6)
            if best is None or (rec["pass"], wl, n) > (best.get("pass", False), best["wilson"], best["n"]):
                best = rec
        if best:
            report.append(best)

    # final model on all data
    clf = LogisticRegression(max_iter=2000, C=2.0, class_weight="balanced")
    clf.fit(X, y)
    artifact = {"model": clf, "word": word, "char": char, "enc": enc,
                "classes": list(clf.classes_), "flag_keys": ["period_day", "period_week", "period_month",
                                                             "period_quarter", "period_year", "period_range",
                                                             "period_relative", "doanh_thu", "ban_duoc",
                                                             "has_item", "has_staff", "has_customer",
                                                             "has_category", "has_channel", "multi_period"]}
    Path(args.out).parent.mkdir(parents=True, exist_ok=True)
    joblib.dump(artifact, args.out)
    Path(args.report).write_text(json.dumps({"n": len(rows), "groups": report}, ensure_ascii=False, indent=2),
                                 encoding="utf-8")
    print(json.dumps({"n": len(rows), "groups": report}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
