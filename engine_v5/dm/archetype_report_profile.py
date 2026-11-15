"""Fast archetype report from the cached profile JSON (no re-reading)."""
from __future__ import annotations

import csv
import json
import sys
from collections import Counter

from .archetype import classify
from .config import OUT
from .infer import infer_contract
from .schema import Column, Table

sys.stdout.reconfigure(encoding="utf-8")


def to_table(d):
    cols = []
    for c in d["columns"]:
        cols.append(Column(index=c["index"], name=c["name"], key=c["key"],
                           nonempty=c["nonempty"], distinct=c["distinct"],
                           money_ratio=c["money_ratio"], date_ratio=c["date_ratio"],
                           numeric_ratio=c["numeric_ratio"], sample=c["sample"],
                           role=c["role"]))
    return Table(file=d["file"], sheet=d["sheet"], header_index=d["header_index"],
                 header=d["header"], rows=[], columns=cols,
                 status_values=d.get("status_values", {}),
                 summary_rows=d.get("summary_rows", 0),
                 exact_dup_rows=d.get("exact_dup_rows", 0),
                 data_rows=d.get("data_rows", 0))


def main():
    rows, summary = [], []
    for split in ("public", "train"):
        d = json.loads((OUT / "profiles" / f"{split}_profile.json").read_text(encoding="utf-8"))
        for sid, entry in d.items():
            tables = [to_table(t) for t in entry["tables"]]
            for t in tables:
                a = classify(t)
                rows.append({"split": split, "store": sid, "file": t.file, "sheet": t.sheet,
                             "rows": t.data_rows, "archetype": a.kind,
                             "confidence": round(a.confidence, 3),
                             "roles": "|".join(f"{k}={v.header}" for k, v in a.roles.items())})
            contract, meta = infer_contract(sid, tables=tables)
            summary.append({"split": split, "store": sid,
                            "contract": "YES" if contract else "NO",
                            "kind": meta.get("kind") if isinstance(meta, dict) else "",
                            "confidence": meta.get("confidence") if isinstance(meta, dict) else 0,
                            "family": meta.get("family") if isinstance(meta, dict) else 0,
                            "rows": meta.get("rows") if isinstance(meta, dict) else 0,
                            "reason": "" if isinstance(meta, dict) else str(meta)})
    out = OUT / "schema"
    out.mkdir(parents=True, exist_ok=True)
    with open(out / "archetype_tables.csv", "w", encoding="utf-8-sig", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)
    with open(out / "archetype_stores.csv", "w", encoding="utf-8-sig", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(summary[0].keys())); w.writeheader(); w.writerows(summary)
    (out / "archetype_stores.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2),
                                               encoding="utf-8")
    print("archetypes", Counter(r["archetype"] for r in rows))
    print("contracts", Counter(r["contract"] for r in summary))
    print("wrote", out)


if __name__ == "__main__":
    main()
