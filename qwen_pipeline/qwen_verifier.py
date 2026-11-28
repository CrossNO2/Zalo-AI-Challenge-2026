# -*- coding: utf-8 -*-
"""Modular Phase B (Precision Gate + Semantic Post-Checks) & Phase C (Verified Qwen SQL).

Designed to be imported by predict_hybrid.py and tested independently in unit tests.
All logic is general schema/text/slot based (no hardcoded question_id or business_id rules).
"""
from __future__ import annotations

import datetime as dt
import json
import math
import re
import sqlite3
import time
from collections import Counter, defaultdict
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Callable

try:
    import torch
    from transformers import StoppingCriteria
    HAS_TORCH = True
except ImportError:
    torch = None
    HAS_TORCH = False

    class StoppingCriteria:  # type: ignore[no-redef]
        pass

REPO = Path(__file__).resolve().parent.parent
import sys
if str(REPO / "engine_v5") not in sys.path:
    sys.path.insert(0, str(REPO / "engine_v5"))

from dm.text import fold, nq, parse_period, parse_two_periods  # noqa: E402


BAD_SQL = re.compile(
    r"\b(insert|update|delete|drop|alter|attach|detach|pragma|create|replace|vacuum|reindex)\b",
    re.I,
)

# ---------------------------------------------------------------------------
# Phase B: Precision Gate (LOSO + (metric, store) + feature slice guard)
# ---------------------------------------------------------------------------

def load_gate_config(path: Path | str | None) -> dict[str, Any]:
    """Load a gate_config JSON supporting legacy allowlists and LOSO precision guards."""
    if not path:
        return {}
    p = Path(path)
    if not p.exists():
        return {}
    try:
        raw = json.loads(p.read_text(encoding="utf-8"))
    except Exception:
        return {}

    gate_base: set[tuple[str, str]] = set()
    gate_feat: list[tuple[str, str, dict[str, int]]] = []
    if "groups" in raw and isinstance(raw["groups"], list):
        for g in raw["groups"]:
            key = g.get("key", "")
            parts = key.split("|")
            if len(parts) == 2:
                gate_base.add((parts[0], parts[1]))
            elif len(parts) >= 3:
                feats = {}
                for kv in parts[2].split(","):
                    if "=" in kv:
                        k, v = kv.split("=", 1)
                        feats[k] = int(v)
                gate_feat.append((parts[0], parts[1], feats))
    elif "thresholds" in raw and isinstance(raw["thresholds"], dict):
        th = raw.get("active_threshold", "0.6")
        for k in raw["thresholds"].get(th, {}):
            parts = k.split("|")
            if len(parts) >= 2:
                gate_base.add((parts[0], parts[1]))

    blocked_ms: set[tuple[str, str]] = set()
    for item in raw.get("blocked_metric_store", []) or []:
        if isinstance(item, (list, tuple)) and len(item) >= 2:
            blocked_ms.add((str(item[0]), str(item[1])))
        elif isinstance(item, dict) and item.get("metric") and item.get("store"):
            blocked_ms.add((str(item["metric"]), str(item["store"])))

    ms_prec: dict[tuple[str, str], dict[str, Any]] = {}
    raw_ms = raw.get("metric_store_precision")
    if isinstance(raw_ms, dict):
        for k_ms, item in raw_ms.items():
            if not isinstance(item, dict):
                continue
            m_name = str(item.get("metric") or (k_ms.split("|", 1)[0] if "|" in str(k_ms) else ""))
            s_name = str(item.get("store") or (k_ms.split("|", 1)[1] if "|" in str(k_ms) else ""))
            if m_name and s_name:
                ms_prec[(m_name, s_name)] = item
    elif isinstance(raw_ms, list):
        for item in raw_ms:
            if isinstance(item, dict) and item.get("metric") and item.get("store"):
                ms_prec[(str(item["metric"]), str(item["store"]))] = item

    blocked_metrics: set[tuple[str, str]] = set()
    for item in raw.get("blocked_metrics", []) or []:
        if isinstance(item, str) and "|" in item:
            m, t = item.split("|", 1)
            blocked_metrics.add((m, t))
        elif isinstance(item, (list, tuple)) and len(item) >= 2:
            blocked_metrics.add((str(item[0]), str(item[1])))

    blocked_feat: list[tuple[str, str, dict[str, int]]] = []
    for item in raw.get("blocked_metric_features", []) or []:
        if isinstance(item, dict) and item.get("metric") and item.get("features"):
            blocked_feat.append(
                (str(item["metric"]), str(item.get("type", "*")), dict(item["features"]))
            )
        elif isinstance(item, str) and "|" in item:
            parts = item.split("|")
            if len(parts) >= 3:
                feats = {}
                for kv in parts[2].split(","):
                    if "=" in kv:
                        k, v = kv.split("=", 1)
                        feats[k] = int(v)
                if feats:
                    blocked_feat.append((parts[0], parts[1] or "*", feats))

    return {
        "raw": raw,
        "gate_base": gate_base,
        "gate_feat": gate_feat,
        "loso_metrics": raw.get("loso_metrics", {}) or {},
        "blocked_metric_store": blocked_ms,
        "metric_store_precision": ms_prec,
        "blocked_metrics": blocked_metrics,
        "blocked_metric_features": blocked_feat,
        "min_loso_precision": float(raw.get("min_loso_precision", 0.60)),
        "min_store_precision": float(raw.get("min_store_precision", 0.60)),
        "min_store_n": int(raw.get("min_store_n", 5)),
    }


def check_precision_gate(
    metric: str,
    typ: str,
    store_id: str,
    feats: dict[str, int],
    gate_cfg: dict[str, Any],
    mode: str,
    no_gate: bool = False,
    gate_mode: str = "auto",
) -> tuple[bool, str]:
    """Evaluate per-(metric, store), LOSO, and feature-slice precision gates."""
    if no_gate or gate_mode == "off":
        return True, "gate_off"
    if not gate_cfg:
        return True, "no_gate_cfg"

    is_legacy = not mode.startswith(("v6", "v7", "v8", "v9", "v10", "v11", "v12", "v13", "v14", "v15", "v16"))
    effective_mode = "allowlist" if (gate_mode == "allowlist" or (gate_mode == "auto" and is_legacy)) else "precision_guard"

    if effective_mode == "allowlist":
        gate_base = gate_cfg.get("gate_base") or set()
        gate_feat = gate_cfg.get("gate_feat") or []
        if not gate_base and not gate_feat:
            return True, "empty_allowlist"
        if (metric, typ) in gate_base:
            return True, "allowlist_base"
        for m, t, cond in gate_feat:
            if m == metric and t == typ and all(feats.get(k) == v for k, v in cond.items()):
                return True, "allowlist_feat"
        return False, f"allowlist_blocked:{metric}|{typ}"

    # Precision-guard mode (LOSO + per-(metric, store) + store-feature guards)
    if (metric, store_id) in (gate_cfg.get("blocked_metric_store") or set()):
        return False, f"gate_blocked_metric_store:{metric}:{store_id}"

    ms_entry = (gate_cfg.get("metric_store_precision") or {}).get((metric, store_id))
    if ms_entry:
        n_s = int(ms_entry.get("n", 0))
        p_s = float(ms_entry.get("precision", 1.0))
        if n_s >= gate_cfg.get("min_store_n", 5) and p_s < gate_cfg.get("min_store_precision", 0.60):
            return False, f"gate_low_store_prec:{metric}:{store_id}:{p_s:.2f}"

    if (metric, typ) in (gate_cfg.get("blocked_metrics") or set()) or (metric, "*") in (gate_cfg.get("blocked_metrics") or set()):
        return False, f"gate_blocked_metric:{metric}|{typ}"

    loso_metrics = gate_cfg.get("loso_metrics") or {}
    l_entry = loso_metrics.get(f"{metric}|{typ}") or loso_metrics.get(metric)
    if isinstance(l_entry, dict):
        if l_entry.get("pass_loso_gate") is False:
            return False, f"gate_failed_loso:{metric}|{typ}"
        min_p = gate_cfg.get("min_loso_precision", 0.60)
        if int(l_entry.get("n", 0)) >= 15 and float(l_entry.get("wilson", 1.0)) < min_p:
            return False, f"gate_low_loso_wilson:{metric}|{typ}"

    for bm, bt, cond in gate_cfg.get("blocked_metric_features") or []:
        if bm == metric and bt in (typ, "*") and cond:
            if all(feats.get(k) == v for k, v in cond.items()):
                return False, f"gate_blocked_feature:{metric}|{typ}"

    return True, "gate_pass"


# ---------------------------------------------------------------------------
# Phase B: Expected Type Inference & Strict Semantic Post-Checks
# ---------------------------------------------------------------------------

_VN_NUM_WORDS = {"hai": 2, "ba": 3, "bon": 4, "tu": 4, "nam": 5, "sau": 6, "bay": 7, "tam": 8, "chin": 9, "muoi": 10}
_AGING_SPLIT_RE = re.compile(
    r"\b(?:nhom|phan|chia(?:\s+\w+){0,4}\s+theo|theo)\s+tuoi no\b|\btuoi no\b[^?]{0,80}\b0\s*[-–]\s*7\b"
)


