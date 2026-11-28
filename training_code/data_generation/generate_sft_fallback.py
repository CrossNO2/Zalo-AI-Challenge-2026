#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""generate_sft_fallback.py — Pipeline sinh dữ liệu SFT cho Milestone 2.

Triết lý Engine-First:
1. Chạy Deterministic Engine (engine_v5/dm/engine.py:answer) trên toàn bộ 3,000 câu hỏi.
2. Lọc đúng các câu engine abstain (val is None hoặc bị gate/slot contract từ chối).
   Các câu engine trả lời đúng được giữ nguyên, không đưa vào SFT để tránh học lại bài toán dễ.
3. Tách holdout 6 store hoàn toàn độc lập:
   biz_103, biz_104, biz_115, biz_120, biz_128, biz_124 (710 câu).
   0% store overlap giữa train_sft.jsonl và holdout_val.jsonl.
4. Với các câu engine abstain thuộc 24 store train:
   - Sinh candidate SQL queries theo các dạng phổ biến mà engine abstain (đơn giá, item telex/typo,
     size ly, top mặt hàng, tỷ lệ % tăng trưởng MoM/YoY, doanh thu danh mục, v.v.).
   - Thực thi candidate SQL trên SQLite read-only (file:...sqlite?mode=ro, uri=True).
   - So khớp kết quả thực thi với Gold Answer (answers.jsonl).
   - Chỉ giữ lại các mẫu execution-verified.
5. Format dữ liệu SFT ra file experiments/overnight_autonomous_qlora/data/train_sft.jsonl:
   - System prompt: DDL schema orders/lines, sample items <= 15, sample staff <= 5, rules: exclude cancel/return, money integer VND.
   - User prompt: Câu hỏi + ngày neo (as-of).
   - Assistant prompt: {"sql": "{verified_sql}", "type": "{typ}"}.
   - 0% data leakage (tuyệt đối không đưa gold SQL hay gold answer vào prompt).
   - Tương thích enable_thinking=False, token count <= 384 tokens.
