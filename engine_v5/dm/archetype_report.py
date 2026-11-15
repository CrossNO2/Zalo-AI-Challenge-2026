"""Write the archetype classification report for all 44 stores."""
from __future__ import annotations

import csv
import json
import sys
from collections import Counter
from pathlib import Path

from .archetype import classify
from .config import OUT, PUBLIC_DATA, TRAIN_DATA
from .dataset import load_tables
from .infer import infer_contract

sys.stdout.reconfigure(encoding="utf-8")


def main():
    rows = []
    summary = []
    for split, base in (("public", PUBLIC_DATA), ("train", TRAIN_DATA)):
        for sid in sorted(p.name for p in base.iterdir() if p.is_dir()):
            tables = load_tables(base / sid)
            for t in tables:
                a = classify(t)
                rows.append({
                    "split": split, "store": sid, "file": t.file, "sheet": t.sheet,
                    "rows": t.data_rows, "archetype": a.kind,
                    "confidence": round(a.confidence, 3),
                    "roles": "|".join(f"{k}={v.header}" for k, v in a.roles.items()),
                })
            contract, meta = infer_contract(sid, tables=tables)
            summary.append({"split": split, "store": sid,
                            "contract": "YES" if contract else "NO",
                            "kind": meta.get("kind") if isinstance(meta, dict) else "",
                            "confidence": meta.get("confidence") if isinstance(meta, dict) else 0,
                            "family": meta.get("family") if isinstance(meta, dict) else 0,
                            "rows": meta.get("rows") if isinstance(meta, dict) else 0,
                            "reason": "" if isinstance(meta, dict) else str(meta)})
            print(sid, summary[-1], flush=True)
    out = OUT / "schema"
    out.mkdir(parents=True, exist_ok=True)
    with open(out / "archetype_tables.csv", "w", encoding="utf-8-sig", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
        w.writeheader(); w.writerows(rows)
    with open(out / "archetype_stores.csv", "w", encoding="utf-8-sig", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(summary[0].keys()))
        w.writeheader(); w.writerows(summary)
    (out / "archetype_stores.json").write_text(
        json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    print("counts", Counter(r["archetype"] for r in rows))
    print("wrote", out)


if __name__ == "__main__":
    main()
