# -*- coding: utf-8 -*-
"""Gate v4: v3-safe base + model-agreement groups, nested by store."""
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


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--scored", required=True)
    ap.add_argument("--intent", required=True)
    ap.add_argument("--out-json", required=True)
    ap.add_argument("--out-md", required=True)
    args = ap.parse_args()
    rows = [json.loads(l) for l in open(args.scored, encoding="utf-8")]
    intent = {x["id"]: x for x in json.loads(Path(args.intent).read_text(encoding="utf-8"))}
    for r in rows:
        r["agree"] = bool(intent.get(r["qid"], {}).get("agree"))
    stores = sorted({r["store"] for r in rows})
    fold_of = {s: i % 5 for i, s in enumerate(stores)}
    base = {("PERCENT", "percent"), ("CANCEL_COUNT", "number"), ("PEAK_DAY", "date")}

    def key(r):
        return (r["route"], r["gold_type"])

    def fit(rs):
        g = defaultdict(lambda: [0, 0])
        for r in rs:
            if r["pred_type"] == "abstain" or not r["agree"]:
                continue
            k = key(r)
            g[k][0] += 1
            g[k][1] += r["verdict"] == "correct"
        return {k: {"n": v[0], "correct": v[1], "wilson": wilson(v[1], v[0])}
                for k, v in g.items()}

    def group_store_stats(rs, k):
        by = defaultdict(lambda: [0, 0])
        for r in rs:
            if r["agree"] and key(r) == k:
                by[r["store"]][0] += 1
                by[r["store"]][1] += r["verdict"] == "correct"
        return by

    def evaluate(f, keep_agree):
        test = [r for r in rows if fold_of[r["store"]] == f]
        net = answered = 0
        for r in test:
            if r["pred_type"] == "abstain":
                continue
            ok = key(r) in base or (r["agree"] and key(r) in keep_agree)
            if ok:
                answered += 1
                net += 1 if r["verdict"] == "correct" else -1
        return answered, net

    # v3-safe baseline per fold
    base_folds = []
    for f in range(5):
        a, n = evaluate(f, set())
        base_folds.append({"fold": f, "answered": a, "net": n, "pa": n / 1000})
    base_mean = sum(x["pa"] for x in base_folds) / 5

    results = {}
    for min_prec in (0.60, 0.65, 0.70):
        per_fold = []
        for f in range(5):
            train = [r for r in rows if fold_of[r["store"]] != f]
            stats = fit(train)
            keep = set()
            for k, v in stats.items():
                if v["n"] < 15 or v["wilson"] < 0.60:
                    continue
                bs = group_store_stats(train, k)
                folds = defaultdict(lambda: [0, 0])
                for st, (n, c) in bs.items():
                    folds[fold_of[st]][0] += n
                    folds[fold_of[st]][1] += c
                worst = min((c / n for n, c in folds.values() if n), default=0)
                if len(bs) >= 8 and worst >= min_prec:
                    keep.add(k)
            a, n = evaluate(f, keep)
            per_fold.append({"fold": f, "answered": a, "net": n, "pa": n / 1000,
                             "groups": sorted(f"{k[0]}|{k[1]}" for k in keep)})
        vals = [x["pa"] for x in per_fold]
        mean = sum(vals) / 5
        std = math.sqrt(sum((x - mean) ** 2 for x in vals) / 5)
        results[str(min_prec)] = {"folds": per_fold, "mean": mean, "std": std}

    # final config: baseline + agree groups passing full-train rule
    stats = fit(rows)
    keep_full = {}
    for k, v in stats.items():
        if v["n"] < 15 or v["wilson"] < 0.6:
            continue
        bs = group_store_stats(rows, k)
        folds = defaultdict(lambda: [0, 0])
        for st, (n, c) in bs.items():
            folds[fold_of[st]][0] += n
            folds[fold_of[st]][1] += c
        worst = min((c / n for n, c in folds.values() if n), default=0)
        if len(bs) >= 8 and worst >= 0.6:
            keep_full[k] = {"n": v["n"], "correct": v["correct"],
                            "wilson": v["wilson"], "stores": len(bs), "worst_fold_precision": worst}
    cfg = {"baseline": [f"{a}|{b}" for a, b in sorted(base)],
           "agree_groups": [{"route": k[0], "type": k[1], **v} for k, v in keep_full.items()],
           "cv": results, "base_folds": base_folds, "base_mean": base_mean}
    Path(args.out_json).write_text(json.dumps(cfg, ensure_ascii=False, indent=2), encoding="utf-8")

    with open(args.out_md, "w", encoding="utf-8") as fh:
        fh.write("# Gate v4 — model agreement\n\n")
        fh.write(f"v3-safe baseline mean: **{base_mean:.4f}**\n\n")
        fh.write("| min worst-fold precision | mean | std |\n|---|---:|---:|\n")
        for t, v in results.items():
            fh.write(f"| {t} | {v['mean']:.4f} | {v['std']:.4f} |\n")
        fh.write("\n## Per-fold at 0.60 vs v3-safe\n\n")
        fh.write("| fold | v3 | v4 | delta |\n|---|---:|---:|---:|\n")
        for x in results["0.6"]["folds"]:
            b = base_folds[x["fold"]]["pa"]
            fh.write(f"| {x['fold']} | {b:.4f} | {x['pa']:.4f} | {x['pa']-b:+.4f} |\n")
        fh.write("\n## Agree groups passing full-train rule\n\n")
        for g in cfg["agree_groups"]:
            fh.write(f"- `{g['route']}|{g['type']}|agree` n={g['n']} correct={g['correct']} "
                     f"wilson={g['wilson']:.3f} stores={g['stores']} worst={g['worst_fold_precision']:.3f}\n")
    print(json.dumps({"baseline": base_mean, **{t: {"mean": v["mean"], "std": v["std"]}
                                               for t, v in results.items()}}, indent=2))
    print("agree groups", [(g["route"], g["type"], g["n"], round(g["correct"]/g["n"], 3))
                           for g in cfg["agree_groups"]])


if __name__ == "__main__":
    main()
