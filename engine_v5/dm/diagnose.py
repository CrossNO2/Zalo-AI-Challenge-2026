"""Dump every number/date train question with engine vs gold evidence."""
from __future__ import annotations

import datetime as _dt
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

from .build_sql_sft import dataset_from_db, load_jsonl
from .config import OUT, TRAIN_DIR
from .engine import answer
from .sqlgen import execute, sql_for

sys.stdout.reconfigure(encoding="utf-8")


def main():
    norm = OUT / "normalized" / "train"
    qs = load_jsonl(TRAIN_DIR / "questions.jsonl")
    ans = {a["id"]: a for a in load_jsonl(TRAIN_DIR / "answers.jsonl")}
    rows = []
    counts = Counter()
    for q in qs:
        gold = ans.get(q["id"])
        if not gold or gold.get("type") not in ("number", "date"):
            continue
        sid = q["business_id"]
        db = norm / f"{sid}.sqlite"
        if not db.exists():
            counts["NO_DB"] += 1
            continue
        ds = dataset_from_db(db, sid)
        asof = _dt.date.fromisoformat(q["as_of_date"])
        val, ev = answer(ds, q["question"], asof)
        sql, typ = sql_for(ev, q["question"]) if val is not None else (None, None)
        got = None
        if sql:
            try:
                got = execute(db, sql)
            except Exception:
                got = None
        if val is None:
            status = "NO_ANSWER"
        elif not sql:
            status = "NO_SQL"
        elif got is None:
            status = "SQL_EMPTY"
        elif gold["type"] == "number" and isinstance(got, (int, float)):
            status = "MATCH" if abs(float(got) - float(gold["answer"])) < 0.5 else "MISMATCH"
        elif gold["type"] == "date":
            status = "MATCH" if str(got) == str(gold["answer"]) else "MISMATCH"
        else:
            status = "MISMATCH"
        counts[status] += 1
        rows.append({
            "id": q["id"], "store": sid, "type": gold["type"], "asof": q["as_of_date"],
            "question": q["question"], "gold": gold["answer"], "engine": val,
            "sql_result": got, "status": status, "metric": ev.metric,
            "period": f"{ev.period[0]}..{ev.period[1]}",
            "items": ev.filters.get("items"), "staff": ev.filters.get("staff"),
            "threshold": ev.filters.get("threshold"), "unit": ev.filters.get("unit"),
            "sql": sql,
        })
    out = OUT / "engine" / "diagnose_number_date.jsonl"
    out.parent.mkdir(parents=True, exist_ok=True)
    with open(out, "w", encoding="utf-8") as fh:
        for r in rows:
            fh.write(json.dumps(r, ensure_ascii=False) + "\n")
    print("status", dict(counts), "total", len(rows))
    by = defaultdict(Counter)
    for r in rows:
        by[r["store"]][r["status"]] += 1
    for s in sorted(by):
        print(s, dict(by[s]))
    print("wrote", out)


if __name__ == "__main__":
    main()
