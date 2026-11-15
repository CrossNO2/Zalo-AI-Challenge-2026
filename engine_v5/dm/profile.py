"""Profile every store and write machine-readable + human-readable reports."""
from __future__ import annotations

import json
import sys
import time
from collections import Counter
from pathlib import Path

from .config import OUT, PUBLIC_DATA, PUBLIC_DIR, TRAIN_DATA, TRAIN_DIR
from .schema import profile_store

sys.stdout.reconfigure(encoding="utf-8")


def summarize(store, entry):
    tables = entry["tables"]
    total_rows = sum(t.data_rows for t in tables)
    all_dates = []
    statuses = {}
    for t in tables:
        for c in t.columns:
            if c.role == "date":
                for r in t.rows[:20000]:
                    v = r[c.index] if c.index < len(r) else ""
                    from .text import pdate
                    d = pdate(v, default_year=None)
                    if d:
                        all_dates.append(d)
        for k, vals in t.status_values.items():
            statuses[f"{t.file}::{t.sheet}::{k}"] = vals
    return {
        "store": store,
        "tables": len(tables),
        "rows": total_rows,
        "files": sorted({t.file for t in tables}),
        "date_min": min(all_dates).isoformat() if all_dates else None,
        "date_max": max(all_dates).isoformat() if all_dates else None,
        "statuses": statuses,
        "errors": entry["errors"],
    }


def main():
    started = time.time()
    out_dir = OUT / "profiles"
    for split, base, qfile in (
        ("public", PUBLIC_DATA, PUBLIC_DIR / "questions.jsonl"),
        ("train", TRAIN_DATA, TRAIN_DIR / "questions.jsonl"),
    ):
        stores = sorted(p.name for p in base.iterdir() if p.is_dir())
        rows = []
        details = {}
        for sid in stores:
            t0 = time.time()
            entry = profile_store(base / sid, sid)
            details[sid] = {
                "store": sid,
                "tables": [t.as_dict() for t in entry["tables"]],
                "errors": entry["errors"],
            }
            rows.append(summarize(sid, entry))
            print(f"{sid:10s} tables={len(entry['tables']):2d} "
                  f"rows={sum(t.data_rows for t in entry['tables']):7d} "
                  f"{time.time()-t0:6.1f}s", flush=True)
        (out_dir / f"{split}_profile.json").write_text(
            json.dumps(details, ensure_ascii=False, indent=1), encoding="utf-8")
        (out_dir / f"{split}_summary.json").write_text(
            json.dumps(rows, ensure_ascii=False, indent=1), encoding="utf-8")
        print(f"{split}: {len(stores)} stores, {time.time()-started:.1f}s total")


if __name__ == "__main__":
    main()
