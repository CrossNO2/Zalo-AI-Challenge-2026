"""Item identity: name variants, quantity units, and item-vs-group guards.

Three separate concerns:
  1. text identity  — fold/case/spacing/accent variants
  2. unit identity  — base vs transaction unit (never guessed)
  3. category guard — a group question must not be matched to one item
"""
from __future__ import annotations

import re
import unicodedata
from collections import defaultdict

from .text import fold, nq

GROUP_WORDS = re.compile(
    r"\bnhom\b|\bloai\b|\bhoat chat\b|\bdanh muc\b|\bthuoc ke don\b|\bke don\b"
    r"|\bnhom hang\b|\bnganh hang\b")


_UNIT_SPACE_RE = re.compile(r"(\d)\s+(mg|g|kg|ml|l|mcg|ui|iu|mm|cm|m|gb|tb|mb|oz)\b", re.I)


def norm_unit_space(s: str) -> str:
    """Collapse whitespace between digits and measurement units (e.g. '250 ml' -> '250ml')."""
    return _UNIT_SPACE_RE.sub(r"\1\2", str(s or ""))


def canonical_key(name: str) -> str:
    """Case/space/unit-gap variants merge; missing tone marks do NOT merge.

    Rulebook §8: names are the same only when they are the same spelling; the
    coffee rule §6 makes size M/L case-insensitive but does not make a
    diacritic-stripped spelling equal. Therefore canonical_key keeps diacritics;
    only case, repeated spaces, size-parenthesis spelling and digit-unit spacing are normalised.
    """
    s = unicodedata.normalize("NFC", str(name or "").strip().lower())
    s = re.sub(r"\s+", " ", s).strip()
    s = re.sub(r"\s*\(\s*([ml])\s*\)", r" (\1)", s)
    return norm_unit_space(s)


def has_diacritics(text: str) -> bool:
    return any(unicodedata.category(ch) == "Mn" or ch in "đĐ"
               for ch in unicodedata.normalize("NFD", str(text or "")))


def fold_key(name: str) -> str:
    """Accent-insensitive key, used only for question-to-item matching."""
    return norm_unit_space(fold(name))



def group_items(lines):
    """Group lines by canonical key, keeping a display name and base quantity."""
    groups = {}
    for ln in lines:
        if not ln.item:
            continue
        key = canonical_key(ln.item)
        g = groups.setdefault(key, {"key": key, "names": defaultdict(int),
                                    "qty": 0.0, "revenue": 0.0})
        g["names"][ln.item] += 1
        g["qty"] += ln.qty if ln.qty is not None else (ln.qty_sold or 0.0)
        g["revenue"] += ln.money or 0.0
    for g in groups.values():
        g["display"] = sorted(g["names"].items(), key=lambda kv: (-kv[1], kv[0]))[0][0]
    return groups


def is_group_question(fq: str) -> bool:
    return bool(GROUP_WORDS.search(fold(fq)))


def has_group_catalog(lines) -> bool:
    """A real category column is not present in the normalized model yet."""
    return False


def unit_is_base(line) -> bool:
    """Normalized lines store qty in base units; qty_sold is the transaction unit."""
    return line.qty is not None
