# -*- coding: utf-8 -*-
"""Prepare normalized SQLite stores from a mounted test split.

Works on unseen businesses: inference uses only file contents and the schema
profiler, never a business-id answer map.
"""
import argparse
import json
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "engine_v5"))

from dm.normalize import build_one  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data-root", default="/data/data")
    ap.add_argument("--out", default="/result/normalized")
    ap.add_argument("--limit", type=int, default=0)
    args = ap.parse_args()

    data_root = Path(args.data_root)
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    stores = sorted(p for p in data_root.iterdir() if p.is_dir())
    if args.limit:
        stores = stores[:args.limit]

    summary = {}
    for st in stores:
        try:
            card, meta = build_one(st, st.name, out)
            summary[st.name] = {"ok": card is not None, "meta": meta,
                                "orders": card["n_orders"] if card else 0,
                                "lines": card["n_lines"] if card else 0}
        except Exception as exc:
            summary[st.name] = {"ok": False, "meta": f"{type(exc).__name__}: {exc}"}
        print(st.name, json.dumps(summary[st.name], ensure_ascii=False), flush=True)
    (out / "prepare_summary.json").write_text(
        json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
