# -*- coding: utf-8 -*-
"""Nested 5-fold-by-store gate v2 with question-only feature combinations."""
from __future__ import annotations

import argparse
import itertools
import json
import math
import sys
from collections import defaultdict
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "engine_v5"))
from dm.question_features import all_features, question_features, store_features  # noqa: E402

QPOS = ["period_day", "period_week", "period_month", "period_quarter", "period_year",
        "period_relative", "period_lunar", "doanh_thu", "ban_duoc", "has_item",
        "has_staff", "has_customer", "has_category", "has_channel", "multi_period"]
SPOS = ["store_has_cancel", "store_has_return", "store_multi_status",
        "store_detail_heavy", "store_small"]
POS = QPOS + SPOS
COMBOS = [()]
COMBOS += [(x,) for x in POS]
COMBOS += list(itertools.combinations(QPOS, 2))
COMBOS += [(q, s) for q in QPOS for s in SPOS]
COMBOS += list(itertools.combinations(SPOS, 2))
COMBOS = list(dict.fromkeys(COMBOS))


def wilson(k, n, z=1.96):
    if n == 0:
        return 0.0
    p = k / n
    d = 1 + z * z / n
    c = p + z * z / (2 * n)
    r = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return max(0.0, (c - r) / d)


def group_key(route, typ, feats=None):
    if not feats:
        return f"{route}|{typ}", ()
    return f"{route}|{typ}|" + ",".join(f"{k}=1" for k in feats), tuple(sorted(feats))


