"""Audit the 95 answered rows of BASELINE_PORTAL_071 against raw data."""
from __future__ import annotations

import csv
import hashlib
import json
import sys
import time
from collections import Counter, defaultdict
from pathlib import Path

from .config import BASELINE_071, OUT, PUBLIC_DATA, PUBLIC_DIR
from .dataset import build_dataset, load_tables
from .engine import answer
from .infer import infer_contract

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "eval"))
from public_contracts import CONTRACTS  # public forensic audit only

sys.stdout.reconfigure(encoding="utf-8")


def load_jsonl(path):
    return [json.loads(l) for l in open(path, encoding="utf-8") if l.strip()]


def close(a, b):
    if isinstance(a, (int, float)) and isinstance(b, (int, float)):
        return abs(float(a) - float(b)) <= 0.5
    return a == b


def main():
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--infer", action="store_true", help="use the structural classifier instead of manual contracts")
    ap.add_argument("--out", default=str(OUT / "baseline" / "baseline_071_audit.csv"))
    args = ap.parse_args()
    qs = {q["id"]: q for q in load_jsonl(PUBLIC_DIR / "questions.jsonl")}
    base = [r for r in load_jsonl(BASELINE_071) if r.get("type") != "abstain"]
    sha = hashlib.sha256(open(BASELINE_071, "rb").read()).hexdigest()
    print(f"baseline rows={len(base)} sha256={sha}")

    by_store = defaultdict(list)
    for r in base:
        by_store[qs[r["id"]]["business_id"]].append(r)

    datasets = {}
    rows = []
    for sid in sorted(by_store):
        t0 = time.time()
        if args.infer:
            tabs = load_tables(PUBLIC_DATA / sid)
            contract, meta = infer_contract(sid, tables=tabs)
            if contract is None:
                print(f"{sid:9s} INFER_SKIP {meta}")
                continue
            ds = build_dataset(PUBLIC_DATA / sid, sid, contract=contract, tables=tabs)
        else:
            ds = build_dataset(PUBLIC_DATA / sid, sid)
        datasets[sid] = ds
        for r in by_store[sid]:
            q = qs[r["id"]]
            asof = __import__("datetime").date.fromisoformat(q["as_of_date"])
            val, ev = answer(ds, q["question"], asof)
            status = "NO_ANSWER" if val is None else ("MATCH" if close(val, r["answer"]) else "MISMATCH")
            rows.append({
                "id": r["id"], "store": sid, "as_of": q["as_of_date"], "type": r["type"],
                "baseline": r["answer"], "engine": val, "status": status,
                "metric": ev.metric,
                "period": f"{ev.period[0]}..{ev.period[1]}",
                "items": "|".join(ev.filters.get("items") or []),
                "staff": "|".join(ev.filters.get("staff") or []),
                "threshold": ev.filters.get("threshold"),
                "n_orders": ev.n_orders, "n_lines": ev.n_lines,
                "question": q["question"],
            })
        print(f"{sid:9s} n={len(by_store[sid]):2d} {time.time()-t0:5.1f}s", flush=True)

    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    with open(out, "w", encoding="utf-8-sig", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)

    print("\n== SUMMARY ==")
    print(f"{'store':10s} {'n':>3s} {'match':>5s} {'mismatch':>8s} {'none':>5s}")
    for sid in sorted(by_store):
        sub = [r for r in rows if r["store"] == sid]
        c = Counter(r["status"] for r in sub)
        print(f"{sid:10s} {len(sub):3d} {c['MATCH']:5d} {c['MISMATCH']:8d} {c['NO_ANSWER']:5d}")
    c = Counter(r["status"] for r in rows)
    print(f"{'TOTAL':10s} {len(rows):3d} {c['MATCH']:5d} {c['MISMATCH']:8d} {c['NO_ANSWER']:5d}")

    print("\n== MISMATCH / NO_ANSWER ==")
    for r in rows:
        if r["status"] != "MATCH":
            print(f"{r['id']} {r['store']} {r['status']:9s} base={r['baseline']} engine={r['engine']} "
                  f"metric={r['metric']} period={r['period']}")
            print(f"   items={r['items']} staff={r['staff']} thr={r['threshold']} :: {r['question']}")
    print(f"\nwrote {out}")


if __name__ == "__main__":
    main()