def infer_expected_answer_type(question: str, fq: str | None = None) -> str:
    """Infer the expected Rulebook §9 answer type from Vietnamese question phrasing."""
    fq = nq(question) if fq is None else nq(fq)

    # 1. Table: explicit table or top-k with per-entity amounts ("mỗi người còn nợ bao nhiêu")
    if (
        re.search(
            r"\b(lap bang|tong hop thanh bang|bang thong ke|bang cong no|bang hoa hong|"
            r"cho bang|cai bang|kem so tien|kem so no|kem doanh thu|kem gia tri|"
            r"so no cua tung|cong no cua tung|doanh thu cua tung|chi tieu cua tung|"
            r"moi nguoi con no|moi khach con no|tung nguoi con no|tug nguoi|tug ngui|"
            r"tung nhan vien|tung khach)\b",
            fq,
        )
        or (
            re.search(r"\bbang\b", fq)
            and not re.search(r"\b(thanh toan|tra|ban|mua|sua)\s+bang\b", fq)
            and re.search(r"\b(cot|dong|liet ke|thong ke|chi tiet|xep|hoa hong)\b", fq)
        )
    ):
        return "table"

    is_pct_q = bool(
        re.search(r"\b(phan tram|ty le|ti le|ty trong|ti trong)\b", fq)
        or re.search(r"(?:^|\s|bao nhieu|nhieu|may|kem|it|tang|giam|chiem|dat)\s*%", fq)
        or re.search(r"%\s*(?:\?|$|don\b|khach\b|doanh thu\b)", fq)
    )

    month_toks = re.findall(r"\b(?:t|thang|th)\s*\d{1,2}/\d{2,4}\b", fq)

    # 2. List: explicit listing, top-N, or multi-target comma/sequential queries
    if (
        (
            not is_pct_q
            and re.search(
                r"\b(nhung mon|nhung mat hang|nhung san pham|"
                r"nhung khach|nhung ngay|nhung thang|nhung thuoc|nhung loai|nhung xe|nhung kenh)\b",
                fq,
            )
        )
        or re.search(r"\b(liet ke|danh sach|ke ten|ke giup)\b", fq)
        or re.search(r"\btop\s*\d+\b", fq)
        or re.search(
            r"\b(?:[2-9]|1\d|hai|ba|bon|nam)\s+"
            r"(?:mon|mat hang|san pham|sp|dong may|dong xe|xe|khach|khach hang|"
            r"nhan vien|nv|tho|nha cung cap|ncc|thuoc|loai|kenh)\b"
            r"(?!\s*(?:gan nhat|qua|truoc|toi|vua qua))"
            r"[^?]{0,60}?\b(?:(?:cao|nhieu|chay|lon|it|thap|loi|hot|dat|ban)\s+(?:\w+\s+){0,2}?nhat|hang dau|dau tien)\b",
            fq,
        )
        or re.search(r"\bmay\b[^?]{0,30}\bchan\b[^?]{0,20}\ble\b", fq)
        or re.search(r"\bbao nhieu\b[^?]{0,80}\b(?:chan|nguyen)\b[^?]{0,40}\ble\b", fq)
        or re.search(
            r"\b(?:tung thang|lan luot|lan luwowtj|thu tu do|dung thu tu|tung ben|"
            r"tra loi hai so|hai so)\b",
            fq,
        )
        or (
            re.search(r"\bmoi thang\b(?!\s*(?:nay|truoc|sau|qua|toi|vua|ngoai))", fq)
            and not re.search(r"mới\s+tháng", (question or "").lower())
        )
        or _AGING_SPLIT_RE.search(fq)
        or re.search(r"\b(?:moi ben|moi nhom|moi loai|moi kenh)\s*(?:bao nhieu|bnhieu|bnhiu|nhieu|tien)\b", fq)
        or (not is_pct_q and len(re.findall(r"\bdoanh thu\b", fq)) >= 2 and not re.search(r"\btong doanh thu\b", fq))
        or (
            not is_pct_q
            and len(month_toks) >= 3
            and not re.search(r"\b(hon|cao nhat|thap nhat|tang|giam|lien tuc|tong|tb|trung binh|so voi)\b", fq)
        )
        or re.search(r"\b(?:bao nhieu|bnhieu|bnhiu|nhieu)\b[^?]{0,40}(?:,|\bva\b)[^?]{0,40}\b(?:bao nhieu|bnhieu|bnhiu|nhieu)\b", fq)
        or (
            not is_pct_q
            and len(
                re.findall(
                    r"\b(?:bao nhieu|bnhieu|bnhiu|co may|tong may|"
                    r"may\s+(?:don|cai|chiec|ly|coc|lon|bich|goi|hop|chai|thung|cuon|xe|m|m3|kg|ngay|thang|khach|mon|lan|luot|nuot))\b",
                    fq,
                )
            ) >= 2
            and ("," in (question or "") or re.search(r"\b(voi|va)\b", fq))
            and re.search(r"\b(doanh thu|so don|tien|don|no)\b", fq)
        )
    ):
        return "list"

    # 3. Percent (ignore percentages embedded in product concentrations like "0,1%" or "5%")
    if is_pct_q:
        return "percent"

    # 4. Boolean
    if (
        re.search(
            r"\b(co phai|dung khong|dung vay khong|co tang|co giam|tang hay khong|giam hay khong|"
            r"tang lien tuc|giam lien tuc|luon cao hon|luon thap hon|co[^?]{0,30}luon hon|deu cao hon|"
            r"nhieu hon khong|it hon khong|cao hon khong|thap hon khong|"
            r"cao hon[^?]{0,20}(?:ha|hong|khong)|"
            r"dat khong|vuot khong|co dat|co vuot|co lon hon|co nho hon|phai khong|"
            r"dung\s+[^?]{1,40}\s+duoc\s+khong)\b",
            fq,
        )
        and not re.search(r"\b(bao nhieu|bnhieu|bnhiu|nao|ai|liet ke)\b", fq)
        and not re.search(r"\bmay\s+(?:don|cai|chiec|ly|coc|lon|bich|goi|hop|chai|thung|cuon|xe|ngay|thang|khach|mon|lan|luot|gio)\b", fq)
    ):
        return "boolean"
    if (
        re.search(r"\bco\b[^?]{1,60}\b(?:khong|hong|ha)\s*\??$", fq)
        and not re.search(
            r"\b(bao nhieu|bnhieu|bnhiu|may|nao|ai|gi|o dau|khi nao|bao lau|khong tinh|khong ke|khong phai|con no)\b",
            fq,
        )
    ):
        return "boolean"

    # 5. Date
    if (
        re.search(
            r"\b(ngay\s*nao|hom\s*nao|bua\s*nao|thang\s*nao|ngay\s*may|ngay dat.*nhat|"
            r"ngay co.*nhat|han gan nhat|ngay het han|het han som nhat|co han dung ngay\s*nao)\b",
            fq,
        )
        and not re.search(r"\b(bao nhieu ngay|may ngay|bao nhieu thang|may thang)\b", fq)
    ):
        return "date"

    # 6. String (entity / name; note "may gio" / "gio nao" stays number per Rulebook §3)
    if (
        re.search(
            r"\b(ai la|la ai|ai ban|ai mua|ai sua|ai no|ai trung thanh|ai\s+[^?]{1,45}\bnhat|"
            r"khach nao|khach hang nao|khach mo|"
            r"nhan vien nao|nv nao|tho nao|nha cung cap nao|ncc nao|"
            r"mat hang nao|mon nao|sp nao|san pham nao|hang nao|hang sua nao|"
            r"loai nao|dong xe nao|dong xe mo|dong may nao|dong may mo|hoat chat nao|"
            r"kenh nao|phuong thuc nao|mat hang mo|mon mo|hang mo|xe mo|loai mo|nhom mo|kenh mo|"
            r"mat hang chi|mon chi|san pham chi|sp chi|hang chi|loai chi|kenh chi|xe chi|thuoc chi|la chi|"
            r"mat hang gi|hang gi|san pham gi|sp gi|dong xe gi|dong may gi|mon gi|ten gi|xe nao|la gi)\b",
            fq,
        )
        or (
            re.search(r"\b(sp|san pham|mat hang|mon|khach|khach hang|nhan vien|nv|tho|nha cung cap|ncc|hang|thuoc|dong may|dong xe)\b", fq)
            and re.search(r"\b(nao|mo|gi)\b", fq)
        )
    ) and not re.search(
        r"\b(bao nhieu|bnhieu|bnhiu|dem(?!\s*(?:theo|lai|ve|toi|den|cho|ra|vao))|so luong|so mat hang|so mon|khong\s+\w+(?:\s+\w+){0,3}\s+lan nao|"
        r"may\s+(?:gio|khach|don|mon|mat hang|san pham|sp|ngay|thang|lan|luot|chiec|cai|ly|coc|hop|chai|vien)|"
        r"co may|tong may|gio nao|top\s*\d+|liet ke|danh sach)\b",
        fq,
    ):
        return "string"

    return "number"


def extract_requested_top_n(question: str, fq: str | None = None) -> int | None:
    """Extract requested list length N for top-N or fixed-tuple list questions."""
    fq = nq(question) if fq is None else nq(fq)

    # 3-month list or 3 aging bucket pattern (check BEFORE 2-item sequential patterns)
    if re.search(r"\b3\s*thang\b", fq) and re.search(r"\b(tung thang|moi thang|lan luot|lan luwowtj)\b", fq):
        return 3
    month_toks = re.findall(r"\b(?:t|thang|th)\s*\d{1,2}/\d{2,4}\b", fq)
    if (
        len(month_toks) >= 3
        and not re.search(r"\b(hon|cao nhat|thap nhat|tang|giam|lien tuc|tong|tb|trung binh|so voi)\b", fq)
    ):
        return len(month_toks)
    if _AGING_SPLIT_RE.search(fq):
        return 3

    # Multi-target 2-item list patterns ("A bao nhieu, B bao nhieu" or pack split [chẵn, lẻ])
    if (
        re.search(r"\bmay\b[^?]{0,30}\bchan\b[^?]{0,20}\ble\b", fq)
        or re.search(r"\bbao nhieu\b[^?]{0,80}\b(?:chan|nguyen)\b[^?]{0,40}\ble\b", fq)
    ):
        return 2
    if (
        (len(re.findall(r"\bdoanh thu\b", fq)) >= 2 and not re.search(r"\btong doanh thu\b|%|phan tram", fq))
        or re.search(r"\b(?:bao nhieu|bnhieu|bnhiu|nhieu)\b[^?]{0,40}\bva\b[^?]{0,40}\b(?:bao nhieu|bnhieu|bnhiu|nhieu)\b", fq)
        or re.search(r"\b(?:tra loi hai so|hai so)\b", fq)
        or (
            re.search(r"\b(?:lan luot|lan luwowtj)\b", fq)
            and re.search(r"\bva\b", fq)
            and not re.search(r"\b(top\s*\d+|3\s*thang|tung\s+(?:thang|khach|nhom|kenh))\b", fq)
        )
        or (
            len(
                re.findall(
                    r"\b(?:bao nhieu|bnhieu|bnhiu|co may|tong may|"
                    r"may\s+(?:don|cai|chiec|ly|coc|lon|bich|goi|hop|chai|thung|cuon|xe|m|m3|kg|ngay|thang|khach|mon|lan|luot|nuot))\b",
                    fq,
                )
            ) >= 2
            and ("," in (question or "") or re.search(r"\b(con|voi|va)\b", fq))
            and re.search(r"\b(doanh thu|so don|tien|don|no)\b", fq)
        )
    ):
        return 2

    m = re.search(r"\btop\s*(\d+)\b", fq)
    if m:
        n = int(m.group(1))
        if 1 <= n <= 50:
            return n

    # "N mặt hàng/khách/... bán chạy nhất" (exclude lookback periods like "7 ngày gần nhất")
    m2 = re.search(
        r"\b(\d+|hai|ba|bon|nam)\s+"
        r"(?:mon|mat hang|san pham|sp|dong may|dong xe|xe|khach|khach hang|"
        r"nhan vien|nv|tho|nha cung cap|ncc|thuoc|loai|kenh)\b"
        r"(?!\s*(?:gan nhat|qua|truoc|toi|vua qua))"
        r"[^?]{0,60}?\b(?:(?:cao|nhieu|chay|lon|it|thap|loi|hot|dat|ban)\s+(?:\w+\s+){0,2}?nhat|hang dau|dau tien)\b",
        fq,
    )
    if m2:
        tok = m2.group(1)
        n = int(tok) if tok.isdigit() else _VN_NUM_WORDS.get(tok, 0)
        if 1 <= n <= 50:
            return n

    return None


def _is_integer_count_query(fq: str) -> bool:
    if re.search(r"\b(trung binh|binh quan)\b", fq):
        return False
    return bool(
        re.search(
            r"\b(bao nhieu|may|so|tong so|dem)\s+"
            r"(?:don|don hang|hoa don|bill|lan|luot|luot xe|phieu|khach|khach hang|"
            r"nhan vien|tho|mat hang|san pham|sp|mon|ngay|thang|lo|dot|chiec|cai|"
            r"ly|coc|lon|hop|goi|chai|bich|thung|cay|vien|bo|suat|phan)\b",
            fq,
        )
    )


