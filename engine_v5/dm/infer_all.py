"""Infer contracts for every train/public store and write a coverage report."""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

from .config import OUT, PUBLIC_DATA, TRAIN_DATA
from .dataset import load_tables
from .infer import infer_contract

sys.stdout.reconfigure(encoding="utf-8")


def main():
    rows = []
    for split, base in (("public", PUBLIC_DATA), ("train", TRAIN_DATA)):
        for sid in sorted(p.name for p in base.iterdir() if p.is_dir()):
            t0 = time.time()
            try:
                tables = load_tables(base / sid)
                contract, meta = infer_contract(sid, tables=tables)
            except Exception as exc:
                contract, meta = None, {"error": f"{type(exc).__name__}: {exc}"}
            rows.append({"split": split, "store": sid, "contract": contract,
                         "meta": meta, "seconds": round(time.time() - t0, 1)})
            print(f"{split:6s} {sid:9s} {meta.get('kind', meta.get('error')):8s} "
                  f"rows={meta.get('rows', 0):7d} {time.time()-t0:6.1f}s", flush=True)
    (OUT / "engine" / "inferred_contracts.json").write_text(
        json.dumps(rows, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"wrote {OUT / 'engine' / 'inferred_contracts.json'}")


if __name__ == "__main__":
    main()
