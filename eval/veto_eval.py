# -*- coding: utf-8 -*-
"""Evaluate model veto on v1 base groups (Task 05, v4a)."""
from __future__ import annotations

import json
from collections import defaultdict

BASE = {("PERCENT", "percent"), ("CANCEL_COUNT", "number"), ("PEAK_DAY", "date")}


def family(route):
    if route in ("PERCENT",):
        return "pct"
    if route in ("CANCEL_COUNT",):
        return "cancel"
    if route in ("PEAK_DAY",):
        return "peak"
    if route in ("ORDER_COUNT", "DAYS_ABOVE", "ORDERS_ABOVE"):
        return "count"
    if route in ("REVENUE", "AOV", "ITEM_REVENUE", "ITEM_QTY"):
        return "money"
    return "other"


def decide(engine_route, model_route, mode):
    if mode == "strict":
        return "accept" if model_route == engine_route else "veto"
    if mode == "soft":
        if not model_route or model_route in ("unknown", "UNKNOWN", "ABSTAIN"):
            return "accept"
        if model_route == engine_route:
            return "accept"
        # same family always ok; count<->cancel/pct and peak/count are compatible
        if family(model_route) == family(engine_route):
            return "accept"
        if engine_route == "PERCENT" and model_route in ("CANCEL_COUNT", "ORDER_COUNT"):
            return "accept"
        if engine_route == "CANCEL_COUNT" and model_route in ("PERCENT", "ORDER_COUNT"):
            return "accept"
        if engine_route == "PEAK_DAY" and model_route in ("ORDER_COUNT", "DAYS_ABOVE"):
            return "accept"
        return "veto"
    return "accept"


def main():
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--scored", required=True)
    ap.add_argument("--intent", required=True)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    rows = [json.loads(l) for l in open(args.scored, encoding="utf-8")]
    intent = {x["id"]: x for x in json.loads(open(args.intent, encoding="utf-8").read())}
    stores = sorted({r["store"] for r in rows})
    fold_of = {s: i % 5 for i, s in enumerate(stores)}
    base = [r for r in rows if r["pred_type"] != "abstain" and (r["route"], r["gold_type"]) in BASE]
    result = {"base_n": len(base), "modes": {}}
    for mode in ("none", "strict", "soft"):
        per_fold = []
        kept = vetoed = 0
        keep_c = veto_c = 0
        for f in range(5):
            test = [r for r in base if fold_of[r["store"]] == f]
            kc = kn = vc = vn = 0
            for r in test:
                mr = intent.get(r["qid"], {}).get("model_route")
                dec = decide(r["route"], mr, mode)
                if dec == "veto":
                    vn += 1
                    vc += r["verdict"] == "correct"
                else:
                    kn += 1
                    kc += r["verdict"] == "correct"
            kept += kn
            vetoed += vn
            keep_c += kc
            veto_c += vc
            per_fold.append({"fold": f, "kept": kn, "veto": vn,
                             "net": kc - (kn - kc), "pa": (kc - (kn - kc)) / 1000})
        vals = [x["pa"] for x in per_fold]
        mean = sum(vals) / len(vals)
        result["modes"][mode] = {
            "folds": per_fold, "mean": mean,
            "kept": kept, "vetoed": vetoed,
            "keep_precision": keep_c / kept if kept else 0,
            "veto_precision": veto_c / vetoed if vetoed else 0,
        }
    print(json.dumps({m: {k: v for k, v in r.items() if k != "folds"}
                      for m, r in result["modes"].items()}, indent=2))
    open(args.out, "w", encoding="utf-8").write(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
