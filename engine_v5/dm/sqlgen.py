"""Translate the deterministic engine's evidence into a SQLite query.

The SQL is generated only from the period/filters that the engine already
resolved. Gold answers are never used to build the query; they are used later
only to keep execution-verified training pairs.
"""
from __future__ import annotations

import datetime as _dt
import json
import sqlite3


def _q(s):
    return "'" + str(s).replace("'", "''") + "'"


def _date_clause(start, end):
    return f"date >= {_q(start.isoformat())} AND date <= {_q(end.isoformat())}"


def _status_clause(include_cancel=False, include_return=False):
    if include_cancel and include_return:
        return "1=1"
    if include_cancel:
        return "status <> 'return'"
    if include_return:
        return "status <> 'cancel'"
    return "status NOT IN ('cancel','return')"


def sql_for(ev, question=""):
    """Return (sql, result_type) or (None, None)."""
    if ev.metric in ("NO_PERIOD", "") or ev.period[0] is None:
        return None, None
    start, end = ev.period[0], ev.period[1]
    base = f"{_date_clause(start, end)} AND {_status_clause()}"
    staff = ev.filters.get("staff") or []
    if staff:
        base += " AND staff IN (" + ",".join(_q(s) for s in staff) + ")"

    if ev.metric == "REVENUE":
        return f"SELECT CAST(ROUND(SUM(revenue)) AS INTEGER) AS v FROM orders WHERE {base}", "number"
    if ev.metric == "ORDER_COUNT":
        return f"SELECT COUNT(*) AS v FROM orders WHERE {base}", "number"
    if ev.metric == "CANCEL_COUNT":
        b = f"{_date_clause(start, end)} AND status = 'cancel'"
        if staff:
            b += " AND staff IN (" + ",".join(_q(s) for s in staff) + ")"
        return f"SELECT COUNT(*) AS v FROM orders WHERE {b}", "number"
    if ev.metric == "RETURN_COUNT":
        b = f"{_date_clause(start, end)} AND status = 'return'"
        if staff:
            b += " AND staff IN (" + ",".join(_q(s) for s in staff) + ")"
        return f"SELECT COUNT(*) AS v FROM orders WHERE {b}", "number"
    if ev.metric == "PEAK_DAY":
        return (f"SELECT date AS v FROM orders WHERE {base} GROUP BY date "
                f"ORDER BY SUM(revenue) DESC, date ASC LIMIT 1"), "date"
    if ev.metric == "DAYS_ABOVE" and ev.filters.get("threshold") is not None:
        thr = float(ev.filters["threshold"])
        return (f"SELECT COUNT(*) AS v FROM (SELECT date, SUM(revenue) AS s FROM orders "
                f"WHERE {base} GROUP BY date HAVING s >= {thr})"), "number"
    if ev.metric == "ORDERS_ABOVE" and ev.filters.get("threshold") is not None:
        thr = float(ev.filters["threshold"])
        return f"SELECT COUNT(*) AS v FROM orders WHERE {base} AND revenue >= {thr}", "number"

    items = ev.filters.get("items") or []
    if ev.metric in ("ITEM_REVENUE", "ITEM_QTY") and items:
        b = f"{_date_clause(start, end)} AND {_status_clause()}"
        b += " AND item IN (" + ",".join(_q(i) for i in items) + ")"
        if staff:
            b += " AND staff IN (" + ",".join(_q(s) for s in staff) + ")"
        if ev.metric == "ITEM_REVENUE":
            return f"SELECT CAST(ROUND(SUM(revenue)) AS INTEGER) AS v FROM lines WHERE {b}", "number"
        unit = ev.filters.get("unit")
        if unit:
            expr = (f"SUM(CASE WHEN lower(unit)={_q(str(unit).lower())} "
                    f"THEN COALESCE(qty_sold,qty_base) ELSE COALESCE(qty_base,qty_sold) END)")
        else:
            expr = "SUM(COALESCE(qty_base,qty_sold))"
        return f"SELECT CAST(ROUND({expr}) AS INTEGER) AS v FROM lines WHERE {b}", "number"

    if ev.metric == "USED_PHONE_QTY":
        b = f"{_date_clause(start, end)} AND {_status_clause()} AND item LIKE '%cũ%'"
        return f"SELECT CAST(ROUND(SUM(COALESCE(qty_base,qty_sold))) AS INTEGER) AS v FROM lines WHERE {b}", "number"

    return None, None


def execute(db_path, sql):
    con = sqlite3.connect(f"file:{db_path}?mode=ro", uri=True)
    try:
        row = con.execute(sql).fetchone()
        return None if row is None else row[0]
    finally:
        con.close()
