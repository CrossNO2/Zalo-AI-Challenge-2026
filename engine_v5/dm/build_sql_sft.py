"""Build execution-verified (question -> SQL) SFT data from train answers.

For each train question the deterministic engine produces a plan; the plan is
translated to SQL, executed on the normalized store, and kept only if the
returned value equals the gold answer. Gold is a filter, never an input.
"""
from __future__ import annotations

import argparse
import datetime as _dt
import hashlib
import json
import re
import sys
from collections import OrderedDict, defaultdict
from pathlib import Path

from .config import OUT, TRAIN_DIR, TRAIN_DATA
from .dataset import Dataset, Line, Order
from .engine import answer
from .sqlgen import execute, sql_for
from .text import fold

sys.stdout.reconfigure(encoding="utf-8")


def load_jsonl(p):
    return [json.loads(l) for l in open(p, encoding="utf-8") if l.strip()]


def dataset_from_db(db_path: Path, store: str) -> Dataset:
    import sqlite3
    con = sqlite3.connect(f"file:{db_path}?mode=ro", uri=True)
    orders = OrderedDict()
    ocols = {r[1] for r in con.execute("PRAGMA table_info(orders)")}
    opt_o = [
        ("hour", "NULL"), ("shift", "''"), ("customer_id", "''"),
        ("customer_group", "''"), ("channel", "''"), ("payment_method", "''"),
        ("discount", "NULL"), ("shipping_fee", "NULL"), ("tax", "NULL"),
        ("total_payable", "NULL"), ("paid", "NULL"), ("debt", "NULL"),
        ("note", "''"), ("vehicle", "''"), ("plate", "''"),
    ]
    o_exprs = ", ".join(c if c in ocols else f"{d} AS {c}" for c, d in opt_o)
    order_sql = f"SELECT order_id,date,revenue,status,staff,customer,{o_exprs} FROM orders"
    for row in con.execute(order_sql):
        oid, date, rev, status, staff, cust, hour, shift, cid, cgrp, chan, pmet, disc, ship, tax, tpay, paid, debt, note, veh, plt = row
        d = _dt.date.fromisoformat(date[:10]) if date else None
        orders[oid] = Order(
            id=oid, date=d, status=status or "unknown",
            revenue=float(rev or 0), staff=staff or "", customer=cust or "",
            hour=hour, shift=shift or "", customer_id=cid or "",
            customer_group=cgrp or "", channel=chan or "", payment_method=pmet or "",
            discount=disc, shipping_fee=ship, tax=tax,
            total_payable=tpay, paid=paid, debt=debt,
            note=note or "", vehicle=veh or "", plate=plt or "",
        )
    lines = []
    lcols = {r[1] for r in con.execute("PRAGMA table_info(lines)")}
    opt_l = [
        ("note", "''"), ("unit_price", "NULL"), ("discount", "NULL"),
        ("cost_price", "NULL"), ("imei", "''"),
    ]
    l_exprs = ", ".join(c if c in lcols else f"{d} AS {c}" for c, d in opt_l)
    sql = f"SELECT order_id,date,item,qty_base,qty_sold,unit,revenue,status,staff,{l_exprs} FROM lines"
    for row in con.execute(sql):
        oid, date, item, qb, qs, unit, rev, status, staff, note, up, disc, cp, imei = row
        d = _dt.date.fromisoformat(date[:10]) if date else None
        o = orders.get(oid)
        ln = Line(
            order_id=oid, date=d, money=rev, status=status or "unknown",
            item=item or "", qty=qb, qty_sold=qs, staff=staff or "",
            customer=o.customer if o else "", unit=unit or "", note=note or "",
            unit_price=up, discount=disc, cost_price=cp, imei=imei or "",
            customer_id=o.customer_id if o else "",
            customer_group=o.customer_group if o else "",
        )
        lines.append(ln)
        if o is not None:
            o.lines.append(ln)
    extra = {"tradein": [], "warranty": []}
    try:
        has = con.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='extras'").fetchone()
    except Exception:
        has = None
    if has:
        for kind, d, m in con.execute("SELECT kind,date,money FROM extras"):
            dv = _dt.date.fromisoformat(d) if d else None
            extra.setdefault(kind, []).append({"date": dv, "money": float(m or 0.0)})

    item_categories = {}
    item_codes = {}
    item_meta = {}
    try:
        has_cat = con.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='item_categories'").fetchone()
    except Exception:
        has_cat = None
    if has_cat:
        ic_cols = {r[1] for r in con.execute("PRAGMA table_info(item_categories)")}
        opt_ic = [
            ("item_name", "''"),
            ("unit", "''"),
            ("cost", "NULL"),
            ("sell_price", "NULL"),
            ("active_ingredient", "''"),
            ("is_rx", "NULL"),
            ("size", "''"),
        ]
        ic_exprs = ", ".join(c if c in ic_cols else f"{d} AS {c}" for c, d in opt_ic)
        for row in con.execute(f"SELECT norm_item, category, item_code, {ic_exprs} FROM item_categories"):
            it, cat, code, iname, iu, icost, isell, ai, irx, isize = row
            meta = {
                "item_name": iname or "",
                "item_code": code or "",
                "category": cat or "",
                "unit": iu or "",
                "cost": float(icost) if icost is not None else None,
                "sell_price": float(isell) if isell is not None else None,
                "active_ingredient": ai or "",
                "is_rx": int(irx) if irx is not None and str(irx).strip() != "" else None,
                "size": isize or "",
            }
            keys = []
            if it:
                keys.append(it)
            if iname:
                keys.append(fold(iname))
                keys.append(re.sub(r"\s+", " ", re.sub(r"(\d)\s+(mg|g|kg|ml|l|mcg|ui|iu)\b", r"\1\2", fold(iname))).strip())
            if code:
                keys.append(fold(code))
            for k in keys:
                if k:
                    item_meta.setdefault(k, meta)
                    if cat:
                        item_categories.setdefault(k, cat)
            if it and code:
                item_codes[it] = code
            if iname and code:
                item_codes.setdefault(fold(iname), code)

    customer_groups = {}
    try:
        has_cg = con.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='customer_groups'").fetchone()
    except Exception:
        has_cg = None
    if has_cg:
        cg_cols = {r[1] for r in con.execute("PRAGMA table_info(customer_groups)")}
        cg_sql = ("SELECT norm_cust, customer_group, customer_id FROM customer_groups"
                  if "customer_id" in cg_cols else
                  "SELECT norm_cust, customer_group, '' FROM customer_groups")
        name_groups: dict[str, set[str]] = defaultdict(set)
        id_groups: dict[str, str] = {}
        for cust, grp, cid in con.execute(cg_sql):
            if cust and grp:
                name_groups[cust].add(grp)
            if cid and grp:
                id_groups.setdefault(fold(cid), grp)
        for cust, grps in name_groups.items():
            if len(grps) == 1:
                customer_groups[cust] = next(iter(grps))
        customer_groups.update(id_groups)

    staff_codes = {}
    try:
        has_sc = con.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='staff_codes'").fetchone()
    except Exception:
        has_sc = None
    if has_sc:
        for nc, sname in con.execute("SELECT norm_code, staff_name FROM staff_codes"):
            if nc and sname:
                staff_codes[nc] = sname

    unit_conversions = {}
    try:
        has_uc = con.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='unit_conversions'").fetchone()
    except Exception:
        has_uc = None
    if has_uc:
        for ni, nu, fac, bu in con.execute("SELECT norm_item, norm_unit, factor_to_base, base_unit FROM unit_conversions"):
            if ni and nu and fac:
                unit_conversions[(ni, nu)] = (float(fac), bu or "")

    price_changes = []
    try:
        has_pc = con.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='price_changes'").fetchone()
    except Exception:
        has_pc = None
    if has_pc:
        for ni, cd, op, np in con.execute("SELECT norm_item, change_date, old_price, new_price FROM price_changes"):
            if ni and cd:
                price_changes.append({"item": ni, "date": _dt.date.fromisoformat(cd[:10]), "old_price": op, "new_price": np})

    store_schema_flags = {}
    try:
        sf_row = con.execute("SELECT value FROM meta WHERE key='schema_flags'").fetchone()
        if sf_row and sf_row[0]:
            store_schema_flags = json.loads(sf_row[0])
    except Exception:
        pass

    con.close()
    return Dataset(store=store, orders=orders, lines=lines, extra=extra,
                   item_categories=item_categories, item_codes=item_codes,
                   customer_groups=customer_groups,
                   staff_codes=staff_codes,
                   unit_conversions=unit_conversions,
                   price_changes=price_changes,
                   store_schema_flags=store_schema_flags,
                   item_meta=item_meta,
                   db_path=str(db_path))


