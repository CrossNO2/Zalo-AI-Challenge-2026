# -*- coding: utf-8 -*-
"""Build Oracle QueryDSL labels from train gold using the deterministic engine.

A question gets a concrete intent label only when the engine answer equals gold;
otherwise it is labelled OTHER (abstain). UNANSWERABLE is used when gold type is
unanswerable.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "engine_v5"))
from dm.build_sql_sft import dataset_from_db  # noqa: E402
from dm.engine import answer  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--questions", required=True)
    ap.add_argument("--answers", required=True)
    ap.add_argument("--norm", required=True)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    qs = [json.loads(l) for l in open(args.questions, encoding="utf-8")]
    ans = {json.loads(l)["id"]: json.loads(l) for l in open(args.answers, encoding="utf-8")}
    ds = {}
    rows = []
    for q in qs:
        sid = q["business_id"]
        db = Path(args.norm) / f"{sid}.sqlite"
        if not db.exists():
            continue
        if sid not in ds:
            ds[sid] = dataset_from_db(db, sid)
        val, ev = answer(ds[sid], q["question"], dt.date.fromisoformat(q["as_of_date"]))
        gold = ans[q["id"]]
        label = "OTHER"
        period_type = "ALL"
        if gold["type"] == "unanswerable":
            label = "UNANSWERABLE"
        elif val is not None:
            ok = False
            if gold["type"] in ("number", "percent") and isinstance(val, (int, float)):
                ok = abs(float(val) - float(gold["answer"])) < (1e-6 if gold["type"] == "number" else 0.02)
            elif isinstance(val, str):
                ok = val.strip().lower() == str(gold["answer"]).strip().lower()
            if ok:
                label = ev.metric
                p = ev.period or (None, None)
                if p[0] and p[1]:
                    period_type = "DATE_RANGE" if (p[1] - p[0]).days > 1 else "DAY"
        rows.append({"id": q["id"], "store": sid, "question": q["question"],
                     "as_of": q["as_of_date"], "intent": label,
                     "answer_type": "unanswerable" if gold["type"] == "unanswerable" else gold["type"],
                     "period_type": period_type, "gold": gold["answer"]})
    Path(args.out).write_text(
        "\n".join(json.dumps(r, ensure_ascii=False) for r in rows) + "\n", encoding="utf-8")
    from collections import Counter
    print(len(rows), Counter(r["intent"] for r in rows))


if __name__ == "__main__":
    main()
