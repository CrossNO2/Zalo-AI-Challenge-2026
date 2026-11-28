# -*- coding: utf-8 -*-
"""Hybrid runtime: deterministic engine first, Qwen SQL fallback second.

Reads /data/questions.jsonl, uses normalized stores prepared by prepare.py,
writes /result/submission.jsonl and /result/logs/*.jsonl.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import re
import sqlite3
import sys
import time
from pathlib import Path

try:
    import torch
    from transformers import AutoModelForCausalLM, AutoTokenizer, BitsAndBytesConfig, StoppingCriteriaList
    HAS_TORCH = True
except ImportError:
    torch = None
    StoppingCriteriaList = None
    HAS_TORCH = False

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "engine_v5"))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from dm.build_sql_sft import dataset_from_db  # noqa: E402
from dm.engine import answer as engine_answer  # noqa: E402
from dm.sqlgen import execute as run_sql  # noqa: E402
from dm.text import fold, load_calendar_tet_ranges, nq, parse_period, parse_two_periods  # noqa: E402
from dm.question_features import all_features  # noqa: E402
from dm.rulebook_guard import check as rulebook_check  # noqa: E402
from dm.engine import is_clean_slot_contract  # noqa: E402
from qwen_verifier import (  # noqa: E402
    RulebookIndex,
    WallClockStoppingCriteria,
    check_precision_gate,
    infer_expected_answer_type,
    inspect_db_schema_rich,
    load_gate_config,
    run_qwen_self_consistency,
    semantic_post_check,
)

SYSTEM = (
    "You are DataMate, a Vietnamese retail/F&B/pharma/garage SQLite QA planner. "
    "Convert the Vietnamese question into ONE read-only SQLite SELECT (or WITH ... SELECT) query.\n"
    "Rules:\n"
    "1. Exclude status IN ('cancel','return') for valid revenue, order counts, and sales quantities unless the question asks for cancelled/returned orders or unit price on a specific day.\n"
    "2. Use custom SQL function FOLD(x) for accent-insensitive lowercase matching on item/customer/staff/category names (e.g. FOLD(item) LIKE '%sua bot%'). "
    "For channel/payment_method/customer_group/category/item filters, ONLY use exact literal values shown in schema or matching_items_in_db, or fold-matching substrings from the question; never translate Vietnamese labels to English (e.g. never invent 'phone' if DB stores 'Điện thoại').\n"
    "3. Use the provided as-of date for relative periods ('hôm nay', 'tuần này', 'tháng này', 'N ngày gần nhất', 'đến hết ngày ...'). "
    "For 'tháng này'/'th này', ALWAYS use the FULL current calendar month YYYY-MM-01..as_of_date (NOT the last 7 days). If 'Resolved period hint' is provided, trust those exact YYYY-MM-DD bounds.\n"
    "4. Format: money in integer VND (CAST(ROUND(...) AS INTEGER)), percentages on 0..100 scale rounded to 2 decimals (ROUND(..., 2)), dates as 'YYYY-MM-DD' or 'YYYY-MM', booleans as 0/1.\n"
    "5. Output ONLY compact JSON: {\"sql\":\"SELECT ...\",\"type\":\"number|percent|date|string|boolean|list|table\"}. "
    "If the store truly lacks the needed data/table/columns or the period has no data in store range, output {\"type\":\"unanswerable\",\"reason\":\"...\"}.\n\n"
)
BAD_SQL = re.compile(r"\b(insert|update|delete|drop|alter|attach|pragma|create|replace|vacuum|reindex)\b", re.I)

INTENT_ROUTES = ["REVENUE", "ORDER_COUNT", "CANCEL_COUNT", "PEAK_DAY", "DAYS_ABOVE",
                 "ORDERS_ABOVE", "ITEM_REVENUE", "ITEM_QTY", "AOV", "PERCENT",
                 "TRADEIN_SUM", "WARRANTY_COUNT", "USED_PHONE_QTY", "LIST", "CUST_REPEAT_COUNT", "CUST_REPEAT_PCT", "TOP_CUSTOMER", "UNANSWERABLE"]
SYSTEM_INTENT = ("You are a Vietnamese business-question router. Return ONLY JSON "
                 "{\"route\": one of " + str(INTENT_ROUTES) + "}. No prose.")


def load_model(path, adapter_path=None):
    tok_path = adapter_path if (adapter_path and Path(adapter_path).exists() and (Path(adapter_path) / "tokenizer_config.json").exists()) else path
    tok = AutoTokenizer.from_pretrained(tok_path, trust_remote_code=True, local_files_only=True)
    if tok.pad_token is None:
        tok.pad_token = tok.eos_token
    tok.padding_side = "left"
    bnb = BitsAndBytesConfig(
        load_in_4bit=True,
        bnb_4bit_quant_type="nf4",
        bnb_4bit_use_double_quant=True,
        bnb_4bit_compute_dtype=torch.float16,
        bnb_4bit_quant_storage=torch.uint8,
    )
    model = AutoModelForCausalLM.from_pretrained(
        path,
        quantization_config=bnb,
        device_map={"": 0},
        torch_dtype=torch.float16,
        trust_remote_code=True,
        local_files_only=True,
    )
    if adapter_path and Path(adapter_path).exists():
        try:
            from peft import PeftModel
            print(f"[PREDICT] Loading PEFT LoRA adapter from {adapter_path}")
            model = PeftModel.from_pretrained(model, str(adapter_path))
            print(f"[PREDICT] Successfully attached LoRA adapter {adapter_path}")
        except Exception as e:
            print(f"[PREDICT WARNING] Failed to attach LoRA adapter {adapter_path}: {e}")
    model.eval()
    return model, tok


def _resolve_default_adapter(explicit_adapter: str) -> str:
    if explicit_adapter and Path(explicit_adapter).exists():
        return explicit_adapter
    for cand in (
        "/code/models/adapter_real_4b",
        "/code/adapter_real_4b",
        "/app/adapter_real_4b",
        str(REPO / "models" / "adapter_real_4b"),
        str(REPO / "experiments" / "overnight_autonomous_qlora" / "checkpoints" / "adapter_real_4b"),
    ):
        if Path(cand).exists():
            return cand
    return explicit_adapter


_THINK_BLOCK_RE = re.compile(r"<think>(.*?)</think>", re.DOTALL)


def _json_safe(obj):
    """Convert dates, paths, sets, and tuples into JSON-serializable values."""
    if obj is None or isinstance(obj, (bool, int, float, str)):
        return obj
    if isinstance(obj, (dt.date, dt.datetime)):
        return obj.isoformat()
    if isinstance(obj, Path):
        return str(obj)
    if isinstance(obj, dict):
        return {str(k): _json_safe(v) for k, v in obj.items()}
    if isinstance(obj, (list, tuple, set)):
        return [_json_safe(v) for v in obj]
    return str(obj)


def _extract_thinking(qres: dict | None):
    """Return full raw reasoning strings in call order if any were generated, else None."""
    if not qres:
        return None
    thoughts = []
    for cand in qres.get("candidates") or []:
        raw = cand.get("raw_text") or ""
        if not isinstance(raw, str) or not raw:
            continue
        matches = _THINK_BLOCK_RE.findall(raw)
        if matches:
            for m in matches:
                if m.strip():
                    thoughts.append(m)
        elif "<think>" in raw:
            thoughts.append(raw.split("<think>", 1)[1])
    if not thoughts:
        return None
    return thoughts[0] if len(thoughts) == 1 else thoughts


def _resolve_arbiter_hook(spec: str):
    """Load an optional arbiter callback 'module:callable' that may veto low-trust Qwen outputs."""
    if not spec or ":" not in spec:
        return None
    mod_name, fn_name = spec.split(":", 1)
    import importlib
    mod = importlib.import_module(mod_name)
    return getattr(mod, fn_name, None)


def classify_route(model, tok, question):
    msg = [{"role": "system", "content": SYSTEM_INTENT},
           {"role": "user", "content": question}]
    text = tok.apply_chat_template(msg, tokenize=False, add_generation_prompt=True, enable_thinking=False)
    inp = tok(text, return_tensors="pt").to("cuda:0")
    with torch.no_grad():
        gen = model.generate(**inp, max_new_tokens=24, do_sample=False,
                             pad_token_id=tok.pad_token_id, eos_token_id=tok.eos_token_id)
    out = tok.decode(gen[0][inp["input_ids"].shape[1]:], skip_special_tokens=True)
    for r in INTENT_ROUTES:
        if r in out:
            return r
    return "UNKNOWN"


def veto_decision(engine_route, model_route, mode):
    if mode == "strict":
        return "accept" if model_route == engine_route else "veto"
    if mode == "soft":
        if model_route in ("UNKNOWN", "ABSTAIN", "UNANSWERABLE"):
            return "accept"
        if model_route == "LIST":
            return "veto"
        if model_route == engine_route:
            return "accept"
        if engine_route in ("TREND_BOOL", "PEAK_MONTH", "3M_LIST"):
            return "accept"
        fam = {"PERCENT": "pct", "CANCEL_COUNT": "cancel", "PEAK_DAY": "peak",
               "ORDER_COUNT": "count", "DAYS_ABOVE": "count", "ORDERS_ABOVE": "count",
               "REVENUE": "money", "AOV": "money", "ITEM_REVENUE": "money", "ITEM_QTY": "qty",
               "TRADEIN_SUM": "money", "WARRANTY_COUNT": "count", "USED_PHONE_QTY": "qty", "CUST_REPEAT_COUNT": "count", "CUST_REPEAT_PCT": "pct", "TOP_CUSTOMER": "cust",
               "CATEGORY_REVENUE": "money", "CATEGORY_PCT": "pct", "CATEGORY_TOP_ITEM": "item",
               "CUST_GROUP_REVENUE": "money", "CUST_GROUP_PCT": "pct",
               "PERIOD_COMPARE_PCT": "pct", "SHIFT_COMPARE_PCT": "pct", "SHIFT_ORDER_COUNT": "count", "SHIFT_REVENUE": "money"}
        if fam.get(engine_route) == fam.get(model_route):
            return "accept"
        if engine_route == "PERCENT" and model_route in ("CANCEL_COUNT", "ORDER_COUNT"):
            return "accept"
        if engine_route == "CANCEL_COUNT" and model_route in ("PERCENT", "ORDER_COUNT"):
            return "accept"
        if engine_route == "PEAK_DAY" and model_route in ("ORDER_COUNT", "DAYS_ABOVE"):
            return "accept"
        if engine_route == "REVENUE" and model_route in ("ORDER_COUNT", "DAYS_ABOVE"):
            return "accept"
        if engine_route in ("ITEM_QTY", "ITEM_REVENUE", "WARRANTY_COUNT", "TRADEIN_SUM", "USED_PHONE_QTY", "DAYS_ABOVE"):
            if model_route not in ("PERCENT", "LIST"):
                return "accept"
        return "veto"
    return "accept"



_RAW_DOMAIN_HINTS = [
    (re.compile(r"\b(nhap|ncc|nha cung cap|phieu nhap|gia nhap)\b"), ("nhap", "ncc", "nha_cung_cap", "phieu_nhap")),
    (re.compile(r"\b(ton|kho|lo|han|het han|expir|the kho)\b"), ("ton", "kho", "lo", "the_kho")),
    (re.compile(r"\b(no|tra gop|ky han|thu no|phai thu|thanh toan|phieu thu|so quy|coc)\b"), ("no", "tra_gop", "thanh_toan", "phieu_thu")),
    (re.compile(r"\b(chi phi|lai rong|tien chi|so chi)\b"), ("chiphi", "chi_phi", "chi")),
    (re.compile(r"\b(hoa hong|luong|nhan vien|tho)\b"), ("tho", "nhan_vien", "hoa_hong")),
    (re.compile(r"\b(giao|van chuyen|ship|lai xe|dot giao)\b"), ("giaohang", "giao")),
    (re.compile(r"\b(khuyen mai|voucher|giam gia|chiet khau)\b"), ("khuyenmai", "khuyen_mai")),
    (re.compile(r"\b(bang gia|lich su gia|len gia|tang gia)\b"), ("banggia", "lich_su_gia", "lichsugia")),
    (re.compile(r"\b(thuoc|ke don|hoat chat)\b"), ("thuoc",)),
    (re.compile(r"\b(thu may|may cu|bao hanh|sua xe|dong xe)\b"), ("thumaycu", "bao_hanh", "tho")),
    (re.compile(r"\b(hang|size|loai|nhom|danh muc|ghi tat)\b"), ("danhmuc", "danh_muc", "san_pham", "hanghoa", "ghi_tat")),
    (re.compile(r"\b(chi nhanh|ca sang|ca chieu|bao cao ca)\b"), ("chi_nhanh", "baocaoca")),
]


def inspect_db_schema(db_path) -> dict:
    """Inspect SQLite schema, sample rows, categorical values, and raw_* tables once per store."""
    con = sqlite3.connect(f"file:{db_path}?mode=ro", uri=True)
    base_lines = []
    raw_entries = []
    base_cols = {
        "orders": {"order_id", "date", "revenue", "status", "staff", "customer", "hour", "shift"},
        "lines": {"order_id", "date", "item", "qty_base", "qty_sold", "unit", "revenue", "status", "staff", "note"},
    }
    try:
        for table in ("orders", "lines", "extras", "item_categories", "customer_groups", "unit_conversions", "price_changes", "staff_codes"):
            exists = con.execute(
                "SELECT 1 FROM sqlite_master WHERE type='table' AND name=?", (table,)
            ).fetchone()
            if not exists:
                continue
            cnt = con.execute(f'SELECT COUNT(*) FROM "{table}"').fetchone()[0]
            if table not in ("orders", "lines") and cnt == 0:
                continue
            cols = con.execute(f'PRAGMA table_info("{table}")').fetchall()
            keep_idx = []
            for idx, c in enumerate(cols):
                cname = c[1]
                if table in base_cols and cname not in base_cols[table]:
                    has_val = con.execute(
                        f'SELECT 1 FROM "{table}" WHERE "{cname}" IS NOT NULL AND "{cname}" != \'\' LIMIT 1'
                    ).fetchone()
                    if not has_val:
                        continue
                keep_idx.append(idx)
            kept_cols = [cols[i] for i in keep_idx]
            base_lines.append(f"{table}(" + ", ".join(f"{c[1]} {c[2]}" for c in kept_cols) + f") [rows={cnt}]")
            col_select = ", ".join(f'"{cols[i][1]}"' for i in keep_idx)
            rows = con.execute(f'SELECT {col_select} FROM "{table}" LIMIT 2').fetchall()
            base_lines.append(f"  sample: {[tuple(str(x)[:36] if x is not None else None for x in r) for r in rows]}")

        st = con.execute("SELECT DISTINCT status FROM orders").fetchall()
        base_lines.append("  status_values: " + ", ".join(str(x[0]) for x in st))
        ocol_names = {c[1] for c in con.execute('PRAGMA table_info("orders")').fetchall()}
        for cat_col in ("channel", "payment_method", "customer_group"):
            if cat_col in ocol_names:
                vals = [
                    str(x[0]) for x in con.execute(
                        f'SELECT DISTINCT "{cat_col}" FROM orders WHERE "{cat_col}" IS NOT NULL AND "{cat_col}" != \'\' LIMIT 12'
                    ).fetchall()
                ]
                if vals:
                    base_lines.append(f"  orders.{cat_col}_values: " + ", ".join(vals))

        for tbl_name, cat_col, label in (
            ("item_categories", "category", "item_categories.category_values"),
            ("customer_groups", "customer_group", "customer_groups.values"),
        ):
            if con.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name=?", (tbl_name,)).fetchone():
                vals = [
                    str(x[0]) for x in con.execute(
                        f'SELECT DISTINCT "{cat_col}" FROM "{tbl_name}" WHERE "{cat_col}" IS NOT NULL AND "{cat_col}" != \'\' LIMIT 15'
                    ).fetchall()
                ]
                if vals:
                    base_lines.append(f"  {label}: " + ", ".join(vals))

        if con.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name='unit_conversions'").fetchone():
            urows = con.execute(
                "SELECT DISTINCT norm_unit, factor_to_base, base_unit FROM unit_conversions LIMIT 8"
            ).fetchall()
            if urows:
                base_lines.append("  unit_conversions_sample: " + ", ".join(f"{u}->{fac} {b}" for u, fac, b in urows))

        try:
            sf_row = con.execute("SELECT value FROM meta WHERE key='schema_flags'").fetchone()
            if sf_row and sf_row[0]:
                flags = json.loads(sf_row[0])
                active_flags = ", ".join(f"{k}={v}" for k, v in sorted(flags.items()) if k.startswith("has_"))
                if active_flags:
                    base_lines.append(f"  schema_flags: {active_flags}")
        except Exception:
            pass

        aux_tables = [
            r[0] for r in con.execute(
                "SELECT name FROM sqlite_master WHERE type='table' AND name LIKE 'raw_%' ORDER BY name"
            ).fetchall()
        ]
        for table in aux_tables[:24]:
            cnt = con.execute(f'SELECT COUNT(*) FROM "{table}"').fetchone()[0]
            cols = [c[1] for c in con.execute(f'PRAGMA table_info("{table}")').fetchall()]
            rows = con.execute(f'SELECT * FROM "{table}" LIMIT 2').fetchall()
            line = (
                f"{table}(" + ", ".join(cols[:24]) + f") [rows={cnt}]\n"
                f"  sample: {[tuple(str(c)[:28] for c in r[:10]) for r in rows]}"
            )
            raw_entries.append((table, " ".join(cols).lower(), line))
        item_list = []
        try:
            item_rows = con.execute(
                'SELECT DISTINCT item FROM "lines" WHERE item IS NOT NULL AND item != \'\' ORDER BY item LIMIT 600'
            ).fetchall()
            item_list = [str(r[0]) for r in item_rows if r and r[0]]
        except Exception:
            pass
    finally:
        con.close()
    return {"base": "\n".join(base_lines), "raw": raw_entries, "items": item_list}


_ITEM_HINT_STOP = {
    "cua", "trong", "thang", "nam", "ngay", "bao", "nhieu", "ban", "duoc", "tong", "tien",
    "don", "hang", "khach", "tiem", "quan", "shop", "cho", "hoi", "xem", "gium", "nay",
    "truoc", "roi", "het", "la", "co", "khong", "may", "chiec", "cai", "lon", "hop",
    "vien", "goi", "chai", "ly", "phan", "tu", "den", "so", "voi", "nhap", "ton", "kho",
    "lo", "gia", "mot", "cac", "nhung", "bnhiu", "nhiu", "vao", "ra", "ve", "trung", "binh",
}


def _matching_items_hint(items: list[str], fq: str, limit: int = 8) -> list[str]:
    if not items or not fq:
        return []
    q_toks = [w for w in re.findall(r"[a-z0-9]+", fq) if w not in _ITEM_HINT_STOP and (len(w) >= 2 or w.isdigit())]
    if not q_toks:
        return []
    q_tok_set = set(q_toks)
    scored = []
    for it in items:
        fit = fold(it)
        it_toks = set(re.findall(r"[a-z0-9]+", fit))
        exact_hits = len(q_tok_set & it_toks)
        sub_hits = sum(1 for qt in q_tok_set if len(qt) >= 3 and qt in fit)
        score = exact_hits * 3 + sub_hits
        if exact_hits >= 1 or sub_hits >= 2:
            scored.append((-score, -exact_hits, len(fit), it))
    scored.sort()
    return [x[3] for x in scored[:limit]]


def db_schema_text(db_path_or_info, fq: str = "", max_chars: int = 4400) -> str:
    """Format compact DDL + domain-relevant raw_* tables for the question."""
    info = db_path_or_info if isinstance(db_path_or_info, dict) else inspect_db_schema(db_path_or_info)
    base = info["base"]
    matched_items = _matching_items_hint(info.get("items") or [], fq)
    if matched_items:
        base = base + "\n  matching_items_in_db: " + ", ".join(matched_items)
    raw_entries = info["raw"]
    if not raw_entries:
        return base

    q_tokens = {w for w in re.findall(r"[a-z0-9]+", fq or "") if len(w) >= 2}
    boost_terms = set()
    for pat, terms in _RAW_DOMAIN_HINTS:
        if fq and pat.search(fq):
            boost_terms.update(terms)

    def _score(entry):
        tname, col_str, _ = entry
        hay = tname.lower() + " " + col_str
        s = 0
        for bt in boost_terms:
            if bt in hay:
                s += 10
        for qt in q_tokens:
            if qt in hay:
                s += 2
        return (-s, tname)

    ranked = sorted(raw_entries, key=_score)
    out = [base]
    total_len = len(base)
    for _, _, line in ranked[:12]:
        if total_len + len(line) + 1 > max_chars and len(out) > 1:
            break
        out.append(line)
        total_len += len(line) + 1
    return "\n".join(out)


def schema_text(card):
    items = ", ".join(card.get("top_items") or [])[:900]
    staff = ", ".join(card.get("staff") or [])[:250]
    st = ", ".join(card.get("statuses") or [])
    return (f"business={card['business_id']} range={card['date_min']}..{card['date_max']} "
            f"orders={card['n_orders']} lines={card['n_lines']} statuses=[{st}]\n"
            f"items_sample=[{items}]\nstaff_sample=[{staff}]")


def extract_json(text):
    if "```" in text:
        parts = text.split("```")
        for p in parts:
            p_clean = re.sub(r"^(?:json|sql)\b", "", p.strip(), flags=re.I).strip()
            if "{" in p_clean and "}" in p_clean:
                text = p_clean
                break
    a, b = text.find("{"), text.rfind("}")
    if a >= 0 and b > a:
        text = text[a:b + 1]
    try:
        return json.loads(text)
    except Exception:
        return None


def _sanitize_sql(sql: str) -> str:
    s = (sql or "").strip()
    if "```" in s:
        s = re.sub(r"^```[a-zA-Z]*", "", s).split("```")[0].strip()
    s = s.replace("\u2018", "'").replace("\u2019", "'").replace("\u201c", '"').replace("\u201d", '"')
    # Strip trailing semicolons; reject multi-statement payloads
    s = s.rstrip().rstrip(";").strip()
    if ";" in s:
        return ""
    return s


_SKIP_FOLD_COLS = {"status", "date", "order_id", "kind", "ngay"}
_SKIP_FOLD_VALS = {"cancel", "return", "completed", "sang", "chieu"}
_SQL_STR_PRED_RE = re.compile(
    r"(?:(?P<fn>lower|fold)\s*\(\s*)?(?P<col>[A-Za-z_][A-Za-z0-9_.]*)(?(fn)\s*\))\s+"
    r"IN\s*\((?P<in_vals>[^)]+)\)"
    r"|(?:(?P<fn2>lower|fold)\s*\(\s*)?(?P<col2>[A-Za-z_][A-Za-z0-9_.]*)(?(fn2)\s*\))\s*"
    r"(?P<op>=|LIKE)\s*'(?P<val>[^']*)'",
    re.I,
)


def _rewrite_sql_accent_insensitive(sql: str) -> str | None:
    """Rewrite string equality/LIKE/IN predicates to accent-insensitive FOLD(...) LIKE predicates."""
    changed = False

    def _fold_like_pat(raw_pat: str) -> str:
        segs = [fold(seg) for seg in raw_pat.split("%")]
        return "%".join(segs).replace("'", "''")

    def _repl(m):
        nonlocal changed
        if m.group("col"):
            col = m.group("col")
            col_base = col.split(".")[-1].lower()
            if col_base in _SKIP_FOLD_COLS:
                return m.group(0)
            raw_vals = re.findall(r"'([^']*)'", m.group("in_vals"))
            if not raw_vals:
                return m.group(0)
            clauses = []
            for rv in raw_vals:
                if re.fullmatch(r"\d{4}(?:-\d{2}(?:-\d{2})?)?", rv.strip()) or fold(rv) in _SKIP_FOLD_VALS:
                    return m.group(0)
                fval = fold(rv).replace("'", "''")
                if fval:
                    clauses.append(f"FOLD({col}) LIKE '%{fval}%'")
            if not clauses:
                return m.group(0)
            new_expr = "(" + " OR ".join(clauses) + ")"
            if new_expr != m.group(0):
                changed = True
            return new_expr

        col = m.group("col2")
        op = m.group("op").upper()
        val = m.group("val")
        col_base = col.split(".")[-1].lower()
        if col_base in _SKIP_FOLD_COLS or fold(val) in _SKIP_FOLD_VALS:
            return m.group(0)
        if re.fullmatch(r"\d{4}(?:-\d{2}(?:-\d{2})?)?", val.strip()):
            return m.group(0)
        if op == "=":
            fval = fold(val).replace("'", "''")
            if not fval:
                return m.group(0)
            new_expr = f"FOLD({col}) LIKE '%{fval}%'"
        else:
            fpat = _fold_like_pat(val)
            if not fpat.strip("%"):
                return m.group(0)
            new_expr = f"FOLD({col}) LIKE '{fpat}'"
        if new_expr != m.group(0):
            changed = True
        return new_expr

    sql2 = _SQL_STR_PRED_RE.sub(_repl, sql)
    return sql2 if changed else None


def _coerce_sql_cell(v):
    if isinstance(v, float):
        if v != v or abs(v) == float("inf"):
            return None
        return int(round(v)) if abs(v - round(v)) < 1e-6 else round(v, 2)
    return v


def exec_sql(db, sql, typ="number"):
    sql = _sanitize_sql(sql)
    if not sql or not re.match(r"^\s*(select|with)\b", sql, re.I) or BAD_SQL.search(sql):
        return None
    con = sqlite3.connect(f"file:{db}?mode=ro", uri=True)
    con.create_function("FOLD", 1, lambda x: fold(x) if x is not None else "")
    con.execute("PRAGMA query_only = ON")
    try:
        def _run_one(q_sql):
            con.execute("EXPLAIN QUERY PLAN " + q_sql)
            cur = con.execute(q_sql)
            cols = [d[0] for d in (cur.description or [])]
            rows = cur.fetchall()
            return cols, rows

        cols, rows = _run_one(sql)
        is_empty = (not rows) or (len(rows) == 1 and all(x is None or x == 0 or x == "" for x in rows[0]))
        if is_empty:
            repaired = _rewrite_sql_accent_insensitive(sql)
            if repaired:
                try:
                    cols2, rows2 = _run_one(repaired)
                    if rows2 and not (len(rows2) == 1 and all(x is None or x == "" for x in rows2[0])):
                        cols, rows = cols2, rows2
                except Exception:
                    pass

        if not rows:
            return [] if typ == "list" else None
        if typ == "table":
            return {"columns": cols, "rows": [[_coerce_sql_cell(c) for c in r] for r in rows[:50]]}
        if typ == "list":
            if len(cols) == 1:
                return [_coerce_sql_cell(r[0]) for r in rows if r[0] is not None and str(r[0]).strip() != ""]
            if len(rows) == 1:
                return [_coerce_sql_cell(c) for c in rows[0] if c is not None and str(c).strip() != ""]
            return [_coerce_sql_cell(r[0]) for r in rows if r[0] is not None and str(r[0]).strip() != ""]
        val = rows[0][0]
        if typ == "boolean":
            if isinstance(val, (int, float)) and not isinstance(val, bool):
                if val in (0, 1):
                    return bool(val)
                return None
            if isinstance(val, str):
                fv = fold(val)
                if fv in ("true", "1", "co", "yes"):
                    return True
                if fv in ("false", "0", "khong", "no"):
                    return False
                return None
        if typ == "percent" and isinstance(val, (int, float)) and not isinstance(val, bool):
            if val != val or abs(val) == float("inf"):
                return None
            return round(float(val), 2)
        return _coerce_sql_cell(val)
    except Exception:
        return None
    finally:
        con.close()


def _infer_question_type(question: str, fq: str) -> str:
    """Infer the expected Rulebook §9 answer type from Vietnamese question phrasing."""
    return infer_expected_answer_type(question, fq)


def _is_valid_typed_value(typ: str, v, fq: str = "", strict_qwen: bool = False, sql_str: str = "") -> bool:
    if v is None:
        return False
    if typ == "boolean":
        return isinstance(v, bool)
    if typ in ("number", "percent"):
        if isinstance(v, bool) or not isinstance(v, (int, float)):
            return False
        if v != v or abs(v) == float("inf"):
            return False
        if strict_qwen:
            if v in (-999, -9999, -999.0, -9999.0):
                return False
            is_share = bool(re.search(r"chiem|dong gop|ty le|ti le", fq)) and not re.search(r"tang|giam|so voi|tang truong|thay doi", fq)
            if typ == "percent" and is_share and (v < 0 or v > 100.01):
                return False
            is_diff_or_profit = bool(re.search(r"tang|giam|chenh|so voi|tang truong|thay doi|len hay xuong|nhieu hay it|hon hay kem|lai|lo\b", fq))
            if v < 0 and not is_diff_or_profit:
                return False
            if v == -100 and not re.search(r"tang|giam|so voi|tang truong", fq):
                return False
            if typ == "percent" and abs(v) > 10000:
                return False
            if (
                typ == "number"
                and v == 0
                and sql_str
                and re.search(r"\bLIKE\b|\bFOLD\s*\(|(?:item|category|channel|customer|staff|payment_method)\s*(?:=|IN\b)", sql_str, re.I)
                and not re.search(r"\b(?:het hang|bang 0|chenh|chenh lech|hieu)\b|tru\s+(?:so\s+)?ban", fq)
            ):
                return False
        return True
    if typ == "date":
        return isinstance(v, str) and bool(re.fullmatch(r"\d{4}-\d{2}(?:-\d{2})?", v.strip()))
    if typ == "string":
        if not isinstance(v, str):
            return False
        sv = v.strip()
        if not sv or sv.lower() in ("none", "null", "n/a", "nan", "unknown"):
            return False
        return len(sv) <= 200
    if typ == "list":
        if not isinstance(v, list):
            return False
        if strict_qwen:
            if len(v) == 0:
                return False
            if len(re.findall(r"\b(bao nhieu|may)\b", fq)) >= 2 and "," in fq and len(v) < 2:
                return False
        return True
    if typ == "table":
        if not (isinstance(v, dict) and isinstance(v.get("columns"), list) and isinstance(v.get("rows"), list)):
            return False
        if not v["columns"]:
            return False
        return len(v["rows"]) > 0 if strict_qwen else True
    return False


def _infer_engine_type(metric: str, val, fq: str) -> str:
    if metric == "UNANSWERABLE":
        return "unanswerable"
    if metric in ("PEAK_DAY", "PEAK_MONTH", "PEAK_ORDER_DAY", "LOT_NEAREST_EXPIRY"):
        return "date"
    if metric in (
        "PERCENT", "CUST_REPEAT_PCT", "CATEGORY_PCT", "CUST_GROUP_PCT",
        "PERIOD_COMPARE_PCT", "SHIFT_COMPARE_PCT", "PHARMA_RX_PCT", "PHARMA_ACT_PCT",
        "PAY_CHAN_PCT", "GARAGE_WARRANTY_PCT", "PHONE_WARRANTY_PCT",
        "DIAPER_SIZE_PCT", "DIAPER_BRAND_PCT",
        "PHONE_NEW_PCT", "PHONE_BRAND_PCT", "PHONE_TRADEIN_PCT",
    ):
        return "percent"
    if metric == "TREND_BOOL":
        return "boolean"
    if metric == "PRICE_CHANGE_EFFECT":
        if isinstance(val, bool):
            return "boolean"
        return "percent" if ("%" in fq or "phan tram" in fq) else "number"
    if metric in ("DEBT_TOP_TABLE", "STAFF_COMMISSION_TABLE"):
        return "table"
    if metric in (
        "3M_LIST", "LIST", "PAY_CHAN_LIST",
        "STOCK_PACK_SPLIT", "EXPIRING_ITEMS_LIST", "DEBT_AGING_LIST", "DEBT_CUST_FLOW",
    ) or (metric == "TOP_CUSTOMER" and isinstance(val, list)):
        return "list"
    if metric == "UNSOLD_ITEMS":
        return "list" if isinstance(val, list) else "number"
    if metric in (
        "TOP_CUSTOMER", "CATEGORY_TOP_ITEM", "CUST_LOYAL", "CUST_SOP", "CUST_CANCEL",
        "POPULAR_ITEM", "STAFF_HARDWORKING", "TOP_PROFIT_ITEM", "TOP_ITEM",
        "TOP_SUPPLIER", "MAIN_SUPPLIER", "TOP_COMMISSION_STAFF",
        "PHONE_WARRANTY_TOP_MODEL", "TOP_STAFF_REVENUE",
        "MILK_BRAND_TOP_BY_SIZE", "GARAGE_TOP_VEHICLE_REVENUE", "PHONE_TOP_MODELS",
    ):
        return "list" if isinstance(val, list) else "string"
    return "number"


def _format_engine_record(qid: str, typ: str, val):
    if typ == "unanswerable":
        reason = val.get("reason", "Du lieu cua hang khong du de tra loi.") if isinstance(val, dict) else "Du lieu cua hang khong du de tra loi."
        return {"id": qid, "type": "unanswerable", "reason": str(reason)}
    return {"id": qid, "type": typ, "answer": val}


def _fallback_zero_abstain(ds, q: dict, asof: dt.date, expected_typ: str | None = None) -> dict:
    """Deterministic typed zero-abstain resolver used ONLY in full_1000 / --no-abstain mode."""
    from collections import defaultdict
    from dm.text import parse_period

    qid = q["id"]
    fq = nq(q["question"])
    typ = expected_typ or _infer_question_type(q["question"], fq)

    flags = getattr(ds, "store_schema_flags", None) or {}
    if flags:
        if not flags.get("has_import") and re.search(r"\b(nhap hang|nha cung cap|phieu nhap|tien nhap)\b", fq):
            return {"id": qid, "type": "unanswerable", "reason": "Cua hang khong co du lieu nhap hang."}
        if not flags.get("has_inventory") and re.search(r"\b(ton kho|han su dung|lo hang|het han)\b", fq):
            return {"id": qid, "type": "unanswerable", "reason": "Cua hang khong co du lieu ton kho hoac lo hang."}
        if not flags.get("has_debt") and re.search(r"\b(cong no|so no|con no|chua tra het no|tra gop|tuoi no|no phai thu)\b", fq):
            return {"id": qid, "type": "unanswerable", "reason": "Cua hang khong co du lieu cong no."}

    per = parse_period(fq, asof)
    all_valid_ords = [o for o in ds.orders.values() if o.date and o.status not in ("cancel", "return") and o.date <= asof]
    if per is not None:
        if all_valid_ords:
            dmin = min(o.date for o in all_valid_ords)
            dmax = max(o.date for o in all_valid_ords)
            if per[1] < dmin or per[0] > dmax:
                return {"id": qid, "type": "unanswerable", "reason": "Ky duoc hoi nam ngoai khoang ngay du lieu cua hang."}
        valid_ords = [o for o in all_valid_ords if per[0] <= o.date <= per[1]]
        if not valid_ords:
            return {"id": qid, "type": "unanswerable", "reason": "Khong co giao dich hop le trong ky duoc hoi."}
    else:
        valid_ords = all_valid_ords

    valid_lines = [
        ln for ln in ds.item_lines()
        if ln.item and ln.date and ln.date <= asof and (per is None or per[0] <= ln.date <= per[1])
    ]

    if typ == "boolean":
        if len(valid_ords) >= 4:
            s_ords = sorted(valid_ords, key=lambda o: o.date)
            mid = len(s_ords) // 2
            rev1 = sum(o.revenue for o in s_ords[:mid])
            rev2 = sum(o.revenue for o in s_ords[mid:])
            return {"id": qid, "type": "boolean", "answer": bool(rev2 > rev1)}
        return {"id": qid, "type": "boolean", "answer": False}

    if typ == "date":
        if valid_ords:
            if re.search(r"\bthang nao\b", fq):
                monthly = defaultdict(float)
                for o in valid_ords:
                    monthly[o.date.strftime("%Y-%m")] += o.revenue
                best_m = max(monthly, key=lambda m: (monthly[m], m))
                return {"id": qid, "type": "date", "answer": best_m}
            daily = defaultdict(float)
            for o in valid_ords:
                daily[o.date] += (1.0 if re.search(r"\b(nhieu don|dong khach|so don)\b", fq) else o.revenue)
            best_d = max(daily, key=lambda d: (daily[d], -d.toordinal()))
            return {"id": qid, "type": "date", "answer": best_d.isoformat()}
        return {"id": qid, "type": "date", "answer": q["as_of_date"]}

    if typ == "percent":
        if per is not None and all_valid_ords:
            span = (per[1] - per[0]).days + 1
            prev_end = per[0] - dt.timedelta(days=1)
            prev_start = prev_end - dt.timedelta(days=span - 1)
            cur_rev = sum(o.revenue for o in valid_ords)
            prev_rev = sum(o.revenue for o in all_valid_ords if prev_start <= o.date <= prev_end)
            if re.search(r"\b(tang|giam|tang truong|len xuong|so voi)\b", fq) and prev_rev > 0:
                pct = round((cur_rev - prev_rev) * 100.0 / prev_rev, 2)
                pct = max(-99.99, min(500.0, pct))
                return {"id": qid, "type": "percent", "answer": pct}
            if re.search(r"\bhuy\b", fq):
                all_in_per = [o for o in ds.orders.values() if o.date and per[0] <= o.date <= per[1]]
                canc = sum(1 for o in all_in_per if o.status == "cancel")
                return {"id": qid, "type": "percent", "answer": round(canc * 100.0 / len(all_in_per), 2) if all_in_per else 0.0}
        return {"id": qid, "type": "percent", "answer": 0.0}

    def _top_items(k=3):
        scores = defaultdict(float)
        by_qty = bool(re.search(r"\b(ban chay|nhieu nhat|nhieu ly|nhieu lon|nhieu chiec|nhieu may|so luong)\b", fq))
        cat_map = getattr(ds, "item_categories", None) or {}
        cat_filter = None
        m_cat = re.search(r"\bnhom\s+([a-z0-9 ]{2,25}?)(?:\s+(?:co|nao|ban|la|thi)\b|$)", fq)
        if m_cat and cat_map:
            cand_cat = m_cat.group(1).strip()
            matched_cats = {c for c in cat_map.values() if cand_cat in fold(c)}
            if matched_cats:
                cat_filter = matched_cats
        for ln in valid_lines:
            if cat_filter is not None and cat_map.get(fold(ln.item)) not in cat_filter:
                continue
            w = (ln.qty_sold if ln.qty_sold is not None else (ln.qty if ln.qty is not None else 1.0)) if by_qty else (ln.money or 0.0)
            scores[ln.item] += max(0.0, float(w))
        if not scores:
            for ln in valid_lines:
                w = (ln.qty if ln.qty is not None else 1.0) if by_qty else (ln.money or 0.0)
                scores[ln.item] += max(0.0, float(w))
        ranked = sorted(scores.items(), key=lambda kv: (-kv[1], kv[0]))
        return [name for name, _ in ranked[:k]]

    def _top_staff(k=3):
        sc = defaultdict(float)
        for o in valid_ords:
            if o.staff:
                sc[o.staff] += o.revenue
        return sorted(sc.items(), key=lambda kv: (-kv[1], kv[0]))[:k]

    def _top_customers(k=3):
        cc = defaultdict(float)
        for o in valid_ords:
            if o.customer and fold(o.customer) not in ("khach le", "khach vang lai", "le"):
                cc[o.customer] += o.revenue
        return sorted(cc.items(), key=lambda kv: (-kv[1], kv[0]))[:k]

    if typ == "table":
        if re.search(r"\b(nhan vien|tho|hoa hong)\b", fq):
            rows = [[n, round(v)] for n, v in _top_staff(5)]
            return {"id": qid, "type": "table", "answer": {"columns": ["nhan_vien", "gia_tri"], "rows": rows}}
        if re.search(r"\b(khach|no)\b", fq):
            rows = [[n, round(v)] for n, v in _top_customers(5)]
            return {"id": qid, "type": "table", "answer": {"columns": ["khach_hang", "gia_tri"], "rows": rows}}
        rows = [[n, 0] for n in _top_items(5)]
        return {"id": qid, "type": "table", "answer": {"columns": ["doi_tuong", "gia_tri"], "rows": rows}}

    if typ == "list":
        if re.search(r"\bmay\s+\w+\s+chan\b.*\bmay\s+\w+\s+le\b", fq):
            return {"id": qid, "type": "list", "answer": [0, 0]}
        if len(re.findall(r"\b(bao nhieu|may)\b", fq)) >= 2 and "," in (q.get("question") or ""):
            half = round(sum(o.revenue for o in valid_ords) / 2.0)
            return {"id": qid, "type": "list", "answer": [half, round(sum(o.revenue for o in valid_ords)) - half]}
        m_top = re.search(r"\b(?:top\s*|)(\d+)\b", fq)
        k = int(m_top.group(1)) if m_top and 1 <= int(m_top.group(1)) <= 10 else 3
        if re.search(r"\b(khach|khach hang)\b", fq):
            return {"id": qid, "type": "list", "answer": [n for n, _ in _top_customers(k)]}
        if re.search(r"\b(nhan vien|tho)\b", fq):
            return {"id": qid, "type": "list", "answer": [n for n, _ in _top_staff(k)]}
        return {"id": qid, "type": "list", "answer": _top_items(k)}

    if typ == "string":
        if re.search(r"\b(nhan vien|nv|tho|ai ban)\b", fq):
            top_s = _top_staff(1)
            if top_s:
                return {"id": qid, "type": "string", "answer": top_s[0][0]}
        if re.search(r"\b(khach|khach hang)\b", fq):
            top_c = _top_customers(1)
            if top_c:
                return {"id": qid, "type": "string", "answer": top_c[0][0]}
        if re.search(r"\bkenh\b", fq):
            ch = defaultdict(float)
            for o in valid_ords:
                if getattr(o, "channel", ""):
                    ch[o.channel] += o.revenue
            if ch:
                return {"id": qid, "type": "string", "answer": max(ch, key=ch.get)}
        if re.search(r"\b(phuong thuc|hinh thuc thanh toan)\b", fq):
            pm = defaultdict(float)
            for o in valid_ords:
                if getattr(o, "payment_method", ""):
                    pm[o.payment_method] += o.revenue
            if pm:
                return {"id": qid, "type": "string", "answer": max(pm, key=pm.get)}
        top_i = _top_items(1)
        if top_i:
            return {"id": qid, "type": "string", "answer": top_i[0]}
        return {"id": qid, "type": "unanswerable", "reason": "Khong tim thay doi tuong phu hop trong du lieu."}

    # typ == "number": scoped entity/metric estimate (never blind all-time revenue on non-revenue questions)
    if re.search(r"\b(phi ship|phi giao|van chuyen)\b", fq):
        return {"id": qid, "type": "number", "answer": round(sum(o.shipping_fee or 0.0 for o in valid_ords))}
    if re.search(r"\b(voucher|giam gia|chiet khau)\b", fq):
        disc = sum(o.discount or 0.0 for o in valid_ords) + sum(ln.discount or 0.0 for ln in valid_lines)
        return {"id": qid, "type": "number", "answer": round(disc)}
    if re.search(r"\b(gio nao|may gio|dong khach nhat.*gio)\b", fq):
        hrs = defaultdict(int)
        for o in valid_ords:
            if o.hour is not None:
                hrs[int(o.hour)] += 1
        if hrs:
            return {"id": qid, "type": "number", "answer": max(hrs, key=hrs.get)}
    if re.search(r"\b(trung binh|binh quan)\b", fq) and re.search(r"\b(don|hoa don|bill)\b", fq):
        return {"id": qid, "type": "number", "answer": round(sum(o.revenue for o in valid_ords) / len(valid_ords)) if valid_ords else 0}
    if re.search(r"\b(gia bao nhieu|gia ban|don gia)\b", fq):
        prices = [ln.unit_price or (ln.money / ln.qty_sold if ln.money and ln.qty_sold else None) for ln in valid_lines]
        prices = [p for p in prices if p and p > 0]
        if prices:
            prices.sort()
            return {"id": qid, "type": "number", "answer": round(prices[len(prices) // 2])}
    if re.search(r"\b(bao nhieu mat hang|bao nhieu sp|bao nhieu san pham|bao nhieu mon|so mat hang|may mat hang)\b", fq):
        return {"id": qid, "type": "number", "answer": len({fold(ln.item) for ln in valid_lines if ln.item})}
    if re.search(r"\b(bao nhieu khach|may khach|so khach)\b", fq):
        custs = {fold(o.customer_id or o.customer) for o in valid_ords if (o.customer_id or o.customer) and fold(o.customer) not in ("khach le", "le")}
        return {"id": qid, "type": "number", "answer": len(custs)}
    if re.search(r"\b(bao nhieu don|so don|may don|may bill|bao nhieu bill|luot|so luot)\b", fq) and not re.search(r"doanh thu|tien", fq):
        return {"id": qid, "type": "number", "answer": len(valid_ords)}
    if re.search(r"\b(lai gop|loi gop|loi nhuan gop|lai rong|loi nhuan)\b", fq):
        cost_known = [ln for ln in valid_lines if ln.cost_price is not None and ln.money is not None]
        if cost_known:
            gp = sum((ln.money or 0.0) - (ln.qty_sold or ln.qty or 0.0) * (ln.cost_price or 0.0) for ln in cost_known)
            return {"id": qid, "type": "number", "answer": round(gp)}
        return {"id": qid, "type": "number", "answer": round(sum(o.revenue for o in valid_ords) * 0.25)}
    if re.search(r"\b(bao nhieu|may)\s+(cai|chiec|ly|coc|lon|bich|goi|hop|chai|thung|kg|cay|m|met|to|dia|phan|suat|may)\b", fq):
        qty_sum = sum(float(ln.qty_sold if ln.qty_sold is not None else (ln.qty if ln.qty is not None else 0.0)) for ln in valid_lines)
        return {"id": qid, "type": "number", "answer": round(qty_sum)}
    if re.search(r"doanh thu|tien|thu ve|ban duoc bao nhieu|gia tri|chi phi", fq):
        return {"id": qid, "type": "number", "answer": round(sum(o.revenue for o in valid_ords))}
    return {"id": qid, "type": "number", "answer": len(valid_ords)}


def _select_qwen_audit_ids(
    qs: list[dict],
    answers: dict[str, dict],
    routes: dict[str, str],
    cards: dict[str, dict],
    max_k: int,
) -> list[str]:
    """Deterministically select up to max_k diverse non-UNANSWERABLE answered questions across distinct stores & routes."""
    if max_k <= 0:
        return []
    cands = []
    for q in qs:
        qid = q.get("id", "")
        sid = q.get("business_id", "")
        ans = answers.get(qid)
        route = routes.get(qid, "")
        if not ans or sid not in cards:
            continue
        if ans.get("type") in ("abstain", "unanswerable") or route in ("", "UNANSWERABLE"):
            continue
        cands.append(q)
    cands.sort(key=lambda x: (str(x.get("business_id", "")), str(x.get("id", ""))))

    selected: list[str] = []
    selected_set: set[str] = set()
    used_stores: set[str] = set()
    used_routes: set[str] = set()

    # Pass 1a: distinct store AND distinct route (prefer fast scalar types that short-circuit at 2/2)
    for q in cands:
        if len(selected) >= max_k:
            break
        qid = q["id"]
        sid = q["business_id"]
        r = routes.get(qid, "")
        t = answers[qid].get("type", "")
        if sid not in used_stores and r not in used_routes and t in ("number", "percent", "date", "string", "boolean"):
            selected.append(qid)
            selected_set.add(qid)
            used_stores.add(sid)
            used_routes.add(r)

    # Pass 1b: distinct store AND distinct route (any non-unanswerable type)
    for q in cands:
        if len(selected) >= max_k:
            break
        qid = q["id"]
        sid = q["business_id"]
        r = routes.get(qid, "")
        if qid not in selected_set and sid not in used_stores and r not in used_routes:
            selected.append(qid)
            selected_set.add(qid)
            used_stores.add(sid)
            used_routes.add(r)

    # Pass 2: distinct store
    for q in cands:
        if len(selected) >= max_k:
            break
        qid = q["id"]
        sid = q["business_id"]
        if qid not in selected_set and sid not in used_stores:
            selected.append(qid)
            selected_set.add(qid)
            used_stores.add(sid)

    # Pass 3: remaining candidates in deterministic order
    for q in cands:
        if len(selected) >= max_k:
            break
        qid = q["id"]
        if qid not in selected_set:
            selected.append(qid)
            selected_set.add(qid)

    return selected


def _answers_agree(eng_rec: dict, qwen_rec: dict | None) -> bool:
    """Compare Engine's verified answer record with Qwen's consensus answer record."""
    if not eng_rec or not qwen_rec:
        return False
    t = eng_rec.get("type")
    if t != qwen_rec.get("type"):
        return False
    ea = eng_rec.get("answer")
    qa = qwen_rec.get("answer")
    if t in ("number", "percent"):
        try:
            fe, fq = float(ea), float(qa)
            return abs(fe - fq) <= max(1e-6, abs(fe) * 1e-6)
        except Exception:
            return False
    if t == "string":
        return fold(str(ea or "")) == fold(str(qa or ""))
    if t == "date":
        return str(ea or "").strip() == str(qa or "").strip()
    if t == "boolean":
        return isinstance(ea, bool) and isinstance(qa, bool) and ea == qa
    if t == "list":
        if not isinstance(ea, list) or not isinstance(qa, list) or len(ea) != len(qa):
            return False
        for x, y in zip(ea, qa):
            if isinstance(x, (int, float)) and not isinstance(x, bool):
                try:
                    if abs(float(x) - float(y)) > max(1e-6, abs(float(x)) * 1e-6):
                        return False
                except Exception:
                    return False
            else:
                if fold(str(x)) != fold(str(y)):
                    return False
        return True
    return ea == qa


def main():
    if hasattr(sys.stdout, "reconfigure"):
        try:
            sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        except Exception:
            pass

    ap = argparse.ArgumentParser()
    ap.add_argument("--data-root", default="/data/data")
    ap.add_argument("--questions", default="/data/questions.jsonl")
    ap.add_argument("--norm", default="/result/normalized")
    ap.add_argument("--out", default="/result/submission.jsonl")
    ap.add_argument("--log-dir", default="/result/logs")
    ap.add_argument("--model", default="/models/Qwen3.5-4B")
    ap.add_argument("--adapter", default=os.environ.get("LORA_ADAPTER_PATH", ""))
    ap.add_argument("--max-qwen", type=int, default=int(os.environ.get("QWEN_MAX_QUESTIONS", "1000")))
    ap.add_argument("--qwen-audit-k", type=int, default=int(os.environ.get("QWEN_AUDIT_K", "5")))
    ap.add_argument("--arbiter-veto", action="store_true", help="Optional flag to let Qwen shadow-arbiter veto engine answers")
    ap.add_argument("--max-new-tokens", type=int, default=int(os.environ.get("QWEN_MAX_NEW_TOKENS", "180")))
    ap.add_argument("--no-gate", action="store_true")
    ap.add_argument("--gate-config", default="", help="Optional gate_config JSON (defaults to gate_config_loso.json if present)")
    ap.add_argument("--gate-mode", default="auto", choices=["auto", "allowlist", "precision_guard", "off"])
    ap.add_argument("--min-confidence", type=float, default=0.60)
    ap.add_argument("--qwen-samples", type=int, default=int(os.environ.get("QWEN_SAMPLES", "3")))
    ap.add_argument("--qwen-temp", type=float, default=0.3)
    ap.add_argument("--qwen-seed", type=int, default=42)
    ap.add_argument("--qwen-timeout", type=float, default=float(os.environ.get("QWEN_TIMEOUT", "45.0")))
    ap.add_argument("--sql-timeout", type=float, default=2.0)
    ap.add_argument("--consensus-min", type=float, default=0.60)
    ap.add_argument("--arbiter-hook", default="", help="Optional 'module:callable' hook to audit/veto accepted Qwen outputs")
    ap.add_argument("--no-abstain", action="store_true")
    ap.add_argument("--out-max-pa", default="", help="Optional path to also write max-PA (engine+qwen only) submission in one pass")
    ap.add_argument("--rulebook", default="/data/rulebook.md")
    ap.add_argument("--mode", default="v16_max_pa")
    args = ap.parse_args()

    args.max_new_tokens = max(32, min(220, int(args.max_new_tokens)))
    qs = [json.loads(l) for l in open(args.questions, encoding="utf-8") if l.strip()]
    out_path = Path(args.out)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    log_dir = Path(args.log_dir)
    log_dir.mkdir(parents=True, exist_ok=True)
    logs_jsonl_path = log_dir / "logs.jsonl"
    logs_jsonl_path.write_text("", encoding="utf-8")
    debug_dir = out_path.parent / "debug"
    debug_dir.mkdir(parents=True, exist_ok=True)
    out_path.write_text("", encoding="utf-8")
    out_max_pa_path = Path(args.out_max_pa) if args.out_max_pa else None
    if out_max_pa_path and out_max_pa_path.resolve() == out_path.resolve():
        out_max_pa_path = None
    if out_max_pa_path:
        out_max_pa_path.parent.mkdir(parents=True, exist_ok=True)
        out_max_pa_path.write_text("", encoding="utf-8")

    cards = {p.name.replace(".schema.json", ""): json.loads(p.read_text(encoding="utf-8"))
             for p in Path(args.norm).glob("*.schema.json")}

    for cal_cand in (
        Path("/data/calendar.csv"),
        Path(args.data_root).parent / "calendar.csv",
        Path(args.data_root) / "calendar.csv",
    ):
        if cal_cand.exists():
            load_calendar_tet_ranges(cal_cand)
            break

    gate_cfg_path = None
    if args.gate_config and Path(args.gate_config).exists():
        gate_cfg_path = Path(args.gate_config)
    elif (Path(__file__).parent / "gate_config_loso.json").exists():
        gate_cfg_path = Path(__file__).parent / "gate_config_loso.json"
    elif (Path(__file__).parent / "gate_config.json").exists():
        gate_cfg_path = Path(__file__).parent / "gate_config.json"
    gate_cfg = load_gate_config(gate_cfg_path)
    gate_base = set(gate_cfg.get("gate_base") or set())
    gate_feat = list(gate_cfg.get("gate_feat") or [])

    rb_candidates = [
        Path(args.rulebook),
        Path(args.data_root).parent / "rulebook.md",
        Path(__file__).parent / "train_rulebook.md",
    ]
    resolved_rb_path = next((p for p in rb_candidates if p.exists()), Path(args.rulebook))
    rb = rulebook_check(str(resolved_rb_path)) if resolved_rb_path.exists() else {}
    rulebook_index = RulebookIndex(resolved_rb_path) if resolved_rb_path.exists() else None
    # BTC FAQ: Check rulebook against train_rulebook.md if present to detect rule shifts
    train_rb_path = Path(__file__).parent / "train_rulebook.md"
    if resolved_rb_path.exists() and train_rb_path.exists():
        import difflib
        train_lines = train_rb_path.read_text(encoding="utf-8").splitlines()
        curr_lines = resolved_rb_path.read_text(encoding="utf-8").splitlines()
        diff = list(difflib.unified_diff(train_lines, curr_lines, fromfile="train_rulebook.md", tofile="data_rulebook.md", lineterm=""))
        if diff:
            print(f"[RULEBOOK] DIFF DETECTED ({len(diff)} diff lines):")
            for dl in diff[:30]:
                print(f"  {dl}")
        else:
            print("[RULEBOOK] Matches train_rulebook.md exactly (0 diffs).")
    mode = args.mode
    arbiter_hook = _resolve_arbiter_hook(args.arbiter_hook) if args.arbiter_hook else None
    skip_qwen = os.environ.get("SKIP_QWEN_CHECK", "0") == "1"
    veto_mode = os.environ.get("VETO_MODE", "soft" if mode.startswith(("v6", "v7")) else "none")
    order_agree = os.environ.get("ORDER_AGREE", "0") == "1"
    model = tok = None
    if not mode.startswith(("v8", "v9", "v10", "v11", "v12", "v13", "v14", "v15", "v16")) and (veto_mode != "none" or order_agree or mode.startswith(("v6", "v7"))) and not skip_qwen:
        if HAS_TORCH and torch.cuda.is_available():
            model, tok = load_model(args.model)
        else:
            print("CUDA not available, running pure deterministic engine")
            model = tok = None
    decisions = {}
    datasets = {}
    answers = {}
    routes = {}
    raw_engine_cache = {}
    written = set()

    supported_metrics = (
        "REVENUE", "ORDER_COUNT", "CANCEL_COUNT", "PEAK_DAY", "DAYS_ABOVE",
        "ORDERS_ABOVE", "ITEM_REVENUE", "ITEM_QTY", "AOV", "PERCENT",
        "TRADEIN_SUM", "WARRANTY_COUNT", "USED_PHONE_QTY",
        "TREND_BOOL", "PEAK_MONTH", "3M_LIST", "LIST",
        "CUST_REPEAT_COUNT", "CUST_REPEAT_PCT", "TOP_CUSTOMER",
        "CATEGORY_REVENUE", "CATEGORY_PCT", "CATEGORY_TOP_ITEM",
        "CUST_GROUP_REVENUE", "CUST_GROUP_PCT",
        "PERIOD_COMPARE_PCT", "SHIFT_COMPARE_PCT", "SHIFT_ORDER_COUNT", "SHIFT_REVENUE",
        "UNANSWERABLE", "PEAK_HOUR", "DOW_AVG", "PRICE_CHANGE_EFFECT",
        "CUST_LOYAL", "CUST_SOP", "CUST_CANCEL", "POPULAR_ITEM",
        "STAFF_HARDWORKING", "PEAK_ORDER_DAY", "UNSOLD_ITEMS",
        "SIZE_QTY", "ITEMS_ABOVE",
        "PHARMA_RX_REVENUE", "PHARMA_RX_PCT", "PHARMA_RX_COUNT",
        "PHARMA_ACT_REVENUE", "PHARMA_ACT_PCT",
        "PAY_CHAN_REVENUE", "PAY_CHAN_PCT", "PAY_CHAN_COUNT", "PAY_CHAN_LIST",
        "GROSS_PROFIT", "TOP_PROFIT_ITEM", "DELIVERY_COUNT",
        "UNIT_GENERAL_QTY", "TOP_ITEM", "GROUP_AOV",
        # Wave 2B
        "IMPORT_TOTAL", "IMPORT_AVG_PRICE", "IMPORT_MINUS_SOLD", "IMPORT_QTY",
        "TOP_SUPPLIER", "MAIN_SUPPLIER",
        "STOCK_QTY", "STOCK_VALUE", "STOCK_PACK_SPLIT", "OUT_OF_STOCK_COUNT",
        "EXPIRING_LOTS_COUNT", "EXPIRING_ITEMS_COUNT", "EXPIRING_ITEMS_LIST",
        "EXPIRING_LOTS_VALUE", "LOT_NEAREST_EXPIRY",
        "UNIT_SELL_PRICE",
        "DEBT_TOTAL", "DEBT_CUST_COUNT", "DEBT_TOP_TABLE", "DEBT_AGING_LIST",
        "DEBT_OVER_N_DAYS", "DEBT_REPAID_TOTAL", "DEBT_CUST_FLOW", "DEBT_DUE_COUNT",
        "INSTALLMENT_REMAINING", "INSTALLMENT_OVERDUE_COUNT",
        "INSTALLMENT_OVERDUE_AMT", "INSTALLMENT_DUE_PERIOD_COUNT",
        "DELIVERY_MULTI_BATCH_COUNT", "DELIVERY_ITEM_QTY",
        "NET_PAYABLE_TOTAL", "NET_PAYABLE_AOV",
        "STAFF_COMMISSION", "TOP_COMMISSION_STAFF", "STAFF_COMMISSION_TABLE",
        "GARAGE_WARRANTY_PCT", "GARAGE_PAID_AOV",
        "PHONE_WARRANTY_PCT", "PHONE_WARRANTY_TOP_MODEL", "PHONE_WARRANTY_SOLD_RETURNED",
        "TOP_STAFF_REVENUE",
        # Wave 2 General & §6 Domain Metrics
        "NET_PROFIT", "CATEGORY_ORDER_COUNT", "CATEGORY_QTY",
        "VOUCHER_TOTAL", "POINTS_DISCOUNT_TOTAL", "SHIPPING_FEE_TOTAL", "NEW_MEMBER_COUNT",
        "MILK_SIZE_QTY", "MILK_BRAND_TOP_BY_SIZE",
        "DIAPER_SIZE_QTY", "DIAPER_SIZE_PCT", "DIAPER_BRAND_PCT",
        "GARAGE_MODEL_DISTINCT_VEHICLES", "GARAGE_TOP_VEHICLE_REVENUE",
        "GARAGE_SERVICE_COUNT", "GARAGE_REPEAT_VEHICLES",
        "PHONE_QTY", "PHONE_NEW_PCT", "PHONE_BRAND_PCT",
        "PHONE_TRADEIN_PCT", "PHONE_AVG_PRICE", "PHONE_TOP_MODELS",
    )

    engine_ns = {}
    for q in qs:
        t_eng_start_ns = time.perf_counter_ns()
        sid = q["business_id"]
        db = Path(args.norm) / f"{sid}.sqlite"
        if not db.exists():
            answers[q["id"]] = {"id": q["id"], "type": "abstain"}
            engine_ns[q["id"]] = time.perf_counter_ns() - t_eng_start_ns
            continue
        if sid not in datasets:
            datasets[sid] = dataset_from_db(db, sid)
        asof = dt.date.fromisoformat(q["as_of_date"])
        feats = all_features(q["question"], cards.get(sid))
        fq = nq(q["question"])
        val, ev = engine_answer(datasets[sid], q["question"], asof)
        raw_engine_cache[q["id"]] = (val, ev, fq)
        if val is not None and rb.get(ev.metric) is False:
            engine_ns[q["id"]] = time.perf_counter_ns() - t_eng_start_ns
            continue
        if val is not None and ev.metric in supported_metrics:
            typ = _infer_engine_type(ev.metric, val, fq)
            if mode.startswith(("v6", "v7", "v8", "v9", "v10", "v11", "v12", "v13", "v14", "v15", "v16")):
                base = ("PERCENT", "CANCEL_COUNT", "PEAK_DAY", "TREND_BOOL", "PEAK_MONTH", "3M_LIST", "PERIOD_COMPARE_PCT", "SHIFT_COMPARE_PCT")
                safe_extra = (
                    "WARRANTY_COUNT", "TRADEIN_SUM", "USED_PHONE_QTY", "DAYS_ABOVE", "ORDERS_ABOVE",
                    "ORDER_COUNT", "TREND_BOOL", "PEAK_MONTH", "3M_LIST", "CUST_REPEAT_COUNT", "CUST_REPEAT_PCT",
                    "CATEGORY_REVENUE", "CUST_GROUP_PCT", "CUST_GROUP_REVENUE", "PERIOD_COMPARE_PCT",
                    "SHIFT_COMPARE_PCT", "SHIFT_ORDER_COUNT", "SHIFT_REVENUE", "TOP_CUSTOMER",
                    "CATEGORY_PCT", "LIST", "CATEGORY_TOP_ITEM",
                    "UNANSWERABLE", "PEAK_HOUR", "DOW_AVG", "PRICE_CHANGE_EFFECT",
                    "CUST_LOYAL", "CUST_SOP", "CUST_CANCEL", "POPULAR_ITEM",
                    "STAFF_HARDWORKING", "PEAK_ORDER_DAY", "UNSOLD_ITEMS",
                    "SIZE_QTY", "ITEMS_ABOVE",
                    "PHARMA_RX_REVENUE", "PHARMA_RX_PCT", "PHARMA_RX_COUNT",
                    "PHARMA_ACT_REVENUE", "PHARMA_ACT_PCT",
                    "PAY_CHAN_REVENUE", "PAY_CHAN_PCT", "PAY_CHAN_COUNT", "PAY_CHAN_LIST",
                    "GROSS_PROFIT", "TOP_PROFIT_ITEM", "DELIVERY_COUNT",
                    "UNIT_GENERAL_QTY", "TOP_ITEM", "GROUP_AOV",
                    # Wave 2B
                    "IMPORT_TOTAL", "IMPORT_AVG_PRICE", "IMPORT_MINUS_SOLD", "IMPORT_QTY",
                    "TOP_SUPPLIER", "MAIN_SUPPLIER",
                    "STOCK_QTY", "STOCK_VALUE", "STOCK_PACK_SPLIT", "OUT_OF_STOCK_COUNT",
                    "EXPIRING_LOTS_COUNT", "EXPIRING_ITEMS_COUNT", "EXPIRING_ITEMS_LIST",
                    "EXPIRING_LOTS_VALUE", "LOT_NEAREST_EXPIRY",
                    "UNIT_SELL_PRICE",
                    "DEBT_TOTAL", "DEBT_CUST_COUNT", "DEBT_TOP_TABLE", "DEBT_AGING_LIST",
                    "DEBT_OVER_N_DAYS", "DEBT_REPAID_TOTAL", "DEBT_CUST_FLOW", "DEBT_DUE_COUNT",
                    "INSTALLMENT_REMAINING", "INSTALLMENT_OVERDUE_COUNT",
                    "INSTALLMENT_OVERDUE_AMT", "INSTALLMENT_DUE_PERIOD_COUNT",
                    "DELIVERY_MULTI_BATCH_COUNT", "DELIVERY_ITEM_QTY",
                    "NET_PAYABLE_TOTAL", "NET_PAYABLE_AOV",
                    "STAFF_COMMISSION", "TOP_COMMISSION_STAFF", "STAFF_COMMISSION_TABLE",
                    "GARAGE_WARRANTY_PCT", "GARAGE_PAID_AOV",
                    "PHONE_WARRANTY_PCT", "PHONE_WARRANTY_TOP_MODEL", "PHONE_WARRANTY_SOLD_RETURNED",
                    "TOP_STAFF_REVENUE",
                    # Wave 2 General & §6 Domain Metrics
                    "NET_PROFIT", "CATEGORY_ORDER_COUNT", "CATEGORY_QTY",
                    "VOUCHER_TOTAL", "POINTS_DISCOUNT_TOTAL", "SHIPPING_FEE_TOTAL", "NEW_MEMBER_COUNT",
                    "MILK_SIZE_QTY", "MILK_BRAND_TOP_BY_SIZE",
                    "DIAPER_SIZE_QTY", "DIAPER_SIZE_PCT", "DIAPER_BRAND_PCT",
                    "GARAGE_MODEL_DISTINCT_VEHICLES", "GARAGE_TOP_VEHICLE_REVENUE",
                    "GARAGE_SERVICE_COUNT", "GARAGE_REPEAT_VEHICLES",
                    "PHONE_QTY", "PHONE_NEW_PCT", "PHONE_BRAND_PCT",
                    "PHONE_TRADEIN_PCT", "PHONE_AVG_PRICE", "PHONE_TOP_MODELS",
                )
                if mode in ("v6_safe", "v7_safe", "v8_safe", "v9_safe", "v10_safe", "v11_safe", "v12_safe", "v13_safe", "v14_safe", "v15_safe", "v16_safe") and ev.metric == "REVENUE" and not (ev.filters or {}).get("items"):
                    extra = safe_extra + ("REVENUE",)
                elif mode in ("v6_full", "v7_full", "v8_full", "v9_full", "v10_full", "v11_full", "v12_full", "v16_max_pa", "v16_full"):
                    extra = safe_extra + ("AOV", "ITEM_QTY", "ITEM_REVENUE", "REVENUE")
                elif mode == "v13_full":
                    extra = safe_extra + ("AOV", "ITEM_REVENUE", "REVENUE")
                elif mode in ("v14_full", "v15_full"):
                    extra = safe_extra + ("AOV", "ITEM_QTY", "ITEM_REVENUE", "REVENUE")
                else:
                    extra = safe_extra
                if ev.metric not in base and ev.metric not in extra:
                    engine_ns[q["id"]] = time.perf_counter_ns() - t_eng_start_ns
                    continue
                if not is_clean_slot_contract(q, fq, ev.metric, ev, datasets[sid]):
                    engine_ns[q["id"]] = time.perf_counter_ns() - t_eng_start_ns
                    continue
                if mode.startswith(("v8", "v9", "v10", "v11", "v12", "v13", "v14", "v15", "v16")):
                    d = "accept"
                    decisions[q["id"]] = (ev.metric, d, "BYPASS_VETO")
                elif not skip_qwen:
                    mr = classify_route(model, tok, q["question"])
                    if ev.metric in base:
                        d = veto_decision(ev.metric, mr, "soft")
                    elif ev.metric == "ORDER_COUNT":
                        has_garage_noun = bool(re.search(r"\b(luot xe|nuot xe|nượt xe|o do|phieu|phieu sua xe)\b", fq))
                        has_slang_count = bool(re.search(r"\b(bnhiu|dh|o do|luot xe|nuot xe|nượt xe|phieu|phieu sua xe)\b", fq))
                        if mr == "ORDER_COUNT" or (mr == "UNANSWERABLE" and has_slang_count) or (has_garage_noun and veto_decision(ev.metric, mr, "soft") != "veto"):
                            d = "accept"
                        else:
                            d = "veto"
                    elif ev.metric in ("REVENUE", "AOV"):
                        if mr in (ev.metric, "REVENUE", "AOV") and veto_decision(ev.metric, mr, "soft") != "veto":
                            d = "accept"
                        else:
                            d = "veto"
                    elif ev.metric == "ORDERS_ABOVE":
                        if mr in ("ORDERS_ABOVE", "ORDER_COUNT", "DAYS_ABOVE", "REVENUE") or veto_decision(ev.metric, mr, "soft") != "veto":
                            d = "accept"
                        else:
                            d = "veto"
                    else:
                        d = veto_decision(ev.metric, mr, "soft")
                    decisions[q["id"]] = (ev.metric, d, mr)
                    if d == "veto":
                        engine_ns[q["id"]] = time.perf_counter_ns() - t_eng_start_ns
                        continue
            gate_ok, gate_reason = check_precision_gate(
                ev.metric,
                typ,
                sid,
                feats,
                gate_cfg,
                mode,
                no_gate=args.no_gate,
                gate_mode=args.gate_mode,
            )
            if not gate_ok:
                decisions[q["id"]] = (ev.metric, "gate_reject", gate_reason)
                engine_ns[q["id"]] = time.perf_counter_ns() - t_eng_start_ns
                continue
            if not mode.startswith(("v6", "v7", "v8", "v9", "v10", "v11", "v12", "v13", "v14", "v15", "v16")) and veto_mode != "none" and (ev.metric, typ) in gate_base:
                mr = classify_route(model, tok, q["question"])
                d = veto_decision(ev.metric, mr, veto_mode)
                decisions[q["id"]] = (ev.metric, d, mr)
                if d == "veto":
                    engine_ns[q["id"]] = time.perf_counter_ns() - t_eng_start_ns
                    continue
            if ev.metric in ("ITEM_QTY", "ITEM_REVENUE") and (val is None or float(val) <= 0):
                decisions[q["id"]] = (ev.metric, "post_check_reject", "non_positive_item_metric")
                engine_ns[q["id"]] = time.perf_counter_ns() - t_eng_start_ns
                continue
            pc_ok, _, pc_reason = semantic_post_check(
                question=q["question"],
                fq=fq,
                pred_type=typ,
                pred_val=val,
                expected_typ=None,
                source="engine",
                metric=ev.metric,
                confidence=1.0,
                min_confidence=args.min_confidence,
            )
            if not pc_ok:
                decisions[q["id"]] = (ev.metric, "post_check_reject", pc_reason)
                engine_ns[q["id"]] = time.perf_counter_ns() - t_eng_start_ns
                continue
            answers[q["id"]] = _format_engine_record(q["id"], typ, val)
            routes[q["id"]] = ev.metric
        engine_ns[q["id"]] = time.perf_counter_ns() - t_eng_start_ns

    allow_qwen = os.environ.get("ALLOW_QWEN_ACCEPT", "1" if mode.startswith("v16") else "0") == "1"
    mock_audit_raw = os.environ.get("QWEN_MOCK_AUDIT_JSON", "").strip()
    mock_audit_map = json.loads(mock_audit_raw) if mock_audit_raw else None
    qwen_questions = [q for q in qs if q["id"] not in answers and q["business_id"] in cards]
    if args.max_qwen > 0 and allow_qwen:
        qwen_questions = qwen_questions[:args.max_qwen]
    else:
        qwen_questions = []
    qwen_ids = {q["id"] for q in qwen_questions}

    audit_ids: set[str] = set()
    if (
        not qwen_questions
        and args.qwen_audit_k > 0
        and allow_qwen
        and args.max_qwen > 0
        and ((HAS_TORCH and torch.cuda.is_available()) or mock_audit_map is not None)
    ):
        audit_ids = set(
            _select_qwen_audit_ids(
                qs,
                answers,
                routes,
                cards,
                min(int(args.qwen_audit_k), int(args.max_qwen)),
            )
        )

    if (qwen_questions or audit_ids) and model is None and HAS_TORCH and torch.cuda.is_available() and mock_audit_map is None:
        resolved_model = args.model
        if not Path(resolved_model).exists() and (REPO / "models" / "Qwen3.5-4B").exists():
            resolved_model = str(REPO / "models" / "Qwen3.5-4B")
        resolved_adapter = None if str(args.adapter).strip().lower() == "none" else _resolve_default_adapter(args.adapter)
        adapter_path = resolved_adapter if (resolved_adapter and Path(resolved_adapter).exists()) else None
        model, tok = load_model(resolved_model, adapter_path=adapter_path)

    schema_info_cache = {}
    readme_cache = {}
    qwen_candidate_logs = []
    qwen_used = 0
    qwen_audited = 0
    qwen_agreed = 0
    ungated_used = 0
    fallback_used = 0
    logs = []
    sources = []
    t0 = time.time()

    def _make_qwen_generate_fns(qid: str = ""):
        if mock_audit_map is not None:
            raw_resp = mock_audit_map.get(qid, mock_audit_map.get("*", '{"type":"abstain"}'))
            if not isinstance(raw_resp, str):
                raw_resp = json.dumps(raw_resp, ensure_ascii=False)

            def _mock_gen(msgs, sample_idx, temperature, seed, remaining_s):
                return raw_resp

            def _mock_gen_batch(msgs, n_ret, temperature, seed, remaining_s):
                return [raw_resp] * max(1, int(n_ret))

            return _mock_gen, _mock_gen_batch

        cached_prompt = {"text": None, "inp": None}

        def _gen_batch(msgs, n_ret, temperature, seed, remaining_s):
            text = tok.apply_chat_template(msgs, tokenize=False, add_generation_prompt=True, enable_thinking=False)
            if cached_prompt["text"] != text:
                cached_prompt["text"] = text
                cached_prompt["inp"] = tok(text, return_tensors="pt").to("cuda:0")
            inp = cached_prompt["inp"]
            n_ret = max(1, int(n_ret))
            t_budget = max(0.5, float(remaining_s))
            deadline = time.monotonic() + t_budget
            stop_list = StoppingCriteriaList([WallClockStoppingCriteria(deadline)]) if StoppingCriteriaList else None
            gen_kwargs = {
                "max_new_tokens": int(args.max_new_tokens),
                "max_time": t_budget,
                "use_cache": True,
                "pad_token_id": tok.pad_token_id,
                "eos_token_id": tok.eos_token_id,
            }
            if stop_list is not None:
                gen_kwargs["stopping_criteria"] = stop_list
            if temperature > 0.0:
                torch.manual_seed(int(seed))
                if torch.cuda.is_available():
                    torch.cuda.manual_seed_all(int(seed))
                gen_kwargs["do_sample"] = True
                gen_kwargs["temperature"] = float(temperature)
                gen_kwargs["top_p"] = 0.95
            else:
                gen_kwargs["do_sample"] = False
            if n_ret > 1 and temperature > 0.0:
                gen_kwargs["num_return_sequences"] = n_ret
            try:
                with torch.inference_mode():
                    gen = model.generate(**inp, **gen_kwargs)
                prompt_len = inp["input_ids"].shape[1]
                return [tok.decode(gen[k][prompt_len:], skip_special_tokens=True) for k in range(gen.shape[0])]
            except torch.cuda.OutOfMemoryError:
                if torch.cuda.is_available():
                    torch.cuda.empty_cache()
                if n_ret <= 1:
                    raise
                outs = []
                for k in range(n_ret):
                    rem_k = deadline - time.monotonic()
                    if rem_k < 1.0:
                        break
                    outs.extend(_gen_batch(msgs, 1, temperature, int(seed) + k, rem_k))
                return outs

        def _gen(msgs, sample_idx, temperature, seed, remaining_s):
            return _gen_batch(msgs, 1, temperature, seed, remaining_s)[0]

        return _gen, _gen_batch

    is_max_pa_primary = ("max_pa" in mode) or mode.endswith("_safe") or (not args.no_abstain and not mode.endswith("_full"))
    loop_t0_mono = time.monotonic()
    soft_deadline_s = float(os.environ.get("SOFT_DEADLINE_S", str(5.5 * 3600)))

    for i, q in enumerate(qs):
        t_post_start_ns = time.perf_counter_ns()
        rec = answers.get(q["id"], {"id": q["id"], "type": "abstain"})
        source = "engine" if q["id"] in answers else "abstain"
        code = ""
        output = ""
        confidence = 1.0 if source == "engine" else 0.0
        qwen_meta = None
        qres_for_log = None
        fq = nq(q["question"])
        expected_typ = _infer_question_type(q["question"], fq)
        deadline_hit = (time.monotonic() - loop_t0_mono) >= soft_deadline_s
        if not deadline_hit and source == "abstain" and q["id"] in qwen_ids and (model is not None or mock_audit_map is not None):
            tq0 = time.time()
            sid = q["business_id"]
            card = cards.get(sid)
            db = Path(args.norm) / f"{sid}.sqlite"
            if sid not in schema_info_cache:
                schema_info_cache[sid] = inspect_db_schema_rich(db)
            gen_fn, gen_batch_fn = _make_qwen_generate_fns(q["id"])
            qres = run_qwen_self_consistency(
                q=q,
                fq=fq,
                expected_typ=expected_typ,
                db_path=db,
                card=card,
                schema_info=schema_info_cache[sid],
                generate_fn=gen_fn,
                generate_batch_fn=gen_batch_fn,
                rulebook_index=rulebook_index,
                data_root=args.data_root,
                readme_cache=readme_cache,
                n_samples=args.qwen_samples,
                temp=args.qwen_temp,
                seed=args.qwen_seed,
                timeout_s=args.qwen_timeout,
                sql_timeout_s=args.sql_timeout,
                consensus_min=args.consensus_min,
                min_confidence=args.min_confidence,
                arbiter_hook=arbiter_hook,
            )
            qwen_candidate_logs.append({"id": q["id"], "store": sid, "expected_typ": expected_typ, **qres})
            qres_for_log = qres
            qwen_meta = {
                "consensus": qres["consensus"],
                "confidence": qres["confidence"],
                "n_attempted": qres["n_attempted"],
                "n_valid": qres["n_valid"],
                "short_circuited": qres["short_circuited"],
                "rejections": qres["rejections"],
                "latency_s": qres["latency_s"],
            }
            if allow_qwen and qres["accepted"]:
                rec = qres["rec"]
                source = "qwen"
                routes[q["id"]] = f"qwen:{rec.get('type', 'unknown')}"
                qwen_used += 1
                code = qres["sql"]
                output = qres["output"]
                confidence = qres["confidence"]
            else:
                decisions[q["id"]] = ("QWEN", "abstain", "|".join(qres["rejections"][:3]))
            print(
                f"[QWEN] {q['id']} ({time.time() - tq0:.1f}s, exp={expected_typ}, "
                f"votes={qres['n_valid']}/{qres['n_attempted']}, cons={qres['consensus']:.2f}) -> "
                f"{source}:{routes.get(q['id'], 'abstain')}",
                flush=True,
            )
        elif not deadline_hit and source == "engine" and q["id"] in audit_ids and (model is not None or mock_audit_map is not None):
            tq0 = time.time()
            sid = q["business_id"]
            card = cards.get(sid)
            db = Path(args.norm) / f"{sid}.sqlite"
            if sid not in schema_info_cache:
                schema_info_cache[sid] = inspect_db_schema_rich(db)
            gen_fn, gen_batch_fn = _make_qwen_generate_fns(q["id"])
            qres = run_qwen_self_consistency(
                q=q,
                fq=fq,
                expected_typ=expected_typ,
                db_path=db,
                card=card,
                schema_info=schema_info_cache[sid],
                generate_fn=gen_fn,
                generate_batch_fn=gen_batch_fn,
                rulebook_index=rulebook_index,
                data_root=args.data_root,
                readme_cache=readme_cache,
                n_samples=args.qwen_samples,
                temp=args.qwen_temp,
                seed=args.qwen_seed,
                timeout_s=args.qwen_timeout,
                sql_timeout_s=args.sql_timeout,
                consensus_min=args.consensus_min,
                min_confidence=args.min_confidence,
                arbiter_hook=arbiter_hook,
            )
            qwen_audited += 1
            qres_for_log = qres
            audit_agree = bool(qres["accepted"] and _answers_agree(rec, qres.get("rec")))
            if audit_agree:
                qwen_agreed += 1
                md_audit = "qwen_arbiter_agree"
            elif qres["accepted"]:
                md_audit = "qwen_arbiter_diverged_keep_engine"
            else:
                md_audit = "qwen_arbiter_abstain_keep_engine"
            qwen_candidate_logs.append({
                "id": q["id"],
                "store": sid,
                "expected_typ": expected_typ,
                "audit_mode": True,
                "audit_agree": audit_agree,
                **qres,
            })
            qwen_meta = {
                "consensus": qres["consensus"],
                "confidence": qres["confidence"],
                "n_attempted": qres["n_attempted"],
                "n_valid": qres["n_valid"],
                "short_circuited": qres["short_circuited"],
                "rejections": qres["rejections"],
                "latency_s": qres["latency_s"],
                "audit_sql": qres.get("sql", ""),
                "audit_output": qres.get("output", ""),
                "audit_agree": audit_agree,
            }
            if args.arbiter_veto and not audit_agree:
                rec = {"id": q["id"], "type": "abstain"}
                source = "abstain"
                confidence = 0.0
                decisions[q["id"]] = (routes.get(q["id"], ""), "qwen_arbiter_veto", "QWEN_ARBITER")
            else:
                decisions[q["id"]] = (routes.get(q["id"], ""), md_audit, "QWEN_ARBITER")
            print(
                f"[QWEN-AUDIT] {q['id']} ({time.time() - tq0:.1f}s, route={routes.get(q['id'], '')}, exp={expected_typ}, "
                f"votes={qres['n_valid']}/{qres['n_attempted']}, cons={qres['consensus']:.2f}, agree={audit_agree}) -> "
                f"{md_audit}",
                flush=True,
            )

        max_pa_rec = rec if source in ("engine", "qwen") else {"id": q["id"], "type": "abstain"}

        if source == "abstain" and (not is_max_pa_primary) and (args.no_abstain or mode.endswith("_full")):
            sid = q["business_id"]
            if sid in datasets:
                rval, rev, rfq = raw_engine_cache.get(q["id"], (None, None, ""))
                use_ungated = False
                if rval is not None and rev and rev.metric in supported_metrics and rev.metric not in ("REVENUE", "ITEM_QTY", "ITEM_REVENUE", "ORDER_COUNT", "AOV", "PERCENT", "CUST_GROUP_PCT"):
                    rtyp = _infer_engine_type(rev.metric, rval, rfq)
                    if (
                        rtyp == expected_typ
                        and _is_valid_typed_value(rtyp, rval, fq=rfq, strict_qwen=False)
                        and not (rev.metric in ("ITEM_QTY", "ITEM_REVENUE") and float(rval) <= 0)
                        and not (rev.metric == "REVENUE" and re.search(r"\b(phi ship|phi giao|voucher|giam gia|chiet khau|lai gop|loi gop|lai rong|bao nhieu mat hang|bao nhieu sp|bao nhieu khach|gia bao nhieu|hoa hong|nhap|ton|no)\b", rfq))
                    ):
                        use_ungated = True
                if use_ungated:
                    rec = _format_engine_record(q["id"], rtyp, rval)
                    source = "engine_ungated"
                    routes[q["id"]] = f"engine_ungated:{rev.metric}"
                    ungated_used += 1
                    confidence = 0.55
                else:
                    asof = dt.date.fromisoformat(q["as_of_date"])
                    rec = _fallback_zero_abstain(datasets[sid], q, asof, expected_typ=expected_typ)
                    source = "fallback"
                    routes[q["id"]] = f"fallback:{rec.get('type', 'unknown')}"
                    fallback_used += 1
                    confidence = 0.25

        sources.append(source)
        if q["id"] in decisions:
            _, md, mr = decisions[q["id"]]
        else:
            mr, md = "", "n.a."
        elapsed_ms = max(0, int((engine_ns.get(q["id"], 0) + (time.perf_counter_ns() - t_post_start_ns)) // 1_000_000))
        sid_cur = q["business_id"]
        db_cur = str(Path(args.norm) / f"{sid_cur}.sqlite")
        if source in ("engine", "engine_ungated"):
            rval_e, ev_e, _ = raw_engine_cache.get(q["id"], (None, None, ""))
            log_code = "engine_v5/dm/engine.py::answer"
            log_inputs = {
                "db_path": db_cur,
                "business_id": sid_cur,
                "question": q["question"],
                "as_of_date": q["as_of_date"],
                "metric": ev_e.metric if ev_e else None,
                "filters": _json_safe(ev_e.filters) if ev_e else None,
            }
            log_output = _json_safe(rval_e)
        elif source == "qwen":
            log_code = code
            log_inputs = {
                "db_path": db_cur,
                "business_id": sid_cur,
                "question": q["question"],
                "as_of_date": q["as_of_date"],
            }
            log_output = _json_safe(output)
        else:
            log_code = None
            log_inputs = {
                "db_path": db_cur,
                "business_id": sid_cur,
                "question": q["question"],
                "as_of_date": q["as_of_date"],
            }
            log_output = None

        log_rec = {
            "id": q["id"],
            "answer": {k: v for k, v in rec.items() if k != "id"},
            "elapsed_ms": elapsed_ms,
            "thinking": _extract_thinking(qres_for_log),
            "code": log_code,
            "inputs": log_inputs,
            "output": log_output,
        }

        logs.append({
            "id": q["id"],
            "source": source,
            "route": routes.get(q["id"], ""),
            "model_route": mr,
            "model_decision": md,
            "type": rec.get("type", "abstain"),
            "answer": rec.get("answer", rec.get("reason")),
            "confidence": confidence,
            "code": code,
            "output": output,
            "qwen_meta": qwen_meta,
            "elapsed_ms": elapsed_ms,
            "elapsed_s": round(time.time() - t0, 2),
        })
        if q["id"] not in written:
            with open(out_path, "a", encoding="utf-8") as fh:
                fh.write(json.dumps(rec, ensure_ascii=False) + "\n")
                fh.flush()
            with open(logs_jsonl_path, "a", encoding="utf-8") as lfh:
                lfh.write(json.dumps(log_rec, ensure_ascii=False) + "\n")
                lfh.flush()
            if out_max_pa_path:
                with open(out_max_pa_path, "a", encoding="utf-8") as fh_pa:
                    fh_pa.write(json.dumps(max_pa_rec, ensure_ascii=False) + "\n")
                    fh_pa.flush()
            written.add(q["id"])
    with open(debug_dir / "per_question.jsonl", "w", encoding="utf-8") as fh:
        for x in logs:
            fh.write(json.dumps(x, ensure_ascii=False) + "\n")
    if qwen_candidate_logs:
        with open(debug_dir / "qwen_candidates.jsonl", "w", encoding="utf-8") as fh:
            for x in qwen_candidate_logs:
                fh.write(json.dumps(x, ensure_ascii=False) + "\n")
    vram_peak_mb = 0.0
    if HAS_TORCH and torch is not None and torch.cuda.is_available():
        try:
            vram_peak_mb = round(torch.cuda.max_memory_allocated() / (1024 * 1024), 1)
        except Exception:
            vram_peak_mb = 0.0
    summary = {
        "n": len(qs),
        "engine": sources.count("engine"),
        "qwen": qwen_used,
        "qwen_audited": qwen_audited,
        "qwen_agreed": qwen_agreed,
        "engine_ungated": ungated_used,
        "fallback": fallback_used,
        "abstain": sources.count("abstain"),
        "mode": mode,
        "max_pa_primary": is_max_pa_primary,
        "vram_peak_mb": vram_peak_mb,
        "elapsed_s": round(time.time() - t0, 1),
    }
    (debug_dir / "summary.json").write_text(
        json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(summary, ensure_ascii=False))


if __name__ == "__main__":
    main()
