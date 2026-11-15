"""Synthetic, execution-verified SQL examples for schema grounding.

No gold answers and no test data: questions are generated from each normalized
store's own date range/items, then answered by the SQL that will be the target.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import random
import sqlite3
import sys
from collections import defaultdict
from pathlib import Path

from .build_sql_sft import SYSTEM, schema_text
from .config import OUT

sys.stdout.reconfigure(encoding="utf-8")


def month_bounds(ym):
    y, m = map(int, ym.split("-"))
    start = dt.date(y, m, 1)
    end = dt.date(y + (m == 12), (m % 12) + 1, 1) - dt.timedelta(days=1)
    return start, end


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--norm", default=str(OUT / "normalized" / "train"))
    ap.add_argument("--out", default=str(OUT / "qwen_sft" / "synth.jsonl"))
    ap.add_argument("--per-store", type=int, default=30)
    ap.add_argument("--seed", type=int, default=7)
    args = ap.parse_args()
    rng = random.Random(args.seed)
    rows = []
    for db in sorted(Path(args.norm).glob("*.sqlite")):
        sid = db.stem
        card_p = Path(args.norm) / f"{sid}.schema.json"
        if not card_p.exists():
            continue
        card = json.loads(card_p.read_text(encoding="utf-8"))
        sys_prompt = SYSTEM + schema_text(card)
        con = sqlite3.connect(f"file:{db}?mode=ro", uri=True)
        months = [r[0] for r in con.execute(
            "SELECT DISTINCT substr(date,1,7) FROM orders WHERE date IS NOT NULL ORDER BY 1")]
        items = [r[0] for r in con.execute(
            "SELECT item, COUNT(*) c FROM lines WHERE item<>'' GROUP BY item ORDER BY c DESC LIMIT 12")]
        staff = [r[0] for r in con.execute(
            "SELECT staff, COUNT(*) c FROM orders WHERE staff<>'' GROUP BY staff ORDER BY c DESC LIMIT 5")]
        if not months:
            con.close(); continue
        chosen = rng.sample(months, min(4, len(months)))
        tasks = []
        for ym in chosen:
            s, e = month_bounds(ym)
            d1, d2 = s.isoformat(), e.isoformat()
            tasks += [
                (f"Doanh thu tháng {s.month}/{s.year} là bao nhiêu?",
                 f"SELECT CAST(ROUND(SUM(revenue)) AS INTEGER) FROM orders WHERE date BETWEEN '{d1}' AND '{d2}' AND status NOT IN ('cancel','return')", "number"),
                (f"Tháng {s.month}/{s.year} có bao nhiêu đơn hàng?",
                 f"SELECT COUNT(*) FROM orders WHERE date BETWEEN '{d1}' AND '{d2}' AND status NOT IN ('cancel','return')", "number"),
                (f"Tháng {s.month}/{s.year} có mấy đơn bị hủy?",
                 f"SELECT COUNT(*) FROM orders WHERE date BETWEEN '{d1}' AND '{d2}' AND status='cancel'", "number"),
                (f"Ngày nào trong tháng {s.month}/{s.year} bán được nhiều tiền nhất?",
                 f"SELECT date FROM orders WHERE date BETWEEN '{d1}' AND '{d2}' AND status NOT IN ('cancel','return') GROUP BY date ORDER BY SUM(revenue) DESC, date ASC LIMIT 1", "date"),
            ]
            if items:
                it = rng.choice(items)
                itq = it.replace("'", "''")
                tasks.append((f"Doanh thu của {it} trong tháng {s.month}/{s.year} là bao nhiêu?",
                              f"SELECT CAST(ROUND(SUM(revenue)) AS INTEGER) FROM lines WHERE date BETWEEN '{d1}' AND '{d2}' AND status NOT IN ('cancel','return') AND item='{itq}'", "number"))
                tasks.append((f"Tháng {s.month}/{s.year} bán được bao nhiêu sản phẩm {it}?",
                              f"SELECT CAST(ROUND(SUM(COALESCE(qty_base,qty_sold))) AS INTEGER) FROM lines WHERE date BETWEEN '{d1}' AND '{d2}' AND status NOT IN ('cancel','return') AND item='{itq}'", "number"))
            if staff:
                st = rng.choice(staff).replace("'", "''")
                tasks.append((f"Doanh thu của nhân viên {st} trong tháng {s.month}/{s.year}?",
                              f"SELECT CAST(ROUND(SUM(revenue)) AS INTEGER) FROM orders WHERE date BETWEEN '{d1}' AND '{d2}' AND status NOT IN ('cancel','return') AND staff='{st}'", "number"))
        rng.shuffle(tasks)
        for q, sql, typ in tasks[:args.per_store]:
            try:
                v = con.execute(sql).fetchone()
                v = None if v is None else v[0]
            except Exception:
                continue
            if v is None:
                continue
            rows.append({
                "custom_id": f"synth_{sid}_{len(rows)}",
                "store": sid, "split": "train", "type": typ, "sql": sql,
                "messages": [
                    {"role": "system", "content": sys_prompt},
                    {"role": "user", "content": f"Câu hỏi: {q}\nNgày neo (as-of): {card['date_max']}"},
                    {"role": "assistant", "content": json.dumps({"sql": sql, "type": typ}, ensure_ascii=False)},
                ],
            })
        con.close()
        print(f"{sid}: {len(rows)} total", flush=True)

    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    with open(out, "w", encoding="utf-8") as fh:
        for r in rows:
            fh.write(json.dumps(r, ensure_ascii=False) + "\n")
    print(f"wrote {len(rows)} -> {out}")


if __name__ == "__main__":
    main()
