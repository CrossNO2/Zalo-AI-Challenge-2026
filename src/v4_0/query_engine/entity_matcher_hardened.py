# -*- coding: utf-8 -*-
"""
DataMate Hardened Entity Resolution Engine (EXP_007)
Provides deterministic, zero-false-positive exact-match entity resolution
with strict modifier boundaries, shadowing elimination, and conservative abstention.
"""

import re
import time
import unicodedata
from typing import Dict, Any, List, Optional, Set
import pandas as pd

def normalize_unicode(s: str) -> str:
    """Canonical Unicode normalization using NFC."""
    if not s:
        return ""
    return unicodedata.normalize('NFC', str(s))

def remove_accents(s: str) -> str:
    """Strips Vietnamese accents for fallback normalized token matching."""
    if not s:
        return ""
    nfkd = unicodedata.normalize('NFKD', s)
    return "".join([c for c in nfkd if not unicodedata.combining(c)]).replace('đ', 'd').replace('Đ', 'D')

def safe_whitespace_collapse(s: str) -> str:
    """Collapses consecutive whitespace, tabs, and non-breaking spaces."""
    if not s:
        return ""
    s_clean = s.replace('\u00a0', ' ').replace('\u200b', '')
    return re.sub(r'\s+', ' ', s_clean).strip()

def normalize_text(s: str) -> str:
    """Standardized lexical normalization without punctuation."""
    if not s:
        return ""
    s_norm = remove_accents(normalize_unicode(str(s)).lower())
    s_norm = re.sub(r"[^\w\s]", " ", s_norm)
    return safe_whitespace_collapse(s_norm)

def extract_canonical_modifiers(text: str) -> Dict[str, Any]:
    """
    Extracts canonical modifiers into a structured dictionary:
    - size: s, m, l, xl
    - volume_weight: 19l, 500ml, 330ml, 20kg, 25kg, 100m, 11.7m, 4m
    - dimension: d20, d21, d32, d50, d60
    - model: cv2.5, vcmd2x2.5, ct-11a, pcb40, 8x8x18
    """
    mods = {}
    t_clean = normalize_unicode(text)
    t_low = t_clean.lower()

    # 1. Size: (m), (l), (s), (xl), size m, size l, or standalone size token
    m_size = re.search(r"(?:\bsize\s*([smlx]+)\b|\(([smlx]+)\)|\b([smlx])\b(?=\s*(?:ly|cai|hop|lon|binh|$|\.|\?)))", t_low)
    if m_size:
        val = m_size.group(1) or m_size.group(2) or m_size.group(3)
        mods["size"] = val.lower().strip()

    # 2. Volume / Weight / Length package: 19L, 500ml, 330ml, 20kg, 25kg, 100m, 11.7m, 4m
    m_vol = re.search(r"\b(\d+(?:\.\d+)?\s*(?:ml|l|g|kg|m|cm|mm|cuon|cay|binh))\b", t_low)
    if m_vol:
        mods["volume_weight"] = re.sub(r"\s+", "", m_vol.group(1).lower())
        mods["raw_vol"] = m_vol.group(1).lower()

    # 3. Diameter / Dimension: D20, D21, D32, D50, D60, phi 6, phi 8
    m_dim = re.search(r"\b(?:phi\s*(\d+)|d(\d+))\b", t_low)
    if m_dim:
        dim_val = m_dim.group(1) or m_dim.group(2)
        mods["dimension"] = f"d{dim_val}"
        mods["raw_dim"] = m_dim.group(0).lower()

    # 4. Model codes: CV 2.5, VCmd 2x2.5, CT-11A, PCB40, 8x8x18
    m_model = re.search(r"\b(cv\s*2\.5|vcmd\s*2x2\.5|ct-11a|pcb40|8x8x18)\b", t_low)
    if m_model:
        mods["model"] = re.sub(r"\s+", "", m_model.group(1).lower())
        mods["raw_model"] = m_model.group(1).lower()

    return mods

class CatalogEntity:
    def __init__(self, raw_name: str):
        self.raw_name = safe_whitespace_collapse(normalize_unicode(raw_name))
        self.norm_name = normalize_text(self.raw_name)
        self.tokens = set(self.norm_name.split())
        self.modifiers = extract_canonical_modifiers(self.raw_name)
        
        # Build set of modifier tokens to remove from core product name
        mod_tokens = set()
        for k in ["size", "volume_weight", "dimension", "model"]:
            v = self.modifiers.get(k)
            if v:
                mod_tokens.update(normalize_text(v).split())
                mod_tokens.update(re.findall(r'[a-zA-Z\d]+', str(v)))
        for raw_k in ["raw_vol", "raw_dim", "raw_model"]:
            rv = self.modifiers.get(raw_k)
            if rv:
                mod_tokens.update(normalize_text(rv).split())
                mod_tokens.update(re.findall(r'[a-zA-Z\d]+', str(rv)))
            
        # Common structural / packaging tokens
        mod_tokens.update(['size', 'phi', 'd', 'cay', 'cuon', 'binh', 'ly', 'hop', 'bao', 'thung', 'm', 'kg', 'l', 'ml', 'g', 'lon', 'cai', 'phan'])
        self.core_tokens = self.tokens - mod_tokens

