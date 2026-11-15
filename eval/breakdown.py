# -*- coding: utf-8 -*-
"""Build route x answer_type precision table from eval/train_scored_*.jsonl."""
from __future__ import annotations

import argparse
import csv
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
    ap.add_argument("--out-csv", required=True)
    ap.add_argument("--out-md", required=True)
    args = ap.parse_args()
    rows = [json.loads(l) for l in open(args.scored, encoding="utf-8")]
    groups = defaultdict(lambda: defaultdict(int))
    for r in rows:
        if r["pred_type"] == "abstain":
            continue
        key = (r.get("route") or "NO_ROUTE", r["gold_type"])
        g = groups[key]
        g["n"] += 1
        g[r["verdict"]] += 1
    n_total = len(rows)
    out = []
    for (route, typ), g in groups.items():
        n = g["n"]
        c, wv, wf = g["correct"], g["wrong_value"], g["wrong_format"]
        p = c / n if n else 0.0
        out.append({"route": route, "type": typ, "n_answered": n, "correct": c,
                    "wrong_value": wv, "wrong_format": wf, "precision": p,
                    "wilson_lo95": wilson(c, n), "EV": 2 * p - 1,
                    "contribution_PA": (c - wv - wf) / n_total})
    out.sort(key=lambda x: x["contribution_PA"])
    with open(args.out_csv, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(out[0].keys()))
        w.writeheader()
        w.writerows(out)
    with open(args.out_md, "w", encoding="utf-8") as f:
        f.write("# Train breakdown — route x answer type\n\n")
        f.write("`contribution_PA` = (correct - wrong_value - wrong_format) / n_total_questions.\n\n")
        f.write("| route | type | n | correct | wrong_value | wrong_format | precision | wilson_lo95 | EV | contribution_PA |\n")
        f.write("|---|---|---:|---:|---:|---:|---:|---:|---:|---:|\n")
        for x in out:
            f.write(f"| {x['route']} | {x['type']} | {x['n_answered']} | {x['correct']} | "
                    f"{x['wrong_value']} | {x['wrong_format']} | {x['precision']:.4f} | "
                    f"{x['wilson_lo95']:.4f} | {x['EV']:.3f} | {x['contribution_PA']:.3f} |\n")
    print(f"groups={len(out)} written {args.out_csv}")


if __name__ == "__main__":
    main()
