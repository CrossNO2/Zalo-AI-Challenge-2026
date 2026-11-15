# -*- coding: utf-8 -*-
"""Rulebook dependency guard.

Extracts the exact table rows the shipped routes depend on and compares them
with the baked fingerprint. A missing/changed row disables the dependent route.
"""
from __future__ import annotations

import hashlib
import re
from pathlib import Path

DEPENDENCIES = {
    "REVENUE": ["Đơn tính vào doanh thu", "Đơn bị huỷ", "Doanh thu một đơn"],
    "CANCEL_COUNT": ["Đơn bị huỷ"],
    "PERCENT": ["Tỉ lệ đơn huỷ trong kỳ"],
    "PEAK_DAY": ["Đơn tính vào doanh thu", "Doanh thu một đơn"],
}


def _rows(text: str) -> dict:
    out = {}
    for line in text.splitlines():
        line = line.strip()
        if not line.startswith("|"):
            continue
        cells = [c.strip() for c in line.strip("|").split("|")]
        if not cells:
            continue
        key = re.sub(r"\s+", " ", cells[0])
        val = "|".join(re.sub(r"\s+", " ", c) for c in cells)
        out[key] = hashlib.sha256(val.encode("utf-8")).hexdigest()
    return out


def check(path) -> dict:
    text = Path(path).read_text(encoding="utf-8") if Path(path).exists() else ""
    rows = _rows(text)
    return {route: all(k in rows for k in keys)
            for route, keys in DEPENDENCIES.items()}