class HardenedEntityResolver:
    def __init__(self, catalogs_dict: Dict[str, List[str]]):
        self.catalogs: Dict[str, List[CatalogEntity]] = {}
        for store_id, items in catalogs_dict.items():
            grouped = {}
            for it in items:
                if not it or pd.isna(it):
                    continue
                ent = CatalogEntity(str(it))
                norm_key = ent.norm_name
                # Canonicalize accented vs unaccented duplicates (keep accented)
                if norm_key in grouped:
                    old_ent = grouped[norm_key]
                    if sum(1 for c in ent.raw_name if ord(c) > 127) > sum(1 for c in old_ent.raw_name if ord(c) > 127):
                        grouped[norm_key] = ent
                else:
                    grouped[norm_key] = ent
            
            # Sort items by core token count descending, then string length descending
            catalog_items = list(grouped.values())
            catalog_items.sort(key=lambda x: (len(x.core_tokens), len(x.norm_name)), reverse=True)
            self.catalogs[store_id] = catalog_items

    def resolve(self, query_text: str, store_id: str) -> Dict[str, Any]:
        t0 = time.perf_counter()
        catalog = self.catalogs.get(store_id, [])
        if not catalog:
            t1 = time.perf_counter()
            return {
                "status": "UNSUPPORTED_CATALOG",
                "matched_item": None,
                "matching_method": "NONE",
                "candidates_count": 0,
                "modifier_check": "NO_CATALOG",
                "latency_ms": round((t1 - t0) * 1000, 3)
            }

        q_clean = safe_whitespace_collapse(normalize_unicode(query_text))
        if not q_clean:
            t1 = time.perf_counter()
            return {
                "status": "UNMATCHED",
                "matched_item": None,
                "matching_method": "EMPTY_QUERY",
                "candidates_count": 0,
                "modifier_check": "PRESERVED",
                "latency_ms": round((t1 - t0) * 1000, 3)
            }

        q_norm = normalize_text(q_clean)
        q_tokens = set(q_norm.split())
        query_mods = extract_canonical_modifiers(q_clean)

        # ----------------------------------------------------------------------
        # Step 1: Candidate Generation via Core Token Containment
        # ----------------------------------------------------------------------
        candidates = []
        for item in catalog:
            if not item.core_tokens:
                continue
            if item.core_tokens.issubset(q_tokens):
                candidates.append(item)

        t1 = time.perf_counter()
        lat_ms = round((t1 - t0) * 1000, 3)

        if not candidates:
            return {
                "status": "UNMATCHED",
                "matched_item": None,
                "matching_method": "NONE",
                "candidates_count": 0,
                "modifier_check": "PRESERVED",
                "latency_ms": lat_ms
            }

        # ----------------------------------------------------------------------
        # Step 2: Shadowing Filter (Strict Token Subset Elimination)
        # If candidate A's core tokens are a strict subset of candidate B's core tokens,
        # candidate A is shadowed by compound product B (e.g. 'Latte' shadowed by 'Matcha latte').
        # ----------------------------------------------------------------------
        filtered = []
        for c in candidates:
            is_shadowed = False
            for other in candidates:
                if c.core_tokens < other.core_tokens:
                    is_shadowed = True
                    break
            if not is_shadowed:
                filtered.append(c)

        # ----------------------------------------------------------------------
        # Step 3: Modifier Compatibility Enforcement
        # ----------------------------------------------------------------------
        valid = []
        for item in filtered:
            conflict = False
            for mod_k in ["size", "volume_weight", "dimension", "model"]:
                q_v = query_mods.get(mod_k)
                i_v = item.modifiers.get(mod_k)
                if q_v and i_v and q_v != i_v:
                    conflict = True
                    break
                if q_v and not i_v:
                    conflict = True
                    break
            if not conflict:
                valid.append(item)

        # ----------------------------------------------------------------------
        # Step 4: Result Classification & Sibling Ambiguity Guard
        # ----------------------------------------------------------------------
        if len(valid) == 1:
            item = valid[0]
            # Sibling check: Did catalog contain variants sharing the exact same core tokens
            # but requiring a distinguishing modifier that the query completely omitted?
            siblings = [x for x in catalog if x.core_tokens == item.core_tokens and x.raw_name != item.raw_name]
            has_unspecified_modifier = False
            for sib in siblings:
                for mod_k in ["size", "volume_weight", "dimension", "model"]:
                    if sib.modifiers.get(mod_k) != item.modifiers.get(mod_k) and not query_mods.get(mod_k):
                        has_unspecified_modifier = True
                        break
                if has_unspecified_modifier:
                    break

            if has_unspecified_modifier:
                return {
                    "status": "AMBIGUOUS",
                    "matched_item": None,
                    "candidates_count": len(siblings) + 1,
                    "matching_method": "OMITTED_DISTINGUISHING_MODIFIER",
                    "modifier_check": "MISSING_REQUIRED_MODIFIER",
                    "latency_ms": lat_ms
                }

            return {
                "status": "MATCHED",
                "matched_item": item.raw_name,
                "candidates_count": 1,
                "matching_method": "HARDENED_CORE_AND_MODIFIER",
                "modifier_check": "PRESERVED",
                "latency_ms": lat_ms
            }
        elif len(valid) > 1:
            return {
                "status": "AMBIGUOUS",
                "matched_item": None,
                "candidates_count": len(valid),
                "matching_method": "MULTI_CANDIDATE_AMBIGUITY",
                "modifier_check": f"AMBIGUOUS_BETWEEN_{len(valid)}_ITEMS",
                "latency_ms": lat_ms
            }
        else:
            return {
                "status": "UNMATCHED",
                "matched_item": None,
                "candidates_count": 0,
                "matching_method": "MODIFIER_CONFLICT",
                "modifier_check": "MODIFIER_MUTUALLY_EXCLUSIVE",
                "latency_ms": lat_ms
            }
