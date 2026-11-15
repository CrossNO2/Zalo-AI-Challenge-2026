# -*- coding: utf-8 -*-
"""5-fold-by-store CV gate for route x type groups.

For each held-out fold, fit groups on the other 4 folds (n>=15 and
wilson_lo95 >= threshold), then score held-out rows of the selected groups.
Rows in unselected groups become abstain (0 contribution).
"""
from __future__ import annotations

import argparse
import json
import math
from collections import defaultdict
from pathlib import Path


def wilson(k, n, z=1.96):
    if n == 0:
        return 0.0
    p = k / n
    d = 1 + z * z / n
    c = p + z * z / (2 * n)
    r = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return max(0.0, (c - r) / d)


def key(r):
    return (r.get("route") or "NO_ROUTE", r["gold_type"])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--scored", required=True)
    ap.add_argument("--out-json", required=True)
    ap.add_argument("--out-md", required=True)
    ap.add_argument("--folds", type=int, default=5)
    args = ap.parse_args()
    rows = [json.loads(l) for l in open(args.scored, encoding="utf-8")]
    stores = sorted({r["store"] for r in rows})
    fold_of = {s: i % args.folds for i, s in enumerate(stores)}

    def fit(rs):
        g = defaultdict(lambda: [0, 0, 0, 0])  # n,c,wv,wf
        for r in rs:
            k = key(r)
            g[k][0] += 1
            if r["verdict"] == "correct":
                g[k][1] += 1
            elif r["verdict"] == "wrong_value":
                g[k][2] += 1
            elif r["verdict"] == "wrong_format":
                g[k][3] += 1
        out = {}
        for k, (n, c, wv, wf) in g.items():
            out[k] = {"n": n, "correct": c, "wrong": wv + wf,
                      "precision": c / n if n else 0,
                      "wilson_lo95": wilson(c, n)}
        return out

    results = {}
    for threshold in (0.55, 0.60, 0.65, 0.70):
        per_fold = []
        selected_sizes = []
        for f in range(args.folds):
            train = [r for r in rows if fold_of[r["store"]] != f]
            test = [r for r in rows if fold_of[r["store"]] == f]
            stats = fit(train)
            keep = {k for k, v in stats.items() if v["n"] >= 15 and v["wilson_lo95"] >= threshold}
            selected_sizes.append(len(keep))
            net = 0
            answered = 0
            for r in test:
                if key(r) in keep and r["pred_type"] != "abstain":
                    answered += 1
                    net += 1 if r["verdict"] == "correct" else -1
            per_fold.append({"fold": f, "answered": answered, "net": net, "pa1000": net / 1000})
        pas = [x["pa1000"] for x in per_fold]
        mean = sum(pas) / len(pas)
        var = sum((p - mean) ** 2 for p in pas) / len(pas)
        results[str(threshold)] = {
            "folds": per_fold, "mean_pa1000": mean, "std_pa1000": math.sqrt(var),
            "mean_selected_groups": sum(selected_sizes) / len(selected_sizes),
        }

    # final config fitted on all train
    stats = fit(rows)
    cfg = {
        "source": args.scored,
        "folds": args.folds,
        "min_n": 15,
        "thresholds": {str(t): {f"{k[0]}|{k[1]}": v for k, v in stats.items()
                                if v["n"] >= 15 and v["wilson_lo95"] >= t}
                       for t in (0.55, 0.60, 0.65, 0.70)},
        "cv": results,
    }
    Path(args.out_json).write_text(json.dumps(cfg, ensure_ascii=False, indent=2), encoding="utf-8")
    with open(args.out_md, "w", encoding="utf-8") as f:
        f.write("# 5-fold-by-store gate CV\n\n")
        f.write("Gate: n >= 15 and Wilson lower bound >= threshold on the fit folds.\n\n")
        f.write("| threshold | mean held-out PA/1000 | std | mean selected groups |\n")
        f.write("|---|---:|---:|---:|\n")
        for t, v in results.items():
            f.write(f"| {t} | {v['mean_pa1000']:.4f} | {v['std_pa1000']:.4f} | {v['mean_selected_groups']:.1f} |\n")
        f.write("\nPer-fold details are in the JSON.\n")
    print(json.dumps({t: {"mean": round(v["mean_pa1000"], 4), "std": round(v["std_pa1000"], 4)}
                      for t, v in results.items()}, indent=2))


if __name__ == "__main__":
    main()