def schema_text(card):
    items = ", ".join(card.get("top_items") or [])[:1600]
    staff = ", ".join(card.get("staff") or [])[:500]
    statuses = ", ".join(card.get("statuses") or [])
    return (
        "NORMALIZED SQLITE SCHEMA\n"
        "orders(order_id TEXT, date TEXT 'YYYY-MM-DD', revenue REAL, status TEXT, staff TEXT, customer TEXT)\n"
        "lines(order_id TEXT, date TEXT, item TEXT, qty_base REAL, qty_sold REAL, unit TEXT, revenue REAL, status TEXT, staff TEXT)\n"
        "Rules: revenue is after line-level discount; exclude status 'cancel' and 'return' for revenue and order counts; "
        "order date is the order's date column; dates are inclusive; money is integer VND.\n"
        f"business={card['business_id']} range={card['date_min']}..{card['date_max']} "
        f"orders={card['n_orders']} lines={card['n_lines']} statuses=[{statuses}]\n"
        f"items_sample=[{items}]\nstaff_sample=[{staff}]"
    )


SYSTEM = (
    "You are DataMate, a Vietnamese tabular QA planner. Convert the question into ONE read-only SQLite SELECT query "
    "over the normalized schema. Output ONLY compact JSON: {\"sql\": \"SELECT ...\", \"type\": \"number|date\"}. "
    "Never invent columns. Use the provided as-of date for relative periods. Reply abstain when the schema cannot answer.\n\n"
)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out-dir", default=str(OUT / "qwen_sft"))
    ap.add_argument("--holdout-stores", default="")
    ap.add_argument("--stores", default="")
    args = ap.parse_args()
    only = {s for s in args.stores.split(",") if s}
    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    norm = OUT / "normalized" / "train"
    qs = load_jsonl(TRAIN_DIR / "questions.jsonl")
    ans = {a["id"]: a for a in load_jsonl(TRAIN_DIR / "answers.jsonl")}
    qs_by_store = defaultdict(list)
    for q in qs:
        qs_by_store[q["business_id"]].append(q)

    holdout = set(args.holdout_stores.split(","))
    stats = defaultdict(lambda: defaultdict(int))
    samples = []
    skipped = defaultdict(int)
    for sid in sorted(qs_by_store):
        if only and sid not in only:
            continue
        db = norm / f"{sid}.sqlite"
        card_p = norm / f"{sid}.schema.json"
        if not db.exists() or not card_p.exists():
            skipped["no_normalized_store"] += len(qs_by_store[sid])
            continue
        card = json.loads(card_p.read_text(encoding="utf-8"))
        sys_prompt = SYSTEM + schema_text(card)
        ds = dataset_from_db(db, sid)
        for q in qs_by_store[sid]:
            gold = ans[q["id"]]
            if gold.get("type") not in ("number", "date"):
                skipped["non_number_or_date"] += 1
                continue
            asof = _dt.date.fromisoformat(q["as_of_date"])
            val, ev = answer(ds, q["question"], asof)
            if val is None:
                skipped["engine_no_answer"] += 1
                continue
            sql, typ = sql_for(ev, q["question"])
            if not sql:
                skipped["no_sql_template"] += 1
                continue
            try:
                got = execute(db, sql)
            except Exception:
                skipped["sql_error"] += 1
                continue
            ok = False
            if gold["type"] == "number" and isinstance(got, (int, float)):
                ok = abs(float(got) - float(gold["answer"])) < 0.5
            elif gold["type"] == "date":
                ok = str(got) == str(gold["answer"])
            if not ok:
                skipped["result_mismatch"] += 1
                continue
            split = "val" if sid in holdout else "train"
            samples.append({
                "custom_id": q["id"], "store": sid, "split": split,
                "type": gold["type"], "sql": sql,
                "messages": [
                    {"role": "system", "content": sys_prompt},
                    {"role": "user", "content": f"Câu hỏi: {q['question']}\nNgày neo (as-of): {q['as_of_date']}"},
                    {"role": "assistant", "content": json.dumps({"sql": sql, "type": typ}, ensure_ascii=False)},
                ],
            })
            stats[sid]["kept"] += 1
            stats[sid]["total"] += 1
        print(f"{sid}: kept {stats[sid]['kept']}/{len(qs_by_store[sid])}", flush=True)

    for split in ("train", "val"):
        sub = [s for s in samples if s["split"] == split]
        p = out_dir / f"{split}.jsonl"
        with open(p, "w", encoding="utf-8") as fh:
            for s in sub:
                fh.write(json.dumps(s, ensure_ascii=False) + "\n")
        print(f"{split}: {len(sub)} -> {p}")
    with open(out_dir / "all.jsonl", "w", encoding="utf-8") as fh:
        for s in samples:
            fh.write(json.dumps(s, ensure_ascii=False) + "\n")

    manifest = {
        "n_samples": len(samples),
        "n_train": sum(1 for s in samples if s["split"] == "train"),
        "n_val": sum(1 for s in samples if s["split"] == "val"),
        "holdout_stores": sorted(holdout),
        "skipped": dict(skipped),
        "stores": {k: dict(v) for k, v in stats.items()},
        "sha256": {
            p.name: hashlib.sha256(p.read_bytes()).hexdigest()
            for p in out_dir.glob("*.jsonl")
        },
    }
    (out_dir / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2),
                                           encoding="utf-8")
    print(json.dumps(manifest["skipped"], ensure_ascii=False))
    print(f"total {len(samples)} samples")


if __name__ == "__main__":
    main()