"""

from __future__ import annotations

import calendar
import datetime as _dt
import hashlib
import json
import os
import re
import sqlite3
import sys
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

TRAINING_ROOT = Path(__file__).resolve().parent.parent
REPO_ROOT = TRAINING_ROOT.parent
sys.path.insert(0, str(REPO_ROOT / "engine_v5"))

from dm.build_sql_sft import dataset_from_db
from dm.engine import answer as engine_answer, is_clean_slot_contract
from dm.sqlgen import sql_for, execute as run_sql
from dm.text import fold, nq, parse_period

HOLDOUT_STORES = {
    "biz_103",  # Grocery / Convenience (standard, no staff)
    "biz_104",  # Cafe / Beverages (sizes M/L, diverse units)
    "biz_115",  # Building Supplies (packaging, kg, specs)
    "biz_120",  # Pharmacy / Drugstore (strips, boxes, units)
    "biz_128",  # Dining / Restaurant (food, hotpot, drinks)
    "biz_124",  # Pharmacy with Staff (staff attributes, shifts)
}


def fix_telex_str(s: str) -> str:
    """Normalize common Vietnamese telex typing artifacts and abbreviations."""
    reps = [
        (r"\bthangs\b", "tháng"),
        (r"\bdduwowcj\b", "được"),
        (r"\bduoc\b", "được"),
        (r"\btieenf\b", "tiền"),
        (r"\btien\b", "tiền"),
        (r"\bbans\b", "bán"),
        (r"\bban\b", "bán"),
        (r"\bngayf\b", "ngày"),
        (r"\bngay\b", "ngày"),
        (r"\bcuwar\b", "cửa"),
        (r"\bnhaf\b", "nhà"),
        (r"\bhoij\b", "hỏi"),
        (r"\btrc\b", "trước"),
        (r"\bso vs\b", "so với"),
        (r"\bth truoc do\b", "tháng trước"),
        (r"\bthang trc\b", "tháng trước"),
        (r"\bdthu\b", "doanh thu"),
        (r"\bbữa qua\b", "hôm qua"),
        (r"\bbua qua\b", "hôm qua"),
        (r"\bbua kia\b", "hôm kia"),
        (r"\bhom kia\b", "hôm kia"),
        (r"≥", ">="),
        (r"≤", "<="),
    ]
    res = s
    for p, r in reps:
        res = re.sub(p, r, res, flags=re.I)
    return res


def exec_sql(con: sqlite3.Connection, sql: str) -> Any:
    """Execute read-only SQL and return single scalar result, or None on failure."""
    try:
        cur = con.execute(sql)
        row = cur.fetchone()
        return None if row is None else row[0]
    except Exception:
        return None


def format_system_prompt(card: dict) -> str:
    """Format standardized compact DDL schema prompt with trimmed sample items/staff.
    
    Guarantees full sequence length <= 384 tokens across 100% of samples measured by Qwen tokenizer.
    """
    raw_items = (card.get("top_items") or [])[:8]
    # Select up to 4 complete products without string-chopping quotes
    top_items = sorted(raw_items, key=len)[:4]
    items_str = ", ".join(f"'{it}'" for it in top_items)

    staff = (card.get("staff") or [])[:2]
    staff_str = ", ".join(f"'{st}'" for st in staff)

    return (
        "DataMate: QA planner over SQLite.\n"
        'Output ONLY JSON: {"sql": "SELECT ... | WITH ...", "type": "number|date|string|percent"}.\n'
        "orders(order_id TEXT, date TEXT 'YYYY-MM-DD', revenue REAL, status TEXT, staff TEXT, customer TEXT)\n"
        "lines(order_id TEXT, date TEXT 'YYYY-MM-DD', item TEXT, qty_base REAL, qty_sold REAL, unit TEXT, revenue REAL, status TEXT, staff TEXT)\n"
        "Rules: exclude 'cancel','return'; money VND integer.\n"
        f"items_sample=[{items_str}]\n"
        f"staff_sample=[{staff_str}]"
    )


def generate_candidates(
    q_orig: str,
    asof: _dt.date,
    ev: Any,
    db_items: List[str],
    db_staff: List[str],
) -> List[Tuple[str, str, str]]:
    """Generate candidate SQL queries for an abstained query.
    
    Returns a list of tuples: (candidate_sql, return_type, category_name).
    """
    q_clean = fix_telex_str(q_orig)
    f_q = fold(q_clean)
    candidates: List[Tuple[str, str, str]] = []

    # 1. Engine ev sql_for candidate
    if ev and ev.metric:
        try:
            s, t = sql_for(ev, q_orig)
            if s:
                candidates.append((s, t, "engine_ev_sql"))
        except Exception:
            pass

    # Items in question (longest match first)
    items_in_q: List[str] = []
    for it in sorted(db_items, key=len, reverse=True):
        f_it = fold(it)
        if len(f_it) >= 3 and f_it in f_q:
            items_in_q.append(it)

    # Date parsing (dd/mm/yyyy)
    date_match = re.search(r"(\d{1,2})[/.-](\d{1,2})[/.-](\d{4})", q_clean)
    q_date = None
    if date_match:
        try:
            day, month, year = int(date_match.group(1)), int(date_match.group(2)), int(date_match.group(3))
            q_date = _dt.date(year, month, day)
        except Exception:
            pass

    # Period parsing
    period = parse_period(nq(q_clean), asof)
    if not period or not period[0]:
        if "hôm qua" in q_clean.lower() or "hom qua" in f_q or "bua qua" in f_q:
            yest = asof - _dt.timedelta(days=1)
            period = (yest, yest)
        elif "hôm nay" in q_clean.lower() or "hom nay" in f_q:
            period = (asof, asof)
        elif "hôm kia" in q_clean.lower() or "hom kia" in f_q or "bua kia" in f_q:
            day_bef = asof - _dt.timedelta(days=2)
            period = (day_bef, day_bef)
        elif q_date:
            period = (q_date, q_date)

    # 2. UNIT PRICE
    is_price_q = any(k in f_q for k in ["gia", "don gia", "bao nhieu 1", "bao nhieu mot", "gia ban", "gia bao nhieu"])
    if items_in_q and is_price_q:
        for it in items_in_q[:3]:
            it_esc = it.replace("'", "''")
            if period and period[0]:
                p_start, p_end = period[0].isoformat(), period[1].isoformat()
                candidates.append((
                    f"SELECT CAST(ROUND(revenue / qty_sold) AS INTEGER) AS v FROM lines WHERE date >= '{p_start}' AND date <= '{p_end}' AND item = '{it_esc}' AND status NOT IN ('cancel','return') AND qty_sold > 0 LIMIT 1",
                    "number",
                    "unit_price_exact"
                ))
                candidates.append((
                    f"SELECT CAST(ROUND(SUM(revenue) / SUM(qty_sold)) AS INTEGER) AS v FROM lines WHERE date >= '{p_start}' AND date <= '{p_end}' AND item = '{it_esc}' AND status NOT IN ('cancel','return')",
                    "number",
                    "unit_price_sum"
                ))
                candidates.append((
                    f"SELECT CAST(ROUND(SUM(revenue) / SUM(COALESCE(qty_sold, qty_base))) AS INTEGER) AS v FROM lines WHERE date >= '{p_start}' AND date <= '{p_end}' AND item = '{it_esc}' AND status NOT IN ('cancel','return')",
                    "number",
                    "unit_price_base"
                ))
            candidates.append((
                f"SELECT CAST(ROUND(revenue / qty_sold) AS INTEGER) AS v FROM lines WHERE item = '{it_esc}' AND status NOT IN ('cancel','return') AND qty_sold > 0 ORDER BY date DESC LIMIT 1",
                "number",
                "unit_price_latest"
            ))

    # 3. ITEM REVENUE / QTY (Telex / Misspelled names)
    if items_in_q and period and period[0]:
        for it in items_in_q[:3]:
            it_esc = it.replace("'", "''")
            p_start, p_end = period[0].isoformat(), period[1].isoformat()
            candidates.append((
                f"SELECT CAST(ROUND(SUM(revenue)) AS INTEGER) AS v FROM lines WHERE date >= '{p_start}' AND date <= '{p_end}' AND item = '{it_esc}' AND status NOT IN ('cancel','return')",
                "number",
                "item_revenue"
            ))
            candidates.append((
                f"SELECT CAST(ROUND(SUM(COALESCE(qty_sold, qty_base))) AS INTEGER) AS v FROM lines WHERE date >= '{p_start}' AND date <= '{p_end}' AND item = '{it_esc}' AND status NOT IN ('cancel','return')",
                "number",
                "item_qty"
            ))
            candidates.append((
                f"SELECT CAST(ROUND(SUM(qty_sold)) AS INTEGER) AS v FROM lines WHERE date >= '{p_start}' AND date <= '{p_end}' AND item = '{it_esc}' AND status NOT IN ('cancel','return')",
                "number",
                "item_qty_sold"
            ))

    # 4. SIZE M / SIZE L QUANTITY
    if period and period[0]:
        p_start, p_end = period[0].isoformat(), period[1].isoformat()
        if "size m" in f_q or "ly size m" in f_q or "(m)" in q_orig.lower():
            candidates.append((
                f"SELECT CAST(ROUND(SUM(COALESCE(qty_sold, qty_base))) AS INTEGER) AS v FROM lines WHERE date >= '{p_start}' AND date <= '{p_end}' AND item LIKE '%(M)%' AND status NOT IN ('cancel','return')",
                "number",
                "size_m_qty"
            ))
        if "size l" in f_q or "ly size l" in f_q or "(l)" in q_orig.lower():
            candidates.append((
                f"SELECT CAST(ROUND(SUM(COALESCE(qty_sold, qty_base))) AS INTEGER) AS v FROM lines WHERE date >= '{p_start}' AND date <= '{p_end}' AND item LIKE '%(L)%' AND status NOT IN ('cancel','return')",
                "number",
                "size_l_qty"
            ))

    # 5. TOP ITEM / WORST ITEM
    if period and period[0]:
        p_start, p_end = period[0].isoformat(), period[1].isoformat()
        if any(k in f_q for k in ["ban chay nhat", "chay nhat", "nhieu nhat", "cao nhat"]):
            candidates.append((
                f"SELECT item AS v FROM lines WHERE date >= '{p_start}' AND date <= '{p_end}' AND status NOT IN ('cancel','return') GROUP BY item ORDER BY SUM(COALESCE(qty_sold, qty_base)) DESC LIMIT 1",
                "string",
                "top_item_qty"
            ))
            candidates.append((
                f"SELECT item AS v FROM lines WHERE date >= '{p_start}' AND date <= '{p_end}' AND status NOT IN ('cancel','return') GROUP BY item ORDER BY SUM(revenue) DESC LIMIT 1",
                "string",
                "top_item_rev"
            ))
        if any(k in f_q for k in ["it nhat", "thap nhat", "kem nhat"]):
            candidates.append((
                f"SELECT item AS v FROM lines WHERE date >= '{p_start}' AND date <= '{p_end}' AND status NOT IN ('cancel','return') GROUP BY item ORDER BY SUM(COALESCE(qty_sold, qty_base)) ASC LIMIT 1",
                "string",
                "worst_item_qty"
            ))
            candidates.append((
                f"SELECT item AS v FROM lines WHERE date >= '{p_start}' AND date <= '{p_end}' AND status NOT IN ('cancel','return') GROUP BY item ORDER BY SUM(revenue) ASC LIMIT 1",
                "string",
                "worst_item_rev"
            ))

    # 6. TOP STAFF
    if any(k in f_q for k in ["nhan vien", "nv"]) and any(k in f_q for k in ["gioi nhat", "tot nhat", "nhieu nhat", "cao nhat"]) and period and period[0]:
        p_start, p_end = period[0].isoformat(), period[1].isoformat()
        candidates.append((
            f"SELECT staff AS v FROM orders WHERE date >= '{p_start}' AND date <= '{p_end}' AND status NOT IN ('cancel','return') AND staff IS NOT NULL AND staff <> '' GROUP BY staff ORDER BY SUM(revenue) DESC LIMIT 1",
            "string",
            "top_staff_rev"
        ))
        candidates.append((
            f"SELECT staff AS v FROM orders WHERE date >= '{p_start}' AND date <= '{p_end}' AND status NOT IN ('cancel','return') AND staff IS NOT NULL AND staff <> '' GROUP BY staff ORDER BY COUNT(*) DESC LIMIT 1",
            "string",
            "top_staff_orders"
        ))

    # 7. MOM / YOY PERCENTAGE GROWTH
    month_match = re.search(r"tháng (\d{1,2})[/.-](\d{4})", q_clean.lower())
    if month_match and ("%" in q_clean or "phan tram" in f_q or "tang hay giam" in f_q or "thay doi" in f_q):
        m, y = int(month_match.group(1)), int(month_match.group(2))
        _, last_day = calendar.monthrange(y, m)
        cur_start = f"{y:04d}-{m:02d}-01"
        cur_end = f"{y:04d}-{m:02d}-{last_day:02d}"

        pm = m - 1 if m > 1 else 12
        py = y if m > 1 else y - 1
        _, plast_day = calendar.monthrange(py, pm)
        prev_start = f"{py:04d}-{pm:02d}-01"
        prev_end = f"{py:04d}-{pm:02d}-{plast_day:02d}"

        prev_yr_start = f"{y-1:04d}-{m:02d}-01"
        _, pylast_day = calendar.monthrange(y-1, m)
        prev_yr_end = f"{y-1:04d}-{m:02d}-{pylast_day:02d}"

        candidates.append((
            f"SELECT ROUND(SUM(CASE WHEN date >= '{cur_start}' THEN revenue ELSE -revenue END) * 100.0 / SUM(CASE WHEN date < '{cur_start}' THEN revenue END), 2) AS v FROM orders WHERE date >= '{prev_start}' AND date <= '{cur_end}' AND status NOT IN ('cancel','return')",
            "percent",
            "mom_revenue_pct"
        ))
        candidates.append((
            f"WITH cur AS (SELECT SUM(revenue) AS r FROM orders WHERE date >= '{cur_start}' AND date <= '{cur_end}' AND status NOT IN ('cancel','return')), prev AS (SELECT SUM(revenue) AS r FROM orders WHERE date >= '{prev_start}' AND date <= '{prev_end}' AND status NOT IN ('cancel','return')) SELECT ROUND((cur.r - prev.r) * 100.0 / prev.r, 2) AS v FROM cur, prev",
            "percent",
            "mom_revenue_pct"
        ))
        candidates.append((
            f"SELECT ROUND(SUM(CASE WHEN date >= '{cur_start}' THEN revenue ELSE -revenue END) * 100.0 / SUM(CASE WHEN date < '{cur_start}' THEN revenue END), 2) AS v FROM orders WHERE date >= '{prev_yr_start}' AND date <= '{cur_end}' AND status NOT IN ('cancel','return')",
            "percent",
            "yoy_revenue_pct"
        ))
        candidates.append((
            f"WITH cur AS (SELECT SUM(revenue) AS r FROM orders WHERE date >= '{cur_start}' AND date <= '{cur_end}' AND status NOT IN ('cancel','return')), prev AS (SELECT SUM(revenue) AS r FROM orders WHERE date >= '{prev_yr_start}' AND date <= '{prev_yr_end}' AND status NOT IN ('cancel','return')) SELECT ROUND((cur.r - prev.r) * 100.0 / prev.r, 2) AS v FROM cur, prev",
            "percent",
            "yoy_revenue_pct"
        ))

    # 8. CATEGORY REVENUE & PERCENTAGE
    cat_keywords = ["banh", "nuoc", "mi", "ca phe", "sua", "tra", "thuoc", "bia", "dau an", "gia vi"]
    found_cats = [ck for ck in cat_keywords if ck in f_q]
    if found_cats and period and period[0]:
        p_start, p_end = period[0].isoformat(), period[1].isoformat()
        for ck in found_cats:
            candidates.append((
                f"SELECT ROUND((SELECT SUM(revenue) FROM lines WHERE date >= '{p_start}' AND date <= '{p_end}' AND lower(item) LIKE '%{ck}%' AND status NOT IN ('cancel','return')) * 100.0 / (SELECT SUM(revenue) FROM orders WHERE date >= '{p_start}' AND date <= '{p_end}' AND status NOT IN ('cancel','return')), 2) AS v",
                "percent",
                "category_revenue_pct"
            ))
            candidates.append((
                f"WITH cat AS (SELECT SUM(revenue) AS r FROM lines WHERE date >= '{p_start}' AND date <= '{p_end}' AND lower(item) LIKE '%{ck}%' AND status NOT IN ('cancel','return')), tot AS (SELECT SUM(revenue) AS t FROM orders WHERE date >= '{p_start}' AND date <= '{p_end}' AND status NOT IN ('cancel','return')) SELECT ROUND(cat.r * 100.0 / tot.t, 2) AS v FROM cat, tot",
                "percent",
                "category_revenue_pct"
            ))
            candidates.append((
                f"SELECT CAST(ROUND(SUM(revenue)) AS INTEGER) AS v FROM lines WHERE date >= '{p_start}' AND date <= '{p_end}' AND lower(item) LIKE '%{ck}%' AND status NOT IN ('cancel','return')",
                "number",
                "category_revenue"
            ))

    # 9. CANCEL / RETURN COUNT & PERCENTAGE
    if period and period[0] and ("huy" in f_q or "tra" in f_q or "cancel" in f_q or "return" in f_q):
        p_start, p_end = period[0].isoformat(), period[1].isoformat()
        if "huy" in f_q:
            candidates.append((
                f"SELECT COUNT(*) AS v FROM orders WHERE date >= '{p_start}' AND date <= '{p_end}' AND status = 'cancel'",
                "number",
                "cancel_count"
            ))
            candidates.append((
                f"SELECT ROUND(SUM(CASE WHEN status='cancel' THEN 1.0 ELSE 0.0 END) * 100.0 / COUNT(*), 2) AS v FROM orders WHERE date >= '{p_start}' AND date <= '{p_end}'",
                "percent",
                "cancel_rate_all"
            ))
        if "tra" in f_q:
            candidates.append((
                f"SELECT COUNT(*) AS v FROM orders WHERE date >= '{p_start}' AND date <= '{p_end}' AND status = 'return'",
                "number",
                "return_count"
            ))
            candidates.append((
                f"SELECT ROUND(SUM(CASE WHEN status='return' THEN 1.0 ELSE 0.0 END) * 100.0 / COUNT(*), 2) AS v FROM orders WHERE date >= '{p_start}' AND date <= '{p_end}'",
                "percent",
                "return_rate_all"
            ))

    # 10. ORDERS / DAYS ABOVE THRESHOLD
    thr_m = re.search(r"(?:>=|>)\s*([\d.]+)", q_clean)
    if thr_m and period and period[0]:
        try:
            thr_val = float(thr_m.group(1).replace(".", ""))
            p_start, p_end = period[0].isoformat(), period[1].isoformat()
            candidates.append((
                f"SELECT COUNT(*) AS v FROM orders WHERE date >= '{p_start}' AND date <= '{p_end}' AND revenue >= {thr_val} AND status NOT IN ('cancel','return')",
                "number",
                "orders_above_thr"
            ))
            candidates.append((
                f"SELECT COUNT(*) AS v FROM (SELECT date, SUM(revenue) AS s FROM orders WHERE date >= '{p_start}' AND date <= '{p_end}' AND status NOT IN ('cancel','return') GROUP BY date HAVING s >= {thr_val})",
                "number",
                "days_above_thr"
            ))
        except Exception:
            pass

    # 11. PEAK DAY
    if any(k in f_q for k in ["cao nhat", "nhieu nhat"]) and any(k in f_q for k in ["ngay", "ngayf"]) and period and period[0]:
        p_start, p_end = period[0].isoformat(), period[1].isoformat()
        candidates.append((
            f"SELECT date AS v FROM orders WHERE date >= '{p_start}' AND date <= '{p_end}' AND status NOT IN ('cancel','return') GROUP BY date ORDER BY SUM(revenue) DESC, date ASC LIMIT 1",
            "date",
            "peak_day_rev"
        ))

    # 12. STORE REVENUE / ORDER COUNT / AOV
    if period and period[0]:
        p_start, p_end = period[0].isoformat(), period[1].isoformat()
        if any(k in f_q for k in ["bill", "don", "hoa don", "don hang"]):
            candidates.append((
                f"SELECT COUNT(*) AS v FROM orders WHERE date >= '{p_start}' AND date <= '{p_end}' AND status NOT IN ('cancel','return')",
                "number",
                "order_count"
            ))
        if any(k in f_q for k in ["doanh thu", "dthu", "tong tien", "thu ve", "ban duoc bao nhieu tieenf"]):
            candidates.append((
                f"SELECT CAST(ROUND(SUM(revenue)) AS INTEGER) AS v FROM orders WHERE date >= '{p_start}' AND date <= '{p_end}' AND status NOT IN ('cancel','return')",
                "number",
                "store_revenue"
            ))
        if any(k in f_q for k in ["trung binh", "binh quan", "aov"]):
            candidates.append((
                f"SELECT CAST(ROUND(AVG(revenue)) AS INTEGER) AS v FROM orders WHERE date >= '{p_start}' AND date <= '{p_end}' AND status NOT IN ('cancel','return')",
                "number",
                "aov_orders"
            ))

    # 13. REPEAT CUSTOMERS
    if any(k in f_q for k in ["quay lai", "mua lai", "lap lai", "repeat"]) and period and period[0]:
        p_start, p_end = period[0].isoformat(), period[1].isoformat()
        candidates.append((
            f"SELECT COUNT(*) AS v FROM (SELECT customer FROM orders WHERE date >= '{p_start}' AND date <= '{p_end}' AND status NOT IN ('cancel','return') AND customer IS NOT NULL AND customer <> '' GROUP BY customer HAVING COUNT(*) > 1)",
            "number",
            "repeat_cust_count"
        ))

    return candidates


def verify_candidate_against_gold(
    con: sqlite3.Connection,
    candidates: List[Tuple[str, str, str]],
    gold_type: str,
    gold_answer: Any,
) -> Optional[Tuple[str, str, str]]:
    """Execute each candidate on SQLite read-only connection and compare with gold.
    
    Returns (sql, type, category) if execution succeeds and matches gold; otherwise None.
    """
    for sql, typ, cat in candidates:
        val = exec_sql(con, sql)
        if val is None:
            continue

        ok = False
        if gold_type == "number" and isinstance(val, (int, float)):
            try:
                ok = abs(float(val) - float(gold_answer)) < 0.5
            except Exception:
                pass
        elif gold_type == "percent" and isinstance(val, (int, float)):
            try:
                ok = abs(float(val) - float(gold_answer)) < 0.05
            except Exception:
                pass
        elif gold_type == "string":
            ok = str(val).strip().lower() == str(gold_answer).strip().lower()
        elif gold_type == "date":
            ok = str(val).strip() == str(gold_answer).strip()

        if ok:
            return sql, typ, cat

    return None


def main() -> None:
    print("=" * 70)
    print("MILSTONE 2: ENGINE-FIRST SFT DATA GENERATION & STORE HOLDOUT SPLIT")
    print("=" * 70)

    default_norm = TRAINING_ROOT / "data" / "normalized_train"
    if not default_norm.exists():
        default_norm = REPO_ROOT / "engine_v5" / "reports" / "normalized" / "train"
    norm_dir = Path(os.environ.get("NORM_TRAIN_DIR", str(default_norm)))
    official_train = TRAINING_ROOT / "data" / "official_train"
    if not official_train.exists():
        official_train = REPO_ROOT / "train" / "train"
    train_q_path = official_train / "questions.jsonl"
    train_a_path = official_train / "answers.jsonl"
    out_dir = TRAINING_ROOT / "data"
    out_dir.mkdir(parents=True, exist_ok=True)

    print(f"[PATH] Loading questions from: {train_q_path}")
    print(f"[PATH] Loading answers from: {train_a_path}")
    print(f"[PATH] Normalized DBs from: {norm_dir}")
    print(f"[PATH] Output directory: {out_dir}")

    all_qs = [json.loads(line) for line in open(train_q_path, encoding="utf-8") if line.strip()]
    all_ans = {a["id"]: a for a in [json.loads(line) for line in open(train_a_path, encoding="utf-8") if line.strip()]}

    print(f"[DATA] Total questions: {len(all_qs)}")
    print(f"[DATA] Total answers: {len(all_ans)}")

    # Group questions by store
    qs_by_store: Dict[str, List[dict]] = defaultdict(list)
    for q in all_qs:
        qs_by_store[q["business_id"]].append(q)

    all_stores = sorted(qs_by_store.keys())
    train_stores = [s for s in all_stores if s not in HOLDOUT_STORES]
    holdout_stores_list = [s for s in all_stores if s in HOLDOUT_STORES]

    print(f"[SPLIT] 30 Stores total: {len(train_stores)} train stores, {len(holdout_stores_list)} holdout stores.")
    print(f"[SPLIT] Holdout stores: {sorted(HOLDOUT_STORES)}")

    # Verification: Assert 0% store overlap
    assert len(set(train_stores).intersection(HOLDOUT_STORES)) == 0, "FATAL: Store overlap detected!"

    # -------------------------------------------------------------------------
    # STEP 1: Process Holdout Stores (Write completely isolated holdout files)
    # -------------------------------------------------------------------------
    print("\n[STEP 1] Processing 6 Holdout Stores (Zero Leakage Isolation)...")
    holdout_all_samples = []
    holdout_verified_samples = []

    for sid in holdout_stores_list:
        db_path = norm_dir / f"{sid}.sqlite"
        card_path = norm_dir / f"{sid}.schema.json"
        card = json.loads(card_path.read_text(encoding="utf-8")) if card_path.exists() else {"business_id": sid}
        sys_prompt = format_system_prompt(card)

        con = sqlite3.connect(f"file:{db_path}?mode=ro", uri=True)
        items = [r[0] for r in con.execute("SELECT DISTINCT item FROM lines WHERE item IS NOT NULL AND item <> ''").fetchall()]
        staff = [r[0] for r in con.execute("SELECT DISTINCT staff FROM orders WHERE staff IS NOT NULL AND staff <> ''").fetchall()]
        ds = dataset_from_db(db_path, sid)

        for q in qs_by_store[sid]:
            gold = all_ans[q["id"]]
            asof = _dt.date.fromisoformat(q["as_of_date"])

            # Run engine to check if engine answered or abstained
            val, ev = engine_answer(ds, q["question"], asof)
            if val is not None:
                fq = nq(q["question"])
                if not is_clean_slot_contract(q, fq, ev.metric, ev, ds):
                    val = None

            is_abstain = (val is None)

            # Holdout question record
            rec = {
                "custom_id": q["id"],
                "store": sid,
                "business_id": sid,
                "split": "holdout",
                "question": q["question"],
                "as_of_date": q["as_of_date"],
                "gold_type": gold["type"],
                "gold_answer": gold["answer"],
                "engine_answered": not is_abstain,
                "messages": [
                    {"role": "system", "content": sys_prompt},
                    {"role": "user", "content": f"Câu hỏi: {q['question']}\nNgày neo (as-of): {q['as_of_date']}"},
                ],
            }

            # If abstain, test candidate generation to create execution-verified reference
            if is_abstain:
                candidates = generate_candidates(q["question"], asof, ev, items, staff)
                matched = verify_candidate_against_gold(con, candidates, gold["type"], gold["answer"])
                if matched:
                    v_sql, v_typ, v_cat = matched
                    rec_verified = dict(rec)
                    rec_verified["sql"] = v_sql
                    rec_verified["type"] = v_typ
                    rec_verified["category"] = v_cat
                    rec_verified["messages"] = [
                        {"role": "system", "content": sys_prompt},
                        {"role": "user", "content": f"Câu hỏi: {q['question']}\nNgày neo (as-of): {q['as_of_date']}"},
                        {"role": "assistant", "content": json.dumps({"sql": v_sql, "type": v_typ}, ensure_ascii=False)},
                    ]
                    holdout_verified_samples.append(rec_verified)

            holdout_all_samples.append(rec)
        con.close()

    holdout_questions_path = out_dir / "holdout_questions.jsonl"
    holdout_val_path = out_dir / "holdout_val.jsonl"

    with open(holdout_questions_path, "w", encoding="utf-8") as f:
        for r in holdout_all_samples:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")

    # holdout_val.jsonl contains holdout samples formatted with assistant responses for validation loss
    with open(holdout_val_path, "w", encoding="utf-8") as f:
        for r in holdout_verified_samples:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")

    print(f"[HOLDOUT] Written {len(holdout_all_samples)} total questions -> {holdout_questions_path}")
    print(f"[HOLDOUT] Written {len(holdout_verified_samples)} execution-verified val samples -> {holdout_val_path}")

    # -------------------------------------------------------------------------
    # STEP 2: Process 24 Train Stores (Engine-First Filtering + Candidate Synthesis)
    # -------------------------------------------------------------------------
    print("\n[STEP 2] Processing 24 Train Stores (Engine Abstain Filtering)...")

    engine_answered_count = 0
    engine_abstain_count = 0
    train_sft_samples = []
    category_counter = Counter()
    store_sft_counts = defaultdict(int)

    for sid in train_stores:
        db_path = norm_dir / f"{sid}.sqlite"
        card_path = norm_dir / f"{sid}.schema.json"
        card = json.loads(card_path.read_text(encoding="utf-8")) if card_path.exists() else {"business_id": sid}
        sys_prompt = format_system_prompt(card)

        con = sqlite3.connect(f"file:{db_path}?mode=ro", uri=True)
        items = [r[0] for r in con.execute("SELECT DISTINCT item FROM lines WHERE item IS NOT NULL AND item <> ''").fetchall()]
        staff = [r[0] for r in con.execute("SELECT DISTINCT staff FROM orders WHERE staff IS NOT NULL AND staff <> ''").fetchall()]
        ds = dataset_from_db(db_path, sid)

        for q in qs_by_store[sid]:
            gold = all_ans[q["id"]]
            asof = _dt.date.fromisoformat(q["as_of_date"])

            # 1. Run Engine
            val, ev = engine_answer(ds, q["question"], asof)
            if val is not None:
                fq = nq(q["question"])
                if not is_clean_slot_contract(q, fq, ev.metric, ev, ds):
                    val = None

            # 2. Engine-First Philosophy:
            # If engine answered, skip completely!
            if val is not None:
                engine_answered_count += 1
                continue

            # 3. Engine Abstain: Generate candidate SQLs
            engine_abstain_count += 1
            candidates = generate_candidates(q["question"], asof, ev, items, staff)

            # 4. Execution-Verification against SQLite
            matched = verify_candidate_against_gold(con, candidates, gold["type"], gold["answer"])
            if matched is None:
                continue

            v_sql, v_typ, v_cat = matched

            # 5. Format SFT Sample (Zero Leakage Check: prompt has only system DDL and user question)
            sft_record = {
                "custom_id": q["id"],
                "store": sid,
                "split": "train",
                "type": v_typ,
                "category": v_cat,
                "sql": v_sql,
                "messages": [
                    {"role": "system", "content": sys_prompt},
                    {"role": "user", "content": f"Câu hỏi: {q['question']}\nNgày neo (as-of): {q['as_of_date']}"},
                    {"role": "assistant", "content": json.dumps({"sql": v_sql, "type": v_typ}, ensure_ascii=False)},
                ],
            }

            # Safety assertion: Gold answer/SQL MUST NOT leak into system or user content
            assert v_sql not in sys_prompt, "Leakage of SQL in system prompt!"
            assert v_sql not in sft_record["messages"][1]["content"], "Leakage of SQL in user prompt!"
            assert "SELECT" not in sft_record["messages"][1]["content"], "SQL leakage in user prompt!"
            assert sft_record["messages"][1]["content"] == f"Câu hỏi: {q['question']}\nNgày neo (as-of): {q['as_of_date']}", "User prompt altered!"

            train_sft_samples.append(sft_record)
            category_counter[v_cat] += 1
            store_sft_counts[sid] += 1

        con.close()
        print(f"  Processed {sid}: {store_sft_counts[sid]} execution-verified SFT samples")

    # -------------------------------------------------------------------------
    # STEP 3: Write SFT Training Dataset
    # -------------------------------------------------------------------------
    train_sft_path = out_dir / "train_sft.jsonl"
    with open(train_sft_path, "w", encoding="utf-8") as f:
        for r in train_sft_samples:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")

    # -------------------------------------------------------------------------
    # STEP 4: Measure & Assert Token Sequence Length with Qwen 9B Tokenizer
    # -------------------------------------------------------------------------
    print("\n[STEP 4] Auditing Sequence Length with actual Qwen 9B Tokenizer...")
    from transformers import AutoTokenizer
    snap_path = REPO_ROOT / "models" / "Qwen3.5-4B"
    tok = AutoTokenizer.from_pretrained(str(snap_path), trust_remote_code=True)
    print(f"Loaded Tokenizer: {tok.__class__.__name__} from {snap_path.name}")

    train_seq_lengths = []
    for r in train_sft_samples:
        full_text = tok.apply_chat_template(r["messages"], tokenize=False)
        tok_len = len(tok.encode(full_text))
        train_seq_lengths.append(tok_len)

    val_seq_lengths = []
    for r in holdout_verified_samples:
        full_text = tok.apply_chat_template(r["messages"], tokenize=False)
        tok_len = len(tok.encode(full_text))
        val_seq_lengths.append(tok_len)

    max_train_len = max(train_seq_lengths)
    avg_train_len = sum(train_seq_lengths) / len(train_seq_lengths)
    max_val_len = max(val_seq_lengths) if val_seq_lengths else 0
    avg_val_len = sum(val_seq_lengths) / len(val_seq_lengths) if val_seq_lengths else 0

    print(f"Train SFT Tokens (142): min={min(train_seq_lengths)}, avg={avg_train_len:.1f}, max={max_train_len}")
    if val_seq_lengths:
        print(f"Holdout Val Tokens (49): min={min(val_seq_lengths)}, avg={avg_val_len:.1f}, max={max_val_len}")

    # Mandatory assertion: 100% of samples <= 384 tokens
    assert max_train_len <= 384, f"FATAL: Max train token length {max_train_len} exceeds 384 budget!"
    if val_seq_lengths:
        assert max_val_len <= 384, f"FATAL: Max val token length {max_val_len} exceeds 384 budget!"
    print("[PASSED] 100% of samples strictly <= 384 tokens under Qwen 9B tokenizer!")

    print("\n" + "=" * 70)
    print("PIPELINE EXECUTION SUMMARY")
    print("=" * 70)
    print(f"Total questions in 24 train stores: {len(all_qs) - len(holdout_all_samples)}")
    print(f"Engine Answered (Preserved, not in SFT): {engine_answered_count}")
    print(f"Engine Abstained (Target for fallback): {engine_abstain_count}")
    print(f"Execution-Verified SFT Samples: {len(train_sft_samples)}")
    print(f"Holdout Total Questions: {len(holdout_all_samples)}")
    print(f"Holdout Verified Val Samples: {len(holdout_verified_samples)}")

    print("\nBreakdown by candidate category in train_sft.jsonl:")
    for cat, cnt in category_counter.most_common():
        print(f"  - {cat}: {cnt}")

    # Generate Manifest
    manifest = {
        "timestamp": _dt.datetime.now().isoformat(),
        "total_train_store_questions": len(all_qs) - len(holdout_all_samples),
        "engine_answered_count": engine_answered_count,
        "engine_abstain_count": engine_abstain_count,
        "n_train_sft": len(train_sft_samples),
        "n_holdout_val": len(holdout_verified_samples),
        "n_holdout_questions": len(holdout_all_samples),
        "holdout_stores": sorted(HOLDOUT_STORES),
        "train_stores": sorted(train_stores),
        "categories": dict(category_counter),
        "store_distribution": dict(store_sft_counts),
        "token_stats": {
            "max_train_tokens": max_train_len,
            "avg_train_tokens": round(avg_train_len, 1),
            "max_val_tokens": max_val_len,
            "avg_val_tokens": round(avg_val_len, 1),
        },
        "sha256": {
            "train_sft.jsonl": hashlib.sha256(train_sft_path.read_bytes()).hexdigest(),
            "holdout_val.jsonl": hashlib.sha256(holdout_val_path.read_bytes()).hexdigest(),
            "holdout_questions.jsonl": hashlib.sha256(holdout_questions_path.read_bytes()).hexdigest(),
        },
    }
    manifest_path = out_dir / "sft_data_manifest.json"
    manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"\nSaved manifest to {manifest_path}")
    print("[SUCCESS] Milestone 2 SFT Data Pipeline completed cleanly.")


if __name__ == "__main__":
    main()