def _is_delta_or_diff_query(fq: str) -> bool:
    return bool(
        re.search(
            r"\b(chenh|chenh lech|nhieu hon|it hon|cao hon|thap hon|hon kem|hieu|"
            r"nhieu hay it|it hay nhieu|cao hay thap|thap hay cao|"
            r"(?:nhieu|it|cao|thap|lon|nho)\s+(?:hay\s+(?:it|nhieu|cao|thap|lon|nho)\s+)?(?:\w+\s+){0,2}?hon|"
            r"nhap tru ban|nhap tru so ban|tru so ban|tang giam|tang hay giam|thay doi|so voi|tru ban|lai|lo)\b",
            fq,
        )
    )


def _is_growth_or_change_pct(fq: str) -> bool:
    return bool(
        re.search(
            r"\b(tang|giam|tang truong|thay doi|chenh|len xuong|len hay xuong|so voi|"
            r"nhieu hon|it hon|cao hon|thap hon|hon hay kem|hon kem|sut|doi gia|len gia|tang gia|"
            r"nhieu hay it|it hay nhieu|cao hay thap|thap hay cao|lon hay nho|"
            r"(?:nhieu|it|cao|thap|lon|nho)\s+(?:hay\s+(?:it|nhieu|cao|thap|lon|nho)\s+)?(?:\w+\s+){0,2}?hon|"
            r"len\s+\d|xuong\s+\d)\b",
            fq,
        )
    )


def _is_zero_legitimate_query(fq: str, metric: str = "") -> bool:
    if metric in (
        "CANCEL_COUNT", "RETURN_COUNT", "OUT_OF_STOCK_COUNT", "UNSOLD_ITEMS",
        "DEBT_OVER_N_DAYS", "INSTALLMENT_OVERDUE_COUNT", "INSTALLMENT_OVERDUE_AMT",
        "INSTALLMENT_DUE_PERIOD_COUNT", "DEBT_DUE_COUNT", "EXPIRING_LOTS_COUNT",
        "EXPIRING_ITEMS_COUNT", "EXPIRING_LOTS_VALUE", "DAYS_ABOVE", "ORDERS_ABOVE",
        "ITEMS_ABOVE", "NEW_MEMBER_COUNT", "GARAGE_REPEAT_VEHICLES",
        "PHONE_WARRANTY_SOLD_RETURNED", "IMPORT_MINUS_SOLD", "NET_PROFIT", "GROSS_PROFIT",
    ):
        return True
    return bool(
        re.search(
            r"\b(huy|bi huy|tra hang|het hang|qua han|e am|khong ban duoc|"
            r"chenh|hieu|nhap tru ban|nhap tru so ban|tro len|tu\s+\d|qua\s+\d|tren\s+\d|duoi\s+\d|"
            r"het han|no qua han|moi dang ky|thanh vien moi|khong co)\b",
            fq,
        )
    )


def semantic_post_check(
    question: str,
    fq: str,
    pred_type: str,
    pred_val: Any,
    expected_typ: str | None = None,
    source: str = "engine",
    metric: str = "",
    confidence: float = 1.0,
    min_confidence: float = 0.60,
    sql_str: str = "",
    db_path: Path | str | None = None,
    verified_max_unique: int | None = None,
) -> tuple[bool, float, str]:
    """Strict semantic & format post-checks before emitting ANY Engine or Qwen prediction."""
    fq_norm = nq(fq or question)
    if pred_type == "abstain":
        return False, 0.0, "abstain"

    if pred_type == "unanswerable":
        reason = str(pred_val or "").strip() if isinstance(pred_val, str) else ""
        if not reason and source != "engine":
            return False, 0.0, "empty_unanswerable_reason"
        if confidence < min_confidence:
            return False, confidence, f"low_confidence:{confidence:.2f}"
        return True, confidence, "ok_unanswerable"

    if pred_val is None:
        return False, 0.0, "null_value"

    exp = expected_typ or infer_expected_answer_type(question, fq_norm)

    # 1. Expected answer type vs emitted type check
    # Filter queries ("hàng nào hết hạn / không bán được / còn tồn kho...") can legitimately yield a list of matching items
    allow_filter_list = (
        exp == "string"
        and pred_type == "list"
        and bool(re.search(r"\b(het han|e am|khong ban duoc|ton kho|chua thanh toan|qua han|nhung)\b", fq_norm))
        and not re.search(r"\b(nhat|cao nhat|thap nhat|nhieu nhat|it nhat)\b", fq_norm)
    )
    type_ok = (pred_type == exp) or allow_filter_list
    if not type_ok:
        return False, 0.0, f"type_mismatch:expected={exp}:got={pred_type}"

    # 2. Strict JSON value type & Rulebook §9 format check
    if pred_type == "boolean":
        if not isinstance(pred_val, bool):
            return False, 0.0, "bad_boolean_type"
    elif pred_type in ("number", "percent"):
        if isinstance(pred_val, bool) or not isinstance(pred_val, (int, float)):
            return False, 0.0, f"bad_{pred_type}_type"
        fval = float(pred_val)
        if not math.isfinite(fval):
            return False, 0.0, "non_finite_number"
        if fval in (-999.0, -9999.0):
            return False, 0.0, "sentinel_value"
    elif pred_type == "date":
        if not isinstance(pred_val, str) or not re.fullmatch(r"\d{4}-\d{2}(?:-\d{2})?", pred_val.strip()):
            return False, 0.0, "bad_date_format"
    elif pred_type == "string":
        if not isinstance(pred_val, str):
            return False, 0.0, "bad_string_type"
        sv = pred_val.strip()
        if not sv or sv.lower() in ("none", "null", "n/a", "nan", "unknown", "abstain") or len(sv) > 200:
            return False, 0.0, "empty_or_invalid_string"
    elif pred_type == "list":
        if not isinstance(pred_val, list):
            return False, 0.0, "bad_list_type"
        if len(pred_val) == 0:
            return False, 0.0, "empty_list"
        if any(x is None or (isinstance(x, str) and not x.strip()) for x in pred_val):
            return False, 0.0, "null_element_in_list"
    elif pred_type == "table":
        if not isinstance(pred_val, dict):
            return False, 0.0, "bad_table_type"
        cols = pred_val.get("columns")
        rows = pred_val.get("rows")
        if not isinstance(cols, list) or not cols or not isinstance(rows, list) or len(rows) == 0:
            return False, 0.0, "empty_or_malformed_table"
        n_cols = len(cols)
        for row in rows:
            if not isinstance(row, list) or len(row) != n_cols:
                return False, 0.0, "table_row_width_mismatch"
    else:
        return False, 0.0, f"unknown_type:{pred_type}"

    # 3. Top-N / requested list length exactness
    if pred_type == "list":
        req_n = extract_requested_top_n(question, fq_norm)
        if req_n is not None and len(pred_val) != req_n:
            if len(pred_val) > req_n:
                return False, 0.0, f"list_length_exceeds_top_n:{len(pred_val)}>{req_n}"
            # Fewer than req_n only allowed if genuinely fewer unique entities exist AND verified
            if not (verified_max_unique is not None and 0 < verified_max_unique < req_n and len(pred_val) == verified_max_unique):
                return False, 0.0, f"list_length_mismatch:{len(pred_val)}!={req_n}"

    # 4. Integer count queries: non-negative integer (>= 0)
    if pred_type == "number" and _is_integer_count_query(fq_norm) and not _is_delta_or_diff_query(fq_norm):
        fval = float(pred_val)
        if fval < 0:
            return False, 0.0, f"negative_count:{fval}"
        if abs(fval - round(fval)) > 1e-6:
            return False, 0.0, f"non_integer_count:{fval}"

    # 5. Percent bounds: [0, 100] unless growth / period-compare / change %
    if pred_type == "percent":
        fval = float(pred_val)
        if not _is_growth_or_change_pct(fq_norm) and metric not in (
            "PERIOD_COMPARE_PCT", "SHIFT_COMPARE_PCT", "PRICE_CHANGE_EFFECT",
        ):
            if fval < 0.0 or fval > 100.0:
                return False, 0.0, f"percent_out_of_bounds:{fval}"
        else:
            if abs(fval) > 10000.0:
                return False, 0.0, f"extreme_growth_percent:{fval}"

    # 6. Hour range, negative money, extreme magnitude, suspicious 0
    if pred_type == "number":
        fval = float(pred_val)
        if re.search(r"\b(gio nao|may gio|gio cao diem|dong khach nhat.*gio)\b", fq_norm):
            if fval < 0 or fval > 23 or abs(fval - round(fval)) > 1e-6:
                return False, 0.0, f"invalid_hour:{fval}"
        if fval < 0 and not _is_delta_or_diff_query(fq_norm):
            return False, 0.0, f"negative_number:{fval}"
        if abs(fval) > 1e13:
            return False, 0.0, f"extreme_magnitude:{fval}"
        if fval == 0.0:
            if source == "qwen":
                if sql_str and db_path:
                    ok_zero, z_reason = verify_zero_with_relaxed_where(db_path, sql_str, fq_norm)
                    if not ok_zero:
                        return False, 0.0, z_reason
                elif not _is_zero_legitimate_query(fq_norm, metric):
                    return False, 0.0, "suspicious_zero_qwen"
            else:
                if metric in ("REVENUE", "ORDER_COUNT", "ITEM_REVENUE", "ITEM_QTY", "AOV") and not _is_zero_legitimate_query(fq_norm, metric):
                    return False, 0.0, f"suspicious_zero_engine:{metric}"

    # 6b. Suspicious all-zero numeric list for Qwen (e.g. CASE WHEN '%xi o di%' matching nothing)
    if (
        pred_type == "list"
        and source == "qwen"
        and isinstance(pred_val, list)
        and pred_val
        and all(isinstance(x, (int, float)) and not isinstance(x, bool) and float(x) == 0.0 for x in pred_val)
        and not _is_zero_legitimate_query(fq_norm, metric)
    ):
        if sql_str and db_path:
            ok_zero, z_reason = verify_zero_with_relaxed_where(db_path, sql_str, fq_norm)
            if not ok_zero:
                return False, 0.0, f"suspicious_all_zero_list:{z_reason}"
            if re.search(r"\bCASE\s+WHEN\b", sql_str, re.I):
                try:
                    con_z = sqlite3.connect(f"file:{db_path}?mode=ro", uri=True, timeout=1.0)
                    con_z.create_function("FOLD", 1, lambda x: fold(x) if x is not None else "")
                    dates = re.findall(r"'(\d{4}-\d{2}-\d{2})'", sql_str)
                    if len(dates) >= 2:
                        n_rows = con_z.execute(
                            "SELECT COUNT(*) FROM orders WHERE date >= ? AND date <= ? "
                            "AND FOLD(COALESCE(status,'')) NOT IN ('cancel','cancelled','huy','da huy','return','returned','tra hang','hoan','tra')",
                            (min(dates), max(dates)),
                        ).fetchone()[0]
                    else:
                        n_rows = con_z.execute(
                            "SELECT COUNT(*) FROM orders WHERE FOLD(COALESCE(status,'')) NOT IN "
                            "('cancel','cancelled','huy','da huy','return','returned','tra hang','hoan','tra')"
                        ).fetchone()[0]
                    con_z.close()
                    if n_rows and n_rows > 0:
                        return False, 0.0, "suspicious_all_zero_list:case_when_matched_zero"
                except Exception:
                    pass
        else:
            return False, 0.0, "suspicious_all_zero_list"

    # 7. Confidence threshold
    if confidence < min_confidence:
        return False, confidence, f"below_confidence_threshold:{confidence:.2f}<{min_confidence:.2f}"

    return True, confidence, "ok"


