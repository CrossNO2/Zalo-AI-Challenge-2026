# -*- coding: utf-8 -*-
"""Threshold sweep for OracleDSL router OOF predictions."""
from __future__ import annotations

import argparse
import json
import math
from collections import defaultdict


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
    ap.add_argument("--oof", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--md", required=True)
    args = ap.parse_args()
    rows = json.loads(open(args.oof, encoding="utf-8").read())
    # accepted table rows only: router predicts the engine route and engine answered
    cand = [r for r in rows if r["pred_intent"] == r["engine_route"] and r["pred_type"] != "abstain"]
    intents = sorted({r["pred_intent"] for r in cand if r["pred_intent"] != "OTHER"})
    stores = sorted({r["store"] for r in rows})
    fold = {s: i % 5 for i, s in enumerate(stores)}
    result = {"intents": {}, "base_oof_net": 0}
    for it in intents:
        best = None
        for tau in (0.40, 0.45, 0.50, 0.55, 0.60, 0.65, 0.70, 0.75, 0.80, 0.85):
            sel = [r for r in cand if r["pred_intent"] == it and r["prob"] >= tau]
            n = len(sel)
            if n < 15:
                continue
            c = sum(1 for r in sel if r["verdict"] == "correct")
            w = n - c
            byfold = defaultdict(lambda: [0, 0])
            bystore = defaultdict(lambda: [0, 0])
            for r in sel:
                ok = r["verdict"] == "correct"
                byfold[fold[r["store"]]][0] += 1
                byfold[fold[r["store"]]][1] += ok
                bystore[r["store"]][0] += 1
                bystore[r["store"]][1] += ok
            fold_prec = [v[1] / v[0] for v in byfold.values() if v[0]]
            good_folds = sum(1 for p in fold_prec if p >= 0.55)
            good_folds2 = sum(1 for p in fold_prec if p > 0.50)
            rec = {"intent": it, "tau": tau, "n": n, "correct": c, "wrong": w,
                   "precision": c / n, "wilson": wilson(c, n), "net": c - w,
                   "stores": len(bystore), "folds": len(fold_prec),
                   "folds_ge55": good_folds, "folds_gt50": good_folds2,
                   "worst_fold": min(fold_prec) if fold_prec else 0,
                   "tier1": bool(c / n >= 0.72 and wilson(c, n) >= 0.62 and good_folds >= 4 and len(bystore) >= 8),
                   "tier2": bool(c / n >= 0.64 and wilson(c, n) >= 0.55 and good_folds2 >= 4 and len(bystore) >= 8)}
            if best is None or (rec["tier1"], rec["tier2"], rec["net"]) > (best["tier1"], best["tier2"], best["net"]):
                best = rec
        if best:
            result["intents"][it] = best
    # tier configs
    tier1 = {k: v for k, v in result["intents"].items() if v["tier1"]}
    tier2 = {k: v for k, v in result["intents"].items() if v["tier2"]}
    result["tier1"] = tier1
    result["tier2"] = tier2
    result["tier1_net"] = sum(v["net"] for v in tier1.values())
    result["tier2_net"] = sum(v["net"] for v in tier2.values())
    result["n_oof"] = len(rows)
    open(args.out, "w", encoding="utf-8").write(json.dumps(result, ensure_ascii=False, indent=2))

    with open(args.md, "w", encoding="utf-8") as f:
        f.write("# OracleDSL router threshold sweep\n\n")
        f.write(f"OOF rows: {len(rows)}; accepted router==engine rows: {len(cand)}\n\n")
        f.write("| intent | tau | n | correct | wrong | precision | wilson | net | stores | worst fold | tier1 | tier2 |\n")
        f.write("|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|:---:|:---:|\n")
        for it, v in sorted(result["intents"].items(), key=lambda kv: -kv[1]["net"]):
            f.write(f"| {it} | {v['tau']} | {v['n']} | {v['correct']} | {v['wrong']} | "
                    f"{v['precision']:.3f} | {v['wilson']:.3f} | {v['net']} | {v['stores']} | "
                    f"{v['worst_fold']:.3f} | {'Y' if v['tier1'] else ''} | {'Y' if v['tier2'] else ''} |\n")
        f.write(f"\nTier1 net = {result['tier1_net']}; Tier2 net = {result['tier2_net']}\n")


if __name__ == "__main__":
    main()