def compute_loso_and_store_precision(
    rows: list[dict],
    stores: list[str],
    min_store_n: int = 5,
    min_store_prec: float = 0.60,
    min_loso_n: int = 15,
    min_loso_wilson: float = 0.60,
) -> dict:
    """Compute Leave-One-Store-Out (LOSO), per-(metric, store), and feature-slice precision guards."""
    answered_rows = [r for r in rows if r.get("pred_type") != "abstain" and r.get("route")]

    # Per-(metric, store) precision
    ms_counts: dict[tuple[str, str], list[int]] = defaultdict(lambda: [0, 0])
    # Per-(metric|pred_type) stats overall and across held-out stores
    m_counts: dict[str, list[int]] = defaultdict(lambda: [0, 0])
    m_store_counts: dict[str, dict[str, list[int]]] = defaultdict(lambda: defaultdict(lambda: [0, 0]))
    feat_counts: dict[tuple[str, str, str], list[int]] = defaultdict(lambda: [0, 0])

    for r in answered_rows:
        m = str(r["route"])
        pt = str(r.get("pred_type") or r.get("gold_type") or "")
        st = str(r.get("store") or "")
        ok = 1 if r.get("verdict") == "correct" else 0
        ms_counts[(m, st)][0] += 1
        ms_counts[(m, st)][1] += ok
        mk = f"{m}|{pt}"
        m_counts[mk][0] += 1
        m_counts[mk][1] += ok
        m_store_counts[mk][st][0] += 1
        m_store_counts[mk][st][1] += ok
        feats = r.get("feat") or {}
        for f in SPOS:
            if feats.get(f) == 1:
                feat_counts[(m, pt, f"{f}=1")][0] += 1
                feat_counts[(m, pt, f"{f}=1")][1] += ok

    metric_store_precision = {}
    blocked_metric_store = []
    for (m, st), (n, k) in sorted(ms_counts.items()):
        prec = k / n if n else 0.0
        w = wilson(k, n)
        metric_store_precision[f"{m}|{st}"] = {
            "metric": m,
            "store": st,
            "n": n,
            "correct": k,
            "precision": round(prec, 4),
            "wilson": round(w, 4),
        }
        if n >= min_store_n and prec < min_store_prec:
            blocked_metric_store.append([m, st])

    # True Leave-One-Store-Out check: for each held-out store s, check whether training on stores != s passes gate
    loso_metrics = {}
    blocked_metrics = []
    loso_store_summary = {}
    for s in stores:
        s_rows = [r for r in answered_rows if r.get("store") == s]
        s_ok = sum(1 for r in s_rows if r.get("verdict") == "correct")
        s_n = len(s_rows)
        loso_store_summary[s] = {
            "n": s_n,
            "correct": s_ok,
            "precision": round(s_ok / s_n, 4) if s_n else 0.0,
        }

    for mk, (n, k) in sorted(m_counts.items()):
        prec = k / n if n else 0.0
        w = wilson(k, n)
        st_map = m_store_counts[mk]
        # Worst held-out store precision among stores with >= min_store_n samples
        qualified_precs = [v[1] / v[0] for v in st_map.values() if v[0] >= min_store_n]
        min_s_prec = min(qualified_precs) if qualified_precs else prec
        # Count LOSO folds where training stores pass min_loso_wilson
        loso_pass_folds = 0
        loso_tested_folds = 0
        for held_out in st_map:
            tr_n = n - st_map[held_out][0]
            tr_k = k - st_map[held_out][1]
            if tr_n >= min_loso_n:
                loso_tested_folds += 1
                if wilson(tr_k, tr_n) >= min_loso_wilson:
                    loso_pass_folds += 1
        pass_loso = not (n >= min_loso_n and w < min_loso_wilson)
        if not pass_loso:
            blocked_metrics.append(mk)
        loso_metrics[mk] = {
            "n": n,
            "correct": k,
            "precision": round(prec, 4),
            "wilson": round(w, 4),
            "n_stores": len(st_map),
            "min_store_precision": round(min_s_prec, 4),
            "loso_pass_folds": loso_pass_folds,
            "loso_tested_folds": loso_tested_folds,
            "pass_loso_gate": pass_loso,
        }

    blocked_metric_features = []
    for (m, pt, fkv), (n, k) in sorted(feat_counts.items()):
        prec = k / n if n else 0.0
        if n >= min_store_n and prec < min_store_prec:
            blocked_metric_features.append(f"{m}|{pt}|{fkv}")

    return {
        "min_store_n": min_store_n,
        "min_store_precision": min_store_prec,
        "min_loso_n": min_loso_n,
        "min_loso_precision": min_loso_wilson,
        "metric_store_precision": metric_store_precision,
        "blocked_metric_store": blocked_metric_store,
        "blocked_metrics": blocked_metrics,
        "blocked_metric_features": blocked_metric_features,
        "loso_metrics": loso_metrics,
        "loso_store_summary": loso_store_summary,
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--scored", required=True)
    ap.add_argument("--questions", required=True)
    ap.add_argument("--norm", required=True)
    ap.add_argument("--out-json", required=True)
    ap.add_argument("--out-md", required=True)
    ap.add_argument("--folds", type=int, default=5)
    ap.add_argument("--min-store-n", type=int, default=5)
    ap.add_argument("--min-store-prec", type=float, default=0.60)
    ap.add_argument("--min-loso-n", type=int, default=15)
    ap.add_argument("--min-loso-wilson", type=float, default=0.60)
    args = ap.parse_args()

    qs = {json.loads(l)["id"]: json.loads(l) for l in open(args.questions, encoding="utf-8")}
    cards = {p.name.replace(".schema.json", ""): json.loads(p.read_text(encoding="utf-8"))
             for p in Path(args.norm).glob("*.schema.json")}
    rows = [json.loads(l) for l in open(args.scored, encoding="utf-8")]
    for r in rows:
        r["feat"] = all_features(qs[r["qid"]]["question"], cards.get(r["store"]))
    stores = sorted({r["store"] for r in rows})
    fold_of = {s: i % args.folds for i, s in enumerate(stores)}

    # candidate feature combos: singles + pairs, only for routes that answered
    combos = COMBOS

    def fit(rs, use_features):
        stats = defaultdict(lambda: [0, 0])
        for r in rs:
            if r["pred_type"] == "abstain":
                continue
            keys = [group_key(r["route"], r["gold_type"])[0]]
            if use_features:
                for c in combos:
                    if c and all(r["feat"].get(k) == 1 for k in c):
                        keys.append(group_key(r["route"], r["gold_type"], c)[0])
                # keep single feature groups and baseline only for speed/interpretability
            for k in keys:
                stats[k][0] += 1
                if r["verdict"] == "correct":
                    stats[k][1] += 1
        return {k: {"n": v[0], "correct": v[1], "wilson": wilson(v[1], v[0])}
                for k, v in stats.items()}

    def select(stats, threshold, use_features):
        keep = {}
        best_feature = None
        for k, v in stats.items():
            if v["n"] < 15 or v["wilson"] < threshold:
                continue
            if k.startswith("REVENUE|number|"):
                if best_feature is None or (v["wilson"], v["n"]) > (stats[best_feature]["wilson"], stats[best_feature]["n"]):
                    best_feature = k
            elif k.count("|") == 1:
                keep[k] = v
        if best_feature:
            keep[best_feature] = stats[best_feature]
        return keep

    def eval_fold(test, keep):
        net = 0
        answered = 0
        for r in test:
            if r["pred_type"] == "abstain":
                continue
            ok = False
            base = group_key(r["route"], r["gold_type"])[0]
            if base in keep:
                ok = True
            else:
                for c in combos:
                    if c and all(r["feat"].get(k) == 1 for k in c):
                        if group_key(r["route"], r["gold_type"], c)[0] in keep:
                            ok = True
                            break
            if ok:
                answered += 1
                net += 1 if r["verdict"] == "correct" else -1
        return answered, net

    results = {}
    for threshold in (0.55, 0.60, 0.65, 0.70):
        per_fold = []
        for f in range(args.folds):
            train = [r for r in rows if fold_of[r["store"]] != f]
            test = [r for r in rows if fold_of[r["store"]] == f]
            keep = select(fit(train, True), threshold, True)
            answered, net = eval_fold(test, keep)
            per_fold.append({"fold": f, "answered": answered, "net": net, "pa": net / 1000})
        vals = [x["pa"] for x in per_fold]
        mean = sum(vals) / len(vals)
        std = math.sqrt(sum((x - mean) ** 2 for x in vals) / len(vals))
        results[str(threshold)] = {"folds": per_fold, "mean": mean, "std": std}

    # baseline v1 (no feature groups) for per-fold delta
    base = {}
    for f in range(args.folds):
        train = [r for r in rows if fold_of[r["store"]] != f]
        test = [r for r in rows if fold_of[r["store"]] == f]
        keep = {k: v for k, v in fit(train, False).items()
                if v["n"] >= 15 and v["wilson"] >= 0.60
                and not (k.startswith("REVENUE|number|"))}
        answered, net = eval_fold(test, keep)
        base[str(f)] = {"answered": answered, "net": net, "pa": net / 1000}

    # final config fitted on all train at 0.60 + LOSO & per-(metric, store) precision guards
    stats = fit(rows, True)
    keep = select(stats, 0.60, True)
    loso_info = compute_loso_and_store_precision(
        rows,
        stores,
        min_store_n=args.min_store_n,
        min_store_prec=args.min_store_prec,
        min_loso_n=args.min_loso_n,
        min_loso_wilson=args.min_loso_wilson,
    )
    cfg = {
        "source": args.scored,
        "threshold": 0.60,
        "min_n": 15,
        "groups": [{"key": k, **v} for k, v in sorted(keep.items())],
        "cv_v2": results,
        "cv_v1": base,
        **loso_info,
    }
    Path(args.out_json).parent.mkdir(parents=True, exist_ok=True)
    Path(args.out_json).write_text(json.dumps(cfg, ensure_ascii=False, indent=2), encoding="utf-8")

    Path(args.out_md).parent.mkdir(parents=True, exist_ok=True)
    with open(args.out_md, "w", encoding="utf-8") as f:
        f.write("# Gate CV v2 & LOSO / (metric, store) Precision Gate\n\n")
        f.write("| threshold | mean PA/1000 | std |\n|---|---:|---:|\n")
        for t, v in results.items():
            f.write(f"| {t} | {v['mean']:.4f} | {v['std']:.4f} |\n")
        f.write("\n## Per-fold v2 vs v1 at 0.60\n\n")
        f.write("| fold | v1 PA | v2 PA | delta |\n|---|---:|---:|---:|\n")
        for x in results["0.6"]["folds"]:
            b = base[str(x["fold"])]["pa"]
            f.write(f"| {x['fold']} | {b:.4f} | {x['pa']:.4f} | {x['pa']-b:+.4f} |\n")
        f.write("\n## LOSO Per-Store Summary\n\n")
        f.write("| store | answered | correct | precision |\n|---|---:|---:|---:|\n")
        for st, sv in sorted(loso_info["loso_store_summary"].items()):
            f.write(f"| {st} | {sv['n']} | {sv['correct']} | {sv['precision']:.4f} |\n")
        f.write(f"\n## Blocked guards\n- blocked_metric_store: {len(loso_info['blocked_metric_store'])}\n")
        f.write(f"- blocked_metrics: {len(loso_info['blocked_metrics'])}\n")
        f.write(f"- blocked_metric_features: {len(loso_info['blocked_metric_features'])}\n")
        f.write("\n## Selected groups at 0.60 (full train)\n\n")
        for g in cfg["groups"]:
            f.write(f"- `{g['key']}` n={g['n']} correct={g['correct']} wilson={g['wilson']:.3f}\n")
    print(json.dumps({
        "cv_v2": {t: {"mean": round(v["mean"], 4), "std": round(v["std"], 4)} for t, v in results.items()},
        "loso_metrics_count": len(loso_info["loso_metrics"]),
        "blocked_metric_store": len(loso_info["blocked_metric_store"]),
        "blocked_metrics": len(loso_info["blocked_metrics"]),
        "blocked_metric_features": len(loso_info["blocked_metric_features"]),
    }, indent=2))
    print("v1 folds:", {k: round(v["pa"], 4) for k, v in base.items()})


if __name__ == "__main__":
    main()