# ---------------------------------------------------------------------------
# Phase C: Selective Rulebook + README Retrieval (BM25 / Keyword Matcher)
# ---------------------------------------------------------------------------

_RULEBOOK_DOMAIN_BOOSTS = [
    (re.compile(r"\b(huy|tra hang|doanh thu|so don|thanh toan|cod|nhom khach|ca sang|ca chieu)\b"), "don hang va doanh thu"),
    (re.compile(r"\b(hom nay|hom qua|tuan|thang|quy|tet|den het|gan nhat|ca sang|ca chieu|trung binh moi ngay)\b"), "thoi gian"),
    (re.compile(r"\b(ban chay|top|liet ke|xep hang|khach quen|khach sop|trung thanh|ua chuong|gio cao diem|may gio|cham chi|don vi co ban)\b"), "xep hang"),
    (re.compile(r"\b(no|cong no|tuoi no|tra no|thu no|tra gop|qua han|ky han|cod)\b"), "cong no"),
    (re.compile(r"\b(nhap|ncc|nha cung cap|ton|ton kho|gia von|lai gop|lai rong|tang gia|doi gia|e am|het hang|gia ban)\b"), "kho nhap hang gia von"),
    (re.compile(r"\b(ca phe|tra|size m|size l|topping)\b"), "ca phe"),
    (re.compile(r"\b(thuoc|ke don|hoat chat|het han|hsd|lo|gan het han)\b"), "nha thuoc"),
    (re.compile(r"\b(giao|dot giao|vat lieu|bo|quy doi)\b"), "vat lieu xay dung"),
    (re.compile(r"\b(bim|ta|sua|voucher|diem|phi ship|thanh vien)\b"), "me va be"),
    (re.compile(r"\b(sua xe|luot xe|phieu|tho|bien so|dong xe|nhot|ruot|sua dien|bao hanh)\b"), "sua xe"),
    (re.compile(r"\b(dien thoai|iphone|dong may|gb|hang|may cu|thu may|tra gop|bao hanh)\b"), "cua hang dien thoai"),
    (re.compile(r"\b(may gio|gio nao|dia chi|duong|gioi tinh|nam|nu|ly do|uy tin|ngon nhat|chat luong|ba bau|kho tinh|trung thuc)\b"), "khong tra loi duoc"),
]


@dataclass
class _Chunk:
    section: str
    title: str
    text: str
    tokens: list[str]
    folded_full: str


def _bm25_rank(chunks: list[_Chunk], query_tokens: list[str], extra_terms: set[str] | None = None) -> list[tuple[float, _Chunk]]:
    if not chunks:
        return []
    n_docs = len(chunks)
    df: Counter[str] = Counter()
    for ch in chunks:
        for t in set(ch.tokens):
            df[t] += 1
    avgdl = sum(len(c.tokens) for c in chunks) / max(n_docs, 1)
    k1, b = 1.5, 0.75
    q_counts = Counter(query_tokens)
    scored: list[tuple[float, _Chunk]] = []
    for ch in chunks:
        tf = Counter(ch.tokens)
        dl = max(len(ch.tokens), 1)
        s = 0.0
        for qt, qf in q_counts.items():
            if qt not in tf:
                continue
            n_q = df.get(qt, 0)
            idf = math.log(1.0 + (n_docs - n_q + 0.5) / (n_q + 0.5))
            f = tf[qt]
            s += idf * (f * (k1 + 1.0)) / (f + k1 * (1.0 - b + b * dl / max(avgdl, 1.0))) * (1.0 + 0.1 * (qf - 1))
        if extra_terms:
            for bt in extra_terms:
                if bt in ch.folded_full:
                    s += 2.5
        scored.append((s, ch))
    scored.sort(key=lambda x: (-x[0], x[1].section, x[1].title))
    return scored


class RulebookIndex:
    """BM25 + domain-boosted retriever over rulebook.md sections and rules."""

    def __init__(self, path: Path | str | None = None):
        self.chunks: list[_Chunk] = []
        if path and Path(path).exists():
            self._parse(Path(path).read_text(encoding="utf-8", errors="ignore"))

    def _parse(self, text: str) -> None:
        h2, h3 = "", ""
        for raw_line in text.splitlines():
            line = raw_line.strip()
            if not line:
                continue
            if line.startswith("## "):
                h2 = line[3:].strip()
                h3 = ""
                continue
            if line.startswith("### "):
                h3 = line[4:].strip()
                continue
            if line.startswith("|---") or line.startswith("| Luật |") or line.startswith("| Cách") or line.startswith("| Từ |"):
                continue
            sec = f"{h2} > {h3}".strip(" >") if h3 else h2
            if line.startswith("|"):
                cells = [c.strip().replace("**", "") for c in line.strip("|").split("|")]
                if len(cells) >= 2 and cells[0]:
                    body = f"{cells[0]}: {cells[1]}"
                    title = cells[0]
                else:
                    continue
            elif line.startswith("- ") or line.startswith("* "):
                body = line[2:].replace("**", "").strip()
                title = body[:40]
            else:
                if not h2:
                    continue
                body = line.replace("**", "").strip()
                title = h2
            f_full = fold(f"{sec} {body}")
            toks = [w for w in re.findall(r"[a-z0-9]+", f_full) if len(w) >= 2]
            if toks:
                self.chunks.append(_Chunk(section=sec, title=title, text=body, tokens=toks, folded_full=f_full))

    def retrieve(self, question: str, fq: str | None = None, top_k: int = 4, max_chars: int = 900) -> list[str]:
        if not self.chunks:
            return []
        if fq is None:
            fq = nq(question)
        q_toks = [w for w in re.findall(r"[a-z0-9]+", fq) if len(w) >= 2]
        boost_secs: set[str] = set()
        for pat, sec_kw in _RULEBOOK_DOMAIN_BOOSTS:
            if pat.search(fq):
                boost_secs.add(sec_kw)
        ranked = _bm25_rank(self.chunks, q_toks, extra_terms=boost_secs)
        out: list[str] = []
        used = 0
        for score, ch in ranked:
            if score <= 0 and len(out) >= 2:
                break
            entry = f"[{ch.section}] {ch.text}" if ch.section else ch.text
            if used + len(entry) + 1 > max_chars and out:
                continue
            out.append(entry)
            used += len(entry) + 1
            if len(out) >= top_k:
                break
        return out


def retrieve_readme_lines(
    data_root: Path | str | None,
    business_id: str,
    question: str,
    fq: str | None = None,
    top_k: int = 5,
    max_chars: int = 550,
    cache: dict[str, list[_Chunk]] | None = None,
) -> list[str]:
    """Retrieve top relevant lines/conventions from that store's README.md."""
    if not data_root or not business_id:
        return []
    if fq is None:
        fq = nq(question)

    cache_key = f"{data_root}::{business_id}"
    if cache is not None and cache_key in cache:
        chunks = cache[cache_key]
    else:
        rm_path = Path(data_root) / business_id / "README.md"
        chunks = []
        if rm_path.exists():
            sec = ""
            for raw_line in rm_path.read_text(encoding="utf-8", errors="ignore").splitlines():
                line = raw_line.strip()
                if not line or line.startswith("# "):
                    continue
                if line.startswith("## "):
                    sec = line[3:].strip()
                    continue
                clean = line.lstrip("-* ").replace("**", "").strip()
                if len(clean) < 6:
                    continue
                f_full = fold(f"{sec} {clean}")
                toks = [w for w in re.findall(r"[a-z0-9]+", f_full) if len(w) >= 2]
                if toks:
                    chunks.append(_Chunk(section=sec, title=clean[:36], text=clean, tokens=toks, folded_full=f_full))
        if cache is not None:
            cache[cache_key] = chunks

    if not chunks:
        return []

    q_toks = [w for w in re.findall(r"[a-z0-9]+", fq) if len(w) >= 2]
    extra = {"quy uoc", "du lieu co den"}
    ranked = _bm25_rank(chunks, q_toks, extra_terms=extra)

    out: list[str] = []
    seen: set[str] = set()
    used = 0
    # Always include date-coverage line first if available
    for ch in chunks:
        if "du lieu co den" in ch.folded_full:
            line = f"[{ch.section}] {ch.text}" if ch.section else ch.text
            out.append(line)
            seen.add(ch.text)
            used += len(line) + 1
            break

    for score, ch in ranked:
        if ch.text in seen:
            continue
        if score <= 0 and len(out) >= 2:
            break
        line = f"[{ch.section}] {ch.text}" if ch.section else ch.text
        if used + len(line) + 1 > max_chars and out:
            continue
        out.append(line)
        seen.add(ch.text)
        used += len(line) + 1
        if len(out) >= top_k:
            break
    return out


# ---------------------------------------------------------------------------
# Phase C: Schema Inspection (Wave 1 columns + empty/absent detection)
# ---------------------------------------------------------------------------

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

_ITEM_HINT_STOP = {
    "cua", "trong", "thang", "nam", "ngay", "bao", "nhieu", "ban", "duoc", "tong", "tien",
    "don", "hang", "khach", "tiem", "quan", "shop", "cho", "hoi", "xem", "gium", "nay",
    "truoc", "roi", "het", "la", "co", "khong", "may", "chiec", "cai", "lon", "hop",
    "vien", "goi", "chai", "ly", "phan", "tu", "den", "so", "voi", "nhap", "ton", "kho",
    "lo", "gia", "mot", "cac", "nhung", "bnhiu", "nhiu", "vao", "ra", "ve", "trung", "binh",
}


