# -*- coding: utf-8 -*-
"""Question-only features used by the v2 gate.

No gold, no store id, no answer value. These are inference-time features.
"""
from __future__ import annotations

import re
import unicodedata


def fold(s: str) -> str:
    s = unicodedata.normalize("NFD", str(s or "").lower())
    s = "".join(c for c in s if unicodedata.category(c) != "Mn")
    s = s.replace("đ", "d")
    return re.sub(r"\s+", " ", s).strip()


def question_features(q: str) -> dict:
    t = fold(q)
    f = {}
    f["period_day"] = int(bool(re.search(r"\bngay\b|\bhom nay\b|\bhom qua\b", t)))
    f["period_week"] = int("tuan" in t)
    f["period_month"] = int("thang" in t)
    f["period_quarter"] = int("quy" in t)
    f["period_year"] = int(bool(re.search(r"\bnam\b", t)))
    f["period_range"] = int(bool(re.search(r"tu .* den |tu .* toi |khoang", t)))
    f["period_relative"] = int(bool(re.search(
        r"thang nay|thang truoc|hom nay|hom qua|tuan nay|tuan truoc|ngay mai", t)))
    f["period_lunar"] = int(bool(re.search(r"\btet\b|am lich", t)))
    f["doanh_thu"] = int("doanh thu" in t)
    f["ban_duoc"] = int(bool(re.search(r"ban duoc|thu ve|ban dc", t)))
    f["has_item"] = int(bool(re.search(r"\bcua\b|mat hang|san pham|mon ", t)))
    f["has_staff"] = int(bool(re.search(r"nhan vien|\btho\b", t)))
    f["has_customer"] = int("khach" in t)
    f["has_category"] = int(bool(re.search(r"nhom hang|loai hang|danh muc", t)))
    f["has_channel"] = int(bool(re.search(r"kenh|cod|chuyen khoan|tien mat", t)))
    f["cancel_terms"] = int(bool(re.search(r"huy|tra hang|hoan", t)))
    f["multi_period"] = int(len(re.findall(r"thang\s*\d+|quy\s*\d+", t)) >= 2)
    return f


def store_features(card: dict) -> dict:
    st = card.get("statuses") or []
    n_orders = card.get("n_orders") or 0
    n_lines = card.get("n_lines") or 0
    return {
        "store_has_cancel": int("cancel" in st),
        "store_has_return": int("return" in st),
        "store_multi_status": int(len(st) >= 3),
        "store_detail_heavy": int(n_lines > 1.5 * max(n_orders, 1)),
        "store_small": int(n_orders < 5000),
    }


def all_features(q: str, card: dict | None = None) -> dict:
    f = question_features(q)
    if card is not None:
        f.update(store_features(card))
    return f


FEATURE_NAMES = [
    "period_day", "period_week", "period_month", "period_quarter", "period_year",
    "period_range", "period_relative", "period_lunar", "doanh_thu", "ban_duoc",
    "has_item", "has_staff", "has_customer", "has_category", "has_channel",
    "cancel_terms", "multi_period",
]
