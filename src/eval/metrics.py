# -*- coding: utf-8 -*-
"""
Metrics calculation module for DataMate StructuredQueryPlan evaluation.
Supports structural, semantic, and safety metric evaluation.
"""
from typing import Dict, Any, List, Optional, Tuple, Set

def compute_binary_metrics(tp: int, fp: int, fn: int) -> Dict[str, float]:
    precision = tp / (tp + fp) if (tp + fp) > 0 else (1.0 if (tp == 0 and fp == 0 and fn == 0) else 0.0)
    recall = tp / (tp + fn) if (tp + fn) > 0 else (1.0 if (tp == 0 and fp == 0 and fn == 0) else 0.0)
    f1 = 2 * precision * recall / (precision + recall) if (precision + recall) > 0 else 0.0
    return {
        "precision": round(precision, 4),
        "recall": round(recall, 4),
        "f1": round(f1, 4)
    }

def filter_to_tuples(filters: Optional[List[Dict[str, Any]]]) -> Set[Tuple]:
    if not filters:
        return set()
    res = set()
    for f in filters:
        field = f.get("field")
        op = f.get("operator")
        val = f.get("value")
        if isinstance(val, list):
            val = tuple(val)
        res.add((field, op, val))
    return res

def compute_filter_f1(pred_filters: Optional[List[Dict[str, Any]]], gt_filters: Optional[List[Dict[str, Any]]]) -> Dict[str, float]:
    p_set = filter_to_tuples(pred_filters)
    g_set = filter_to_tuples(gt_filters)
    if not p_set and not g_set:
        return {"precision": 1.0, "recall": 1.0, "f1": 1.0}
    tp = len(p_set.intersection(g_set))
    fp = len(p_set - g_set)
    fn = len(g_set - p_set)
    return compute_binary_metrics(tp, fp, fn)

def compare_time_windows(pred_tw: Optional[Dict[str, Any]], gt_tw: Optional[Dict[str, Any]]) -> bool:
    if pred_tw is None and gt_tw is None:
        return True
    if pred_tw is None or gt_tw is None:
        return False
    return (
        pred_tw.get("type") == gt_tw.get("type") and
        pred_tw.get("start_date") == gt_tw.get("start_date") and
        pred_tw.get("end_date") == gt_tw.get("end_date")
    )

def compare_ranking(pred_rk: Optional[Dict[str, Any]], gt_rk: Optional[Dict[str, Any]]) -> bool:
    if pred_rk is None and gt_rk is None:
        return True
    if pred_rk is None or gt_rk is None:
        return False
    return (
        pred_rk.get("limit") == gt_rk.get("limit") and
        pred_rk.get("criteria") == gt_rk.get("criteria")
    )