def inspect_db_schema_rich(db_path: Path | str) -> dict[str, Any]:
    """Inspect normalized SQLite DDL, empty/absent fields, categorical values, and raw_* tables."""
    con = sqlite3.connect(f"file:{db_path}?mode=ro", uri=True)
    base_lines: list[str] = []
    raw_entries: list[tuple[str, str, str]] = []
    empty_tables: list[str] = []
    empty_cols: dict[str, list[str]] = {}
    populated_cols: dict[str, set[str]] = {}
    schema_flags: dict[str, Any] = {}
    date_min: str | None = None
    date_max: str | None = None

    always_cols = {
        "orders": {"order_id", "date", "revenue", "status", "staff", "customer"},
        "lines": {"order_id", "date", "item", "qty_base", "qty_sold", "unit", "revenue", "status"},
    }
    try:
        try:
            dmin, dmax = con.execute("SELECT MIN(date), MAX(date) FROM orders WHERE date IS NOT NULL AND date != ''").fetchone()
            date_min, date_max = dmin, dmax
        except Exception:
            pass

        core_tables = (
            "orders", "lines", "extras", "customers", "customer_groups", "inventory",
            "item_categories", "unit_conversions", "price_changes", "staff_codes",
        )
        for table in core_tables:
            exists = con.execute(
                "SELECT 1 FROM sqlite_master WHERE type='table' AND name=?", (table,)
            ).fetchone()
            if not exists:
                continue
            cnt = con.execute(f'SELECT COUNT(*) FROM "{table}"').fetchone()[0]
            if table not in ("orders", "lines") and cnt == 0:
                empty_tables.append(table)
                continue
            cols = con.execute(f'PRAGMA table_info("{table}")').fetchall()
            keep_idx = []
            pop_set: set[str] = set()
            emp_list: list[str] = []
            for idx, c in enumerate(cols):
                cname = c[1]
                has_val = con.execute(
                    f'SELECT 1 FROM "{table}" WHERE "{cname}" IS NOT NULL AND "{cname}" != \'\' LIMIT 1'
                ).fetchone()
                if has_val:
                    pop_set.add(cname)
                    keep_idx.append(idx)
                elif table in always_cols and cname in always_cols[table]:
                    keep_idx.append(idx)
                else:
                    emp_list.append(cname)
            populated_cols[table] = pop_set
            if emp_list:
                empty_cols[table] = emp_list
            kept_cols = [cols[i] for i in keep_idx]
            base_lines.append(f"{table}(" + ", ".join(f"{c[1]} {c[2]}" for c in kept_cols) + f") [rows={cnt}]")
            if table not in ("orders", "lines"):
                col_select = ", ".join(f'"{cols[i][1]}"' for i in keep_idx[:8])
                rows = con.execute(f'SELECT {col_select} FROM "{table}" LIMIT 1').fetchall()
                if rows:
                    base_lines.append(f"  sample: {[tuple(str(x)[:24] if x is not None else None for x in r) for r in rows]}")

        st = con.execute("SELECT DISTINCT status FROM orders").fetchall()
        base_lines.append("  status_values: " + ", ".join(str(x[0]) for x in st))
        ocol_names = populated_cols.get("orders", set())
        for cat_col in ("channel", "payment_method", "customer_group", "shift"):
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
            if tbl_name in populated_cols and con.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name=?", (tbl_name,)).fetchone():
                vals = [
                    str(x[0]) for x in con.execute(
                        f'SELECT DISTINCT "{cat_col}" FROM "{tbl_name}" WHERE "{cat_col}" IS NOT NULL AND "{cat_col}" != \'\' LIMIT 15'
                    ).fetchall()
                ]
                if vals:
                    base_lines.append(f"  {label}: " + ", ".join(vals))

        if "unit_conversions" in populated_cols:
            urows = con.execute(
                "SELECT DISTINCT norm_unit, factor_to_base, base_unit FROM unit_conversions LIMIT 8"
            ).fetchall()
            if urows:
                base_lines.append("  unit_conversions_sample: " + ", ".join(f"{u}->{fac} {b}" for u, fac, b in urows))

        try:
            sf_row = con.execute("SELECT value FROM meta WHERE key='schema_flags'").fetchone()
            if sf_row and sf_row[0]:
                schema_flags = json.loads(sf_row[0])
                active_flags = ", ".join(f"{k}={v}" for k, v in sorted(schema_flags.items()) if k.startswith("has_"))
                if active_flags:
                    base_lines.append(f"  schema_flags: {active_flags}")
        except Exception:
            pass

        absent_notes = []
        if empty_cols.get("orders"):
            absent_notes.append("orders_empty_cols=" + ",".join(empty_cols["orders"]))
        if empty_tables:
            absent_notes.append("empty_tables=" + ",".join(empty_tables))
        if absent_notes:
            base_lines.append("  absent_in_store: " + " | ".join(absent_notes))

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
                f"{table}(" + ", ".join(cols[:20]) + f") [rows={cnt}]\n"
                f"  sample: {[tuple(str(c)[:24] for c in r[:8]) for r in rows]}"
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

    return {
        "base": "\n".join(base_lines),
        "raw": raw_entries,
        "items": item_list,
        "empty_tables": empty_tables,
        "empty_cols": empty_cols,
        "populated_cols": populated_cols,
        "schema_flags": schema_flags,
        "date_min": date_min,
        "date_max": date_max,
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


def format_schema_context(info: dict[str, Any], fq: str = "", max_chars: int = 2800) -> str:
    """Format compact DDL + question-relevant raw_* tables + matching items."""
    base = info["base"]
    matched = _matching_items_hint(info.get("items") or [], fq)
    if matched:
        base = base + "\n  matching_items_in_db: " + ", ".join(matched)
    raw_entries = info.get("raw") or []
    if not raw_entries:
        return base

    q_tokens = {w for w in re.findall(r"[a-z0-9]+", fq or "") if len(w) >= 2}
    boost_terms: set[str] = set()
    for pat, terms in _RAW_DOMAIN_HINTS:
        if fq and pat.search(fq):
            boost_terms.update(terms)

    def _score(entry: tuple[str, str, str]) -> tuple[int, str]:
        tname, col_str, _ = entry
        hay = tname.lower() + " " + col_str
        s = sum(10 for bt in boost_terms if bt in hay) + sum(2 for qt in q_tokens if qt in hay)
        return (-s, tname)

    scored = sorted((( _score(e), e) for e in raw_entries), key=lambda x: x[0])
    out = [base]
    total_len = len(base)
    for (neg_s, _), (_, _, line) in scored[:4]:
        if neg_s == 0:
            break
        if total_len + len(line) + 1 > max_chars and len(out) > 1:
            break
        out.append(line)
        total_len += len(line) + 1
    return "\n".join(out)


# ---------------------------------------------------------------------------
# Phase C: Safe SQL Execution, Relaxed-WHERE Zero Check & Post-SQL Verifier
# ---------------------------------------------------------------------------

def sanitize_sql(sql: str) -> str:
    s = (sql or "").strip()
    if "```" in s:
        s = re.sub(r"^```[a-zA-Z]*", "", s).split("```")[0].strip()
    s = s.replace("\u2018", "'").replace("\u2019", "'").replace("\u201c", '"').replace("\u201d", '"')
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


def rewrite_sql_accent_insensitive(sql: str) -> str | None:
    changed = False

    def _fold_like_pat(raw_pat: str) -> str:
        segs = [fold(seg) for seg in raw_pat.split("%")]
        return "%".join(segs).replace("'", "''")

    def _repl(m: re.Match) -> str:
        nonlocal changed
        if m.group("col"):
            col = m.group("col")
            if col.split(".")[-1].lower() in _SKIP_FOLD_COLS:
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
        if col.split(".")[-1].lower() in _SKIP_FOLD_COLS or fold(val) in _SKIP_FOLD_VALS:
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


def _coerce_sql_cell(v: Any) -> Any:
    if isinstance(v, float):
        if not math.isfinite(v):
            return None
        return int(round(v)) if abs(v - round(v)) < 1e-6 else round(v, 2)
    return v


def exec_sql_safe(
    db: Path | str,
    sql: str,
    typ: str = "number",
    timeout_s: float = 2.0,
    max_rows: int = 200,
) -> tuple[Any, list[str], list[tuple], str, str | None]:
    """Execute read-only SQLite SELECT with EXPLAIN check, progress-handler timeout, and row limit.

    Returns (formatted_value, cols, raw_rows, executed_sql, error_str).
    """
    clean_sql = sanitize_sql(sql)
    if not clean_sql or not re.match(r"^\s*(select|with)\b", clean_sql, re.I) or BAD_SQL.search(clean_sql):
        return None, [], [], clean_sql, "unsafe_or_non_select_sql"

    con = sqlite3.connect(f"file:{db}?mode=ro", uri=True, timeout=timeout_s)
    con.create_function("FOLD", 1, lambda x: fold(x) if x is not None else "")
    con.execute("PRAGMA query_only = ON")
    deadline = time.monotonic() + max(0.2, float(timeout_s))
    con.set_progress_handler(lambda: 1 if time.monotonic() > deadline else 0, 10_000)

    def _run_one(q_sql: str) -> tuple[list[str], list[tuple]]:
        con.execute("EXPLAIN QUERY PLAN " + q_sql)
        cur = con.execute(q_sql)
        cols = [d[0] for d in (cur.description or [])]
        rows = cur.fetchmany(max_rows + 1)
        return cols, rows

    used_sql = clean_sql
    try:
        cols, rows = _run_one(clean_sql)
        is_empty = (not rows) or (len(rows) == 1 and all(x is None or x == 0 or x == "" for x in rows[0]))
        if is_empty:
            repaired = rewrite_sql_accent_insensitive(clean_sql)
            if repaired:
                try:
                    cols2, rows2 = _run_one(repaired)
                    if rows2 and not (len(rows2) == 1 and all(x is None or x == "" for x in rows2[0])):
                        cols, rows = cols2, rows2
                        used_sql = repaired
                except Exception:
                    pass

        if not rows:
            return ([] if typ == "list" else None), cols, rows, used_sql, None
        if typ == "table":
            return {"columns": cols, "rows": [[_coerce_sql_cell(c) for c in r] for r in rows[:50]]}, cols, rows, used_sql, None
        if typ == "list":
            if len(cols) == 1:
                vals = [_coerce_sql_cell(r[0]) for r in rows[:max_rows] if r[0] is not None and str(r[0]).strip() != ""]
            elif len(rows) == 1:
                vals = [_coerce_sql_cell(c) for c in rows[0] if c is not None and str(c).strip() != ""]
            else:
                vals = [_coerce_sql_cell(r[0]) for r in rows[:max_rows] if r[0] is not None and str(r[0]).strip() != ""]
            return vals, cols, rows, used_sql, None

        val = rows[0][0]
        if typ == "boolean":
            if isinstance(val, (int, float)) and not isinstance(val, bool):
                if val in (0, 1):
                    return bool(val), cols, rows, used_sql, None
                return None, cols, rows, used_sql, "non_bool_numeric"
            if isinstance(val, str):
                fv = fold(val)
                if fv in ("true", "1", "co", "yes"):
                    return True, cols, rows, used_sql, None
                if fv in ("false", "0", "khong", "no"):
                    return False, cols, rows, used_sql, None
                return None, cols, rows, used_sql, "non_bool_string"
        if typ == "percent" and isinstance(val, (int, float)) and not isinstance(val, bool):
            if not math.isfinite(val):
                return None, cols, rows, used_sql, "non_finite_percent"
            return round(float(val), 2), cols, rows, used_sql, None
        return _coerce_sql_cell(val), cols, rows, used_sql, None
    except Exception as exc:
        return None, [], [], used_sql, f"{type(exc).__name__}:{exc}"
    finally:
        con.close()


_ENTITY_PRED_RE = re.compile(
    r"\bAND\s+(?:"
    r"FOLD\s*\([^)]+\)\s+LIKE\s+'[^']*'"
    r"|(?:[A-Za-z_][A-Za-z0-9_.]*\.)?(?:item|category|channel|payment_method|customer|customer_group|staff|active_ingredient|size)\s*"
    r"(?:=|LIKE|IN\s*\([^)]+\))\s*(?:'[^']*')?"
    r")",
    re.I,
)


def verify_zero_with_relaxed_where(db_path: Path | str, sql_str: str, fq: str = "") -> tuple[bool, str]:
    """Re-verify a 0 result by relaxing non-key entity WHERE predicates.

    Rejects 0 if relaxing an entity filter reveals non-zero rows (meaning the filter literal missed),
    or if the date period in WHERE has zero orders altogether (outside-range unanswerable).
    """
    clean = sanitize_sql(sql_str)
    if not clean:
        return False, "zero_bad_sql"
    con = sqlite3.connect(f"file:{db_path}?mode=ro", uri=True, timeout=2.0)
    con.create_function("FOLD", 1, lambda x: fold(x) if x is not None else "")
    con.execute("PRAGMA query_only = ON")
    con.set_progress_handler(lambda: 0, 10_000)
    try:
        # 1. Check whether the queried date bounds contain ANY orders at all
        dates = re.findall(r"date\s*(?:>=|<=|=)\s*'(\d{4}-\d{2}-\d{2})'", clean, re.I)
        if len(dates) >= 2:
            d_lo, d_hi = min(dates), max(dates)
            cnt_in_per = con.execute(
                "SELECT COUNT(*) FROM orders WHERE date >= ? AND date <= ?", (d_lo, d_hi)
            ).fetchone()[0]
            if cnt_in_per == 0:
                return False, "suspicious_zero_empty_date_range"

        # 2. Relax non-key entity predicates one by one
        matches = list(_ENTITY_PRED_RE.finditer(clean))
        if matches:
            relaxed = _ENTITY_PRED_RE.sub("", clean)
            if relaxed != clean:
                try:
                    row = con.execute(relaxed).fetchone()
                    if row and row[0] is not None and isinstance(row[0], (int, float)) and row[0] != 0:
                        if _is_zero_legitimate_query(fq):
                            # Check whether filtered entity exists at all in the queried table
                            tbl_m = re.search(r"\bFROM\s+([A-Za-z_][A-Za-z0-9_]*)\b", clean, re.I)
                            tbl = tbl_m.group(1) if tbl_m else ""
                            if tbl:
                                pred_conds = []
                                for m_p in matches:
                                    c_sql = re.sub(r"^\s*AND\s+", "", m_p.group(0), flags=re.I).strip()
                                    if c_sql:
                                        pred_conds.append(c_sql)
                                if pred_conds:
                                    all_exist = True
                                    for cond in pred_conds:
                                        cnt_ent = con.execute(f"SELECT COUNT(*) FROM {tbl} WHERE {cond}").fetchone()[0]
                                        if cnt_ent == 0:
                                            all_exist = False
                                            break
                                    if all_exist:
                                        return True, "verified_legitimate_zero_entity_exists"
                        return False, "suspicious_zero_relaxed_where_nonzero"
                except Exception:
                    pass

        if _is_zero_legitimate_query(fq):
            return True, "verified_legitimate_zero"
        return False, "suspicious_zero_unjustified"
    finally:
        con.close()


_CASE_WHEN_RE = re.compile(
    r"CASE\s+WHEN\s+.+?\s+THEN\s+(.+?)\s+ELSE\s+(.+?)\s+END",
    re.I | re.S,
)


def verify_sql_candidate(
    sql_str: str,
    question: str,
    fq: str,
    expected_typ: str,
    cols: list[str],
    raw_rows: list[tuple],
    val: Any,
    db_path: Path | str,
    schema_info: dict[str, Any] | None = None,
    asof: dt.date | None = None,
) -> tuple[bool, str]:
    """Reject common SQLite generation traps before accepting a candidate into the consensus pool."""
    clean = sanitize_sql(sql_str)
    if not clean:
        return False, "empty_or_unsafe_sql"

    # 1. Unaggregated multi-row dump when scalar expected
    if expected_typ in ("number", "percent", "date", "string", "boolean"):
        if len(raw_rows) > 1:
            return False, f"unaggregated_multi_row_scalar:rows={len(raw_rows)}"
        has_agg = bool(re.search(r"\b(SUM|COUNT|AVG|MIN|MAX|TOTAL)\s*\(", clean, re.I))
        has_limit1 = bool(re.search(r"\bLIMIT\s+1\b", clean, re.I))
        if not has_agg and not has_limit1 and expected_typ in ("number", "percent"):
            return False, "scalar_without_agg_or_limit1"

    # 2. CASE WHEN identical THEN/ELSE branches bug (e.g. THEN qty_sold ELSE qty_sold)
    for m_cw in _CASE_WHEN_RE.finditer(clean):
        then_expr = re.sub(r"\s+", " ", m_cw.group(1).strip().lower())
        else_expr = re.sub(r"\s+", " ", m_cw.group(2).strip().lower())
        if then_expr == else_expr:
            return False, "case_when_identical_branches"

    # 3. Mixed-grain orders JOIN lines revenue fan-out bug
    if re.search(r"\bJOIN\s+lines\b|\bFROM\s+orders\s*,\s*lines\b|\bJOIN\s+orders\b", clean, re.I):
        if re.search(r"\bSUM\s*\(\s*(?:o|ord|orders)\.(?:revenue|total_payable)\s*\)", clean, re.I):
            return False, "mixed_grain_orders_lines_sum"

    # 4. Period constraint check
    two_per = parse_two_periods(question, asof) if asof else None
    has_period = (bool(parse_period(fq, asof)) if asof else False) or bool(two_per)
    is_asof_cumulative = bool(re.search(r"\b(den het|tinh den|ton kho|con no|cong no|tuoi no)\b", fq))
    if has_period and not is_asof_cumulative:
        if not re.search(r"\b(date|ngay)\b", clean, re.I):
            return False, "missing_date_filter"
    if two_per and not is_asof_cumulative:
        (s1, _e1, _), (s2, e2, _) = two_per
        if (s1 - e2).days > 1:
            # Disjoint comparison windows (e.g. YoY same month) must isolate the two windows
            has_iso_bound = (e2.isoformat() in clean) or bool(re.search(rf"{re.escape(s2.isoformat()[:7])}-(?:28|29|30|31)", clean))
            has_month_op = bool(re.search(r"\b(strftime|substr|LIKE)\b", clean, re.I)) and (s2.isoformat()[:7] in clean) and (s1.isoformat()[:7] in clean)
            if not (has_iso_bound or has_month_op):
                return False, "disjoint_two_period_continuous_date_range"

    # 5. Status / cancel-rate constraints
    queries_sales_tbl = bool(re.search(r"\bFROM\s+(?:orders|lines)\b", clean, re.I))
    asks_cancel_rate = bool(re.search(r"\b(ti le|ty le|phan tram|%)\b.*\b(huy|tra|hoan)\b", fq))
    asks_cancel_only = bool(re.search(r"\bhuy\b", fq)) and not re.search(r"\b(tra|hoan)\b", fq)
    asks_cancel_or_all = bool(re.search(r"\b(huy|tra hang|don gia|gia ban|bao hanh|no|nhap|ton|tat ca trang thai|tinh ca)\b", fq))
    if queries_sales_tbl:
        if asks_cancel_rate:
            # Outer WHERE must NOT drop cancel/return rows before COUNT(*)
            if re.search(r"\bWHERE\b[^;]*\bstatus\s+NOT\s+IN\s*\([^)]*cancel", clean, re.I):
                return False, "cancel_rate_excludes_cancel_in_where"
            if asks_cancel_only and re.search(r"\bstatus\s+IN\s*\([^)]*cancel[^)]*return|\bstatus\s+IN\s*\([^)]*return[^)]*cancel", clean, re.I):
                return False, "cancel_rate_includes_return"
        elif not asks_cancel_or_all:
            if not re.search(r"\bstatus\s*(?:NOT\s+IN|<>|!=|=)\s*", clean, re.I):
                return False, "missing_status_filter"

    # 6. "bán chạy" must rank by qty_base (Rulebook §3)
    if re.search(r"\b(ban chay|ban duoc nhieu nhat|hot nhat)\b", fq):
        if re.search(r"\bSUM\s*\(\s*qty_sold\s*\)", clean, re.I) and "qty_base" not in clean.lower():
            return False, "bestseller_uses_qty_sold_instead_of_qty_base"

    # 7. Phone "dòng máy" guard: must not GROUP BY raw item without stripping GB suffix when DB has GB items
    if re.search(r"\bdong may\b", fq):
        items = (schema_info or {}).get("items") or []
        has_gb = any(re.search(r"\b\d+\s*(?:GB|TB)\b", it, re.I) for it in items)
        if has_gb and re.search(r"\bGROUP\s+BY\s+(?:l\.)?item\b", clean, re.I) and not re.search(
            r"\b(SUBSTR|INSTR|REPLACE|RTRIM|CASE)\b", clean, re.I
        ):
            return False, "dong_may_missing_gb_strip"

    # 7b. Garage "dòng xe" guard: must query orders.vehicle / orders.vehicle_model when populated
    if re.search(r"\b(dong xe|xe mo|xe nao)\b", fq) and not re.search(r"\bbien so\b", fq):
        pop_orders = (schema_info or {}).get("populated_cols", {}).get("orders") or set()
        if any(c in pop_orders for c in ("vehicle", "vehicle_model")) and not re.search(
            r"\b(vehicle|vehicle_model)\b", clean, re.I
        ):
            return False, "dong_xe_missing_vehicle_col"

    # 8. "nhóm khách" guard
    if re.search(r"\bnhom khach\b", fq) and not re.search(r"customer_group|norm_group", clean, re.I):
        return False, "missing_customer_group_col"

    # 9. "khách phải trả" vs "doanh thu" column guard
    if re.search(r"\bkhach phai tra\b", fq) and not re.search(r"total_payable|discount|thumay", clean, re.I):
        return False, "missing_total_payable_col"
    if re.search(r"\b(doanh thu|tien hang|tien ban)\b", fq) and not re.search(
        r"\b(khach phai tra|thu duoc|thuc thu|total_payable|cong no|con no)\b", fq
    ):
        if re.search(r"\btotal_payable\b", clean, re.I) and not re.search(r"\brevenue\b", clean, re.I):
            return False, "revenue_query_uses_total_payable"

    # 10. Product category "nhóm X" guard (must filter category/item, never sum whole store)
    if re.search(r"\bnhom\s+(?!khach\b|tuoi\b|\d)[a-z0-9]+", fq) and not re.search(r"\btuoi no\b", fq):
        if not re.search(r"\b(item_categories|category|danhmuc|danh_muc|nhom|loai|item\s*(?:IN|LIKE|=))\b", clean, re.I):
            return False, "missing_category_filter"

    # 11. Reason / cause filter guard ("vì gọi nhầm", "món bị lỗi", "lý do")
    if re.search(r"\b(vi sao|tai sao|ly do|goi nham|mon bi loi|giao tre)\b", fq):
        if not re.search(r"\b(note|reason|ly_do|ghi_chu|tra_hang)\b", clean, re.I):
            return False, "missing_reason_or_note_filter"

    # 12. Walk-in customer ("Khách lẻ") must not win named-customer rankings
    if expected_typ == "string" and isinstance(val, str):
        if re.search(r"\b(khach nao|khach hang nao|khach mo|ai mua|ai chi|ai dat|ai no)\b", fq):
            if fold(val) in ("khach le", "khach vang lai", "vang lai", "walk-in", "walk in"):
                return False, "walk_in_customer_returned"

    # 13. Numeric pair list queries must return numbers, not interleaved label strings
    if expected_typ == "list" and isinstance(val, list) and extract_requested_top_n(question, fq) == 2:
        if re.search(r"\b(doanh thu|so don|bao nhieu|lan luot)\b", fq) and not re.search(
            r"\b(ten|khach|mon|mat hang|san pham|ai|nao)\b", fq
        ):
            if any(isinstance(x, str) or isinstance(x, bool) for x in val):
                return False, "list_expected_numbers_got_strings"

    # 14. Never accept fabricated SQL on verifiably subjective / medical / missing-schema questions
    info = schema_info if schema_info is not None else inspect_db_schema_rich(db_path)
    u_why = _detect_unanswerable_reason(fq, info, asof)
    if u_why:
        return False, f"sql_for_unanswerable_question:{u_why}"

    return True, "sql_ok"


def _detect_unanswerable_reason(
    fq: str,
    info: dict[str, Any],
    asof: dt.date | None = None,
) -> str | None:
    """Shared detector for verifiably unanswerable schema gaps, out-of-range dates, and subjective/external queries."""
    sf = info.get("schema_flags") or {}
    empty_orders = set((info.get("empty_cols") or {}).get("orders") or [])
    empty_lines = set((info.get("empty_cols") or {}).get("lines") or [])
    empty_tables = set(info.get("empty_tables") or [])
    raw_names = [e[0].lower() for e in (info.get("raw") or [])]

    # 1. Subjective / external non-data queries
    if re.search(
        r"\b(uy tin|dang tin cay|trung thuc|kho tinh|than thien|nhiet tinh|lanh nghe|"
        r"chat luong.*nhat|ngon nhat|dep nhat|ba bau|dung duoc khong|tac dung phu)\b",
        fq,
    ):
        return "verified_subjective_or_external"

    # 2. Period strictly outside DB date range
    per = parse_period(fq, asof) if asof else None
    dmin_s, dmax_s = info.get("date_min"), info.get("date_max")
    if per and dmin_s and dmax_s:
        dmin = dt.date.fromisoformat(dmin_s[:10])
        dmax = dt.date.fromisoformat(dmax_s[:10])
        if per[1] < dmin or per[0] > dmax:
            return "verified_out_of_date_range"

    # 3. Missing required column / schema flag / empty catalog table
    if re.search(r"\b(may gio|gio nao|gio cao diem|dong khach nhat[^?]{0,20}gio|dong khach)\b", fq) and re.search(r"\b(gio|may gio|gio nao)\b", fq) and "hour" in empty_orders:
        return "verified_missing_hour_column"
    if re.search(r"\b(nhom\s+(?!khach\b|tuoi\b)\w+|nhom hang|danh muc|phan loai)\b", fq) and ("item_categories" in empty_tables):
        has_raw_cat = any(any(k in rn for k in ("danhmuc", "danh_muc", "hanghoa", "san_pham")) for rn in raw_names)
        if not has_raw_cat:
            return "verified_missing_item_categories"
    if re.search(r"\b(duong|dia chi|phuong|quan)\b", fq) and sf.get("has_address") is False:
        return "verified_missing_address"
    if re.search(r"\b(gioi tinh|khach nam|khach nu)\b", fq):
        return "verified_missing_gender"
    if re.search(r"\b(ly do|vi sao|tai sao|goi nham|mon bi loi|giao tre)\b", fq) and sf.get("has_cancel_reason") is False:
        if "note" in empty_orders and ("note" in empty_lines or not empty_lines):
            return "verified_missing_cancel_reason"
    if re.search(r"\b(kenh|tai quay|qua dien thoai|zalo)\b", fq) and "channel" in empty_orders and sf.get("has_channel") is False:
        return "verified_missing_channel"
    if re.search(r"\b(nha cung cap|ncc|nhap hang|phieu nhap)\b", fq) and sf.get("has_import") is False:
        return "verified_missing_import"
    if re.search(r"\b(ton kho|lo hang|het han|han su dung)\b", fq) and sf.get("has_inventory") is False and sf.get("has_expiry") is False:
        return "verified_missing_inventory"
    if re.search(r"\b(cong no|con no|tuoi no|tra gop)\b", fq) and sf.get("has_debt") is False:
        return "verified_missing_debt"
    if re.search(r"\b(lai gop|lai rong|gia von)\b", fq) and sf.get("has_cost") is False:
        return "verified_missing_cost"

    return None


def verify_qwen_unanswerable(
    db_path: Path | str,
    question: str,
    fq: str,
    asof: dt.date,
    reason: str,
    schema_info: dict[str, Any] | None = None,
) -> tuple[bool, str]:
    """Verify Qwen's unanswerable claim against actual DB schema/date bounds/subjective cues."""
    if not reason or len(reason.strip()) < 4:
        return False, "empty_unanswerable_reason"

    info = schema_info or inspect_db_schema_rich(db_path)
    why = _detect_unanswerable_reason(fq, info, asof)
    if why:
        return True, why

    return False, "unverified_unanswerable_refusal"


# ---------------------------------------------------------------------------
# Phase C: Canonicalization, Wall-Clock Timeout, Multi-Sample Self-Consistency
# ---------------------------------------------------------------------------

def extract_json_object(text: str) -> dict[str, Any] | None:
    if not text:
        return None
    if "```" in text:
        for p in text.split("```"):
            p_clean = re.sub(r"^(?:json|sql)\b", "", p.strip(), flags=re.I).strip()
            if "{" in p_clean and "}" in p_clean:
                text = p_clean
                break
    a, b = text.find("{"), text.rfind("}")
    if a >= 0 and b > a:
        text = text[a:b + 1]
    try:
        obj = json.loads(text)
        return obj if isinstance(obj, dict) else None
    except Exception:
        return None


def canonicalize_for_vote(typ: str, val: Any) -> Any:
    if typ == "unanswerable":
        return ("unanswerable", "__UNANSWERABLE__")
    if typ == "boolean":
        return ("boolean", bool(val))
    if typ in ("number", "percent"):
        f = float(val)
        return (typ, int(round(f)) if typ == "number" and abs(f - round(f)) < 1e-6 else round(f, 2))
    if typ == "date":
        return ("date", str(val).strip())
    if typ == "string":
        return ("string", fold(str(val)))
    if typ == "list":
        return ("list", tuple(fold(x) if isinstance(x, str) else _coerce_sql_cell(x) for x in val))
    if typ == "table":
        cols = tuple(fold(c) for c in val.get("columns") or [])
        rows = tuple(sorted(tuple(fold(c) if isinstance(c, str) else _coerce_sql_cell(c) for c in r) for r in val.get("rows") or []))
        return ("table", cols, rows)
    return (typ, str(val))


class WallClockStoppingCriteria(StoppingCriteria):
    """Stop HF generation immediately if wall-clock deadline is exceeded."""

    def __init__(self, deadline: float):
        super().__init__()
        self.deadline = deadline

    def __call__(self, input_ids, scores, **kwargs) -> bool:
        return time.monotonic() >= self.deadline


def is_simple_short_circuit_query(fq: str, expected_typ: str) -> bool:
    """Stratified gate: allow 2/2 agreement short-circuit on simple scalar/date/string queries."""
    if expected_typ in ("table", "list"):
        return False
    if re.search(r"\b(so voi|chenh|tang hay giam|hieu|tra gop|qua han|nhap tru ban)\b", fq):
        return False
    return True


def build_qwen_prompt(
    q: dict[str, Any],
    fq: str,
    expected_typ: str,
    card: dict[str, Any],
    schema_info: dict[str, Any],
    rulebook_index: RulebookIndex | None = None,
    data_root: Path | str | None = None,
    readme_cache: dict[str, list[_Chunk]] | None = None,
) -> tuple[list[dict[str, str]], dict[str, Any]]:
    """Build compact prompt with DDL + Wave1 columns + BM25 rulebook + store README."""
    schema_ddl = format_schema_context(schema_info, fq=fq, max_chars=1800)
    rb_snippets = rulebook_index.retrieve(q["question"], fq=fq, top_k=2, max_chars=420) if rulebook_index else []
    rm_snippets = retrieve_readme_lines(data_root, q["business_id"], q["question"], fq=fq, top_k=3, max_chars=280, cache=readme_cache)

    asof_dt = dt.date.fromisoformat(q["as_of_date"])
    two_per = parse_two_periods(q["question"], asof_dt)
    if two_per:
        (s1, e1, l1), (s2, e2, l2) = two_per
        period_hint = f"\nKỳ: current={s1.isoformat()}..{e1.isoformat()} ({l1}), previous={s2.isoformat()}..{e2.isoformat()} ({l2})"
    else:
        one_per = parse_period(fq, asof_dt)
        period_hint = f"\nKỳ: {one_per[0].isoformat()}..{one_per[1].isoformat()} ({one_per[2]})" if one_per else ""

    items_s = ", ".join((card.get("top_items") or [])[:8])[:240]
    staff_s = ", ".join((card.get("staff") or [])[:6])[:120]
    st_s = ", ".join(card.get("statuses") or [])

    sys_parts = [
        "DataMate: QA planner over SQLite.",
        'Output ONLY JSON: {"sql": "SELECT ... | WITH ...", "type": "number|date|string|percent|boolean|list|table"} OR {"type": "unanswerable", "reason": "..."}.',
        schema_ddl,
        "Rules: exclude status IN ('cancel','return') for valid sales; cancelled='cancel' only (never 'return'); "
        "revenue queries MUST sum revenue (never total_payable); map channel/payment words (tai quay->store, dien thoai->phone, xi o di/COD->cod, vi dien tu->ewallet, chuyen khoan->transfer) to orders.*_values; "
        "customer/customer_group/channel/payment_method live on orders (JOIN orders o ON o.order_id=l.order_id if querying lines l); "
        "exclude 'Khách lẻ' when ranking named customers; FOLD(x) for Vietnamese text; money VND integer; percents 0..100 2 decimals.",
        f"date_range={card.get('date_min')}..{card.get('date_max')} statuses=[{st_s}]",
        f"items_sample=[{items_s}]",
        f"staff_sample=[{staff_s}]",
    ]
    if rb_snippets:
        sys_parts.append("Rulebook: " + " | ".join(rb_snippets))
    if rm_snippets:
        sys_parts.append("Store README: " + " | ".join(rm_snippets))

    msgs = [
        {"role": "system", "content": "\n".join(sys_parts)},
        {
            "role": "user",
            "content": (
                f"Câu hỏi: {q['question']}\n"
                f"Ngày neo (as-of): {q['as_of_date']}{period_hint}\n"
                f"Kiểu trả về: {expected_typ}"
            ),
        },
    ]
    ctx = {"rulebook_hits": len(rb_snippets), "readme_hits": len(rm_snippets), "period_hint": period_hint.strip()}
    return msgs, ctx


def run_qwen_self_consistency(
    q: dict[str, Any],
    fq: str,
    expected_typ: str,
    db_path: Path | str,
    card: dict[str, Any],
    schema_info: dict[str, Any],
    generate_fn: Callable[[list[dict[str, str]], int, float, int, float], str],
    rulebook_index: RulebookIndex | None = None,
    data_root: Path | str | None = None,
    readme_cache: dict[str, list[_Chunk]] | None = None,
    n_samples: int = 3,
    temp: float = 0.3,
    seed: int = 42,
    timeout_s: float = 45.0,
    sql_timeout_s: float = 2.0,
    consensus_min: float = 0.60,
    min_confidence: float = 0.60,
    arbiter_hook: Callable[[dict[str, Any], dict[str, Any], dict[str, Any]], dict[str, Any] | None] | None = None,
    generate_batch_fn: Callable[[list[dict[str, str]], int, float, int, float], list[str]] | None = None,
) -> dict[str, Any]:
    """Run multi-sample self-consistent Qwen SQL + post-SQL verifier + Phase B post-checks.

    generate_fn(messages, sample_idx, temperature, seed, remaining_time_s) -> raw_decoded_text
    generate_batch_fn(messages, n_return, temperature, seed, remaining_time_s) -> list[str]
    """
    t0 = time.monotonic()
    deadline = t0 + max(1.0, float(timeout_s))
    asof = dt.date.fromisoformat(q["as_of_date"])

    msgs, prompt_ctx = build_qwen_prompt(
        q=q,
        fq=fq,
        expected_typ=expected_typ,
        card=card,
        schema_info=schema_info,
        rulebook_index=rulebook_index,
        data_root=data_root,
        readme_cache=readme_cache,
    )

    candidates: list[dict[str, Any]] = []
    valid_votes: list[dict[str, Any]] = []
    rejections: list[str] = []
    short_circuited = False
    n_samples = max(1, int(n_samples))

    def _evaluate_raw_candidate(sample_idx: int, raw_text: str) -> None:
        obj = extract_json_object(raw_text)
        if not obj:
            rejections.append(f"sample_{sample_idx}:json_parse_fail")
            candidates.append({"sample": sample_idx, "ok": False, "raw": raw_text[:240], "reason": "json_parse_fail"})
            return

        if obj.get("type") == "unanswerable" and not obj.get("sql"):
            reason_txt = str(obj.get("reason") or "").strip()
            u_ok, u_reason = verify_qwen_unanswerable(db_path, q["question"], fq, asof, reason_txt, schema_info=schema_info)
            if u_ok:
                v_key = canonicalize_for_vote("unanswerable", reason_txt)
                vote_item = {
                    "sample": sample_idx,
                    "ok": True,
                    "type": "unanswerable",
                    "value": reason_txt,
                    "vote_key": v_key,
                    "sql": "",
                    "conf": 0.85,
                    "verifier": u_reason,
                }
                valid_votes.append(vote_item)
                candidates.append(vote_item)
            else:
                rejections.append(f"sample_{sample_idx}:{u_reason}")
                candidates.append({"sample": sample_idx, "ok": False, "type": "unanswerable", "reason": u_reason})
            return

        if obj.get("sql"):
            raw_typ = str(obj.get("type") or expected_typ).strip().lower()
            sql_str = str(obj["sql"])
            val, cols, raw_rows, used_sql, sql_err = exec_sql_safe(
                db_path, sql_str, typ=raw_typ, timeout_s=min(sql_timeout_s, max(0.3, deadline - time.monotonic()))
            )
            typ = raw_typ
            if expected_typ == "percent" and typ == "number" and isinstance(val, (int, float)) and not isinstance(val, bool):
                if re.search(r"\*\s*100|\bround\b|/", used_sql, re.I) and -100 <= float(val) <= 500:
                    typ = "percent"
                    val = round(float(val), 2)
            elif expected_typ == "boolean" and typ == "number" and isinstance(val, (int, float)) and not isinstance(val, bool) and val in (0, 1):
                typ = "boolean"
                val = bool(val)

            if sql_err or val is None:
                err_tag = sql_err or "sql_null_result"
                rejections.append(f"sample_{sample_idx}:{err_tag}")
                candidates.append({"sample": sample_idx, "ok": False, "sql": sanitize_sql(used_sql), "reason": err_tag})
                return

            sql_ok, sql_reason = verify_sql_candidate(
                used_sql, q["question"], fq, expected_typ, cols, raw_rows, val, db_path, schema_info=schema_info, asof=asof
            )
            if not sql_ok:
                rejections.append(f"sample_{sample_idx}:{sql_reason}")
                candidates.append({"sample": sample_idx, "ok": False, "sql": sanitize_sql(used_sql), "value": val, "reason": sql_reason})
                return

            pc_ok, pc_conf, pc_reason = semantic_post_check(
                question=q["question"],
                fq=fq,
                pred_type=typ,
                pred_val=val,
                expected_typ=expected_typ,
                source="qwen",
                confidence=1.0,
                min_confidence=min_confidence,
                sql_str=used_sql,
                db_path=db_path,
            )
            if not pc_ok:
                rejections.append(f"sample_{sample_idx}:{pc_reason}")
                candidates.append({"sample": sample_idx, "ok": False, "sql": sanitize_sql(used_sql), "value": val, "reason": pc_reason})
                return

            v_key = canonicalize_for_vote(typ, val)
            vote_item = {
                "sample": sample_idx,
                "ok": True,
                "type": typ,
                "value": val,
                "vote_key": v_key,
                "sql": sanitize_sql(used_sql),
                "conf": pc_conf,
                "verifier": "ok",
            }
            valid_votes.append(vote_item)
            candidates.append(vote_item)
            return

        rejections.append(f"sample_{sample_idx}:missing_sql")
        candidates.append({"sample": sample_idx, "ok": False, "reason": "missing_sql"})

    def _run_sequential(start_idx: int, end_idx: int) -> None:
        nonlocal short_circuited
        for idx in range(start_idx, end_idx):
            rem = deadline - time.monotonic()
            if rem < 1.5:
                rejections.append(f"sample_{idx}:timeout_budget_exhausted")
                break
            s_temp = 0.0 if idx == 0 else float(temp)
            s_seed = int(seed) + idx
            try:
                raw_text = generate_fn(msgs, idx, s_temp, s_seed, rem)
            except Exception as exc:
                rejections.append(f"sample_{idx}:gen_error:{type(exc).__name__}")
                candidates.append({"sample": idx, "ok": False, "error": str(exc)})
                continue
            _evaluate_raw_candidate(idx, raw_text)
            if idx == 1 and n_samples >= 3 and len(valid_votes) == 2:
                if valid_votes[0]["vote_key"] == valid_votes[1]["vote_key"] and is_simple_short_circuit_query(fq, expected_typ):
                    short_circuited = True
                    break

    # Sample 0: always deterministic greedy
    _run_sequential(0, 1)

    if n_samples > 1:
        # Stratified simple query: try 1 sample first to short-circuit at 2/2 agreement
        if len(valid_votes) == 1 and is_simple_short_circuit_query(fq, expected_typ):
            _run_sequential(1, 2)
            start_rest = 2
        else:
            start_rest = 1

        remaining_n = n_samples - start_rest
        if not short_circuited and remaining_n > 0:
            rem = deadline - time.monotonic()
            if rem < 1.5:
                rejections.append(f"sample_{start_rest}:timeout_budget_exhausted")
            elif generate_batch_fn is not None and float(temp) > 0.0 and remaining_n >= 2:
                try:
                    raw_batch = generate_batch_fn(msgs, remaining_n, float(temp), int(seed) + start_rest, rem)
                    for offset, raw_text in enumerate(raw_batch[:remaining_n]):
                        _evaluate_raw_candidate(start_rest + offset, raw_text)
                except Exception as exc:
                    rejections.append(f"batch_{start_rest}:gen_error:{type(exc).__name__}")
                    candidates.append({"sample": start_rest, "ok": False, "error": str(exc)})
            else:
                _run_sequential(start_rest, n_samples)

    # Self-consistency consensus check
    denom = n_samples if not short_circuited else 2
    rec: dict[str, Any] = {"id": q["id"], "type": "abstain"}
    accepted = False
    winning_sql = ""
    winning_output = ""
    consensus = 0.0
    confidence = 0.0
    vote_counts: dict[str, int] = {}

    if valid_votes:
        counts: Counter[Any] = Counter(v["vote_key"] for v in valid_votes)
        vote_counts = {str(k): int(c) for k, c in counts.items()}
        best_key, best_cnt = counts.most_common(1)[0]
        consensus = best_cnt / max(denom, 1)
        min_required_votes = 2 if n_samples >= 2 else 1
        if best_cnt >= min_required_votes and consensus >= consensus_min:
            winner = next(v for v in valid_votes if v["vote_key"] == best_key)
            confidence = round(min(1.0, 0.5 * consensus + 0.5 * float(winner["conf"])), 4)
            if confidence >= min_confidence:
                if winner["type"] == "unanswerable":
                    rec = {"id": q["id"], "type": "unanswerable", "reason": str(winner["value"])}
                    winning_output = str(winner["value"])[:200]
                else:
                    rec = {"id": q["id"], "type": winner["type"], "answer": winner["value"]}
                    winning_sql = winner["sql"]
                    winning_output = str(winner["value"])[:200]
                accepted = True
            else:
                rejections.append(f"consensus_low_conf:{confidence:.2f}")
        else:
            rejections.append(f"no_consensus:{best_cnt}/{denom}={consensus:.2f}")
    else:
        rejections.append("no_valid_candidates")

    # Optional arbiter hook
    arbiter_info = None
    if accepted and arbiter_hook is not None:
        try:
            arb = arbiter_hook(q, rec, {"consensus": consensus, "confidence": confidence, "sql": winning_sql, "candidates": candidates})
            arbiter_info = arb
            if isinstance(arb, dict) and arb.get("veto"):
                accepted = False
                rec = {"id": q["id"], "type": "abstain"}
                rejections.append(f"arbiter_veto:{arb.get('reason', 'vetoed')}")
                winning_sql = ""
                winning_output = ""
        except Exception as exc:
            arbiter_info = {"error": str(exc)}

    return {
        "accepted": accepted,
        "rec": rec,
        "sql": winning_sql,
        "output": winning_output,
        "consensus": round(consensus, 4),
        "confidence": round(confidence, 4),
        "short_circuited": short_circuited,
        "n_attempted": len(candidates),
        "n_valid": len(valid_votes),
        "vote_counts": vote_counts,
        "rejections": rejections,
        "candidates": [
            {k: v for k, v in c.items() if k != "vote_key"}
            for c in candidates
        ],
        "prompt_ctx": prompt_ctx,
        "arbiter": arbiter_info,
        "latency_s": round(time.monotonic() - t0, 3),
    }
