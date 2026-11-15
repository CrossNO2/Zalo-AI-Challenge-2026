# -*- coding: utf-8 -*-
"""
Evaluator for DataMate StructuredQueryPlan v1.0.
Executes batch validation, parses model outputs, and computes end-to-end metrics.
"""
import os
import sys
import json
from dataclasses import dataclass, field
from collections import Counter
from typing import Dict, Any, List, Optional, Tuple, Callable

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SRC_DIR = os.path.join(REPO_ROOT, "src")
if SRC_DIR not in sys.path:
    sys.path.insert(0, SRC_DIR)

from validator import PlanValidator, ValidationStatus
from eval.metrics import compute_binary_metrics, compute_filter_f1, compare_time_windows, compare_ranking

@dataclass
class DatasetEvaluationResult:
    total_samples: int = 0
    parse_success_count: int = 0
    schema_valid_count: int = 0
    context_valid_count: int = 0
    intent_match_count: int = 0
    target_type_match_count: int = 0
    time_window_match_count: int = 0
    ranking_match_count: int = 0
    
    # Filter stats
    filter_precision_sum: float = 0.0
    filter_recall_sum: float = 0.0
    filter_f1_sum: float = 0.0
    filter_eval_count: int = 0
    
    # Unanswerable detection stats (TP, FP, FN, TN)
    unans_tp: int = 0
    unans_fp: int = 0
    unans_fn: int = 0
    unans_tn: int = 0
    
    error_breakdown: Dict[str, int] = field(default_factory=Counter)

    def to_dict(self) -> Dict[str, Any]:
        n = self.total_samples
        if n == 0:
            return {"total_samples": 0}
        
        filter_p = round(self.filter_precision_sum / self.filter_eval_count, 4) if self.filter_eval_count > 0 else 1.0
        filter_r = round(self.filter_recall_sum / self.filter_eval_count, 4) if self.filter_eval_count > 0 else 1.0
        filter_f1 = round(self.filter_f1_sum / self.filter_eval_count, 4) if self.filter_eval_count > 0 else 1.0
        
        unans_metrics = compute_binary_metrics(self.unans_tp, self.unans_fp, self.unans_fn)
        
        return {
            "total_evaluated": n,
            "structural_metrics": {
                "json_parse_rate": round(self.parse_success_count / n * 100, 2),
                "schema_valid_rate": round(self.schema_valid_count / n * 100, 2),
                "context_valid_rate": round(self.context_valid_count / n * 100, 2),
            },
            "semantic_metrics": {
                "intent_accuracy": round(self.intent_match_count / n * 100, 2),
                "target_type_accuracy": round(self.target_type_match_count / n * 100, 2),
                "time_window_match_rate": round(self.time_window_match_count / n * 100, 2),
                "ranking_match_rate": round(self.ranking_match_count / n * 100, 2),
                "filter_f1": filter_f1,
                "filter_precision": filter_p,
                "filter_recall": filter_r,
            },
            "safety_metrics": {
                "unanswerable_detection": {
                    "tp": self.unans_tp,
                    "fp": self.unans_fp,
                    "fn": self.unans_fn,
                    "tn": self.unans_tn,
                    **unans_metrics
                }
            },
            "error_breakdown": dict(self.error_breakdown)
        }

class PlanEvaluator:
    def __init__(self, repo_root: Optional[str] = None):
        self.validator = PlanValidator(repo_root=repo_root or REPO_ROOT)

    def evaluate_sample(self, raw_pred: str, gt_plan: Dict[str, Any], stats: DatasetEvaluationResult):
        stats.total_samples += 1
        
        # 1. Parse check
        try:
            if isinstance(raw_pred, dict):
                pred_plan = raw_pred
            else:
                pred_plan = json.loads(raw_pred)
            stats.parse_success_count += 1
        except Exception:
            stats.error_breakdown["PARSE_ERROR"] += 1
            if gt_plan.get("intent") == "UNANSWERABLE":
                stats.unans_fn += 1
            return

        # 2. Schema check (Tier 1)
        val_res = self.validator.validate(pred_plan)
        if val_res.status == ValidationStatus.INVALID_SCHEMA:
            stats.error_breakdown["SCHEMA_ERROR"] += 1
            return
        stats.schema_valid_count += 1

        # 3. Context check (Tier 2)
        if val_res.status == ValidationStatus.INVALID_CONTEXT:
            stats.error_breakdown["CONTEXT_ERROR"] += 1
            return
        stats.context_valid_count += 1

        # 4. Semantic comparison
        # Intent
        gt_intent = gt_plan.get("intent")
        pred_intent = pred_plan.get("intent")
        if pred_intent == gt_intent:
            stats.intent_match_count += 1
        else:
            stats.error_breakdown["INTENT_MISMATCH"] += 1

        # Target Type
        if pred_plan.get("target_type") == gt_plan.get("target_type"):
            stats.target_type_match_count += 1
        else:
            stats.error_breakdown["TARGET_TYPE_MISMATCH"] += 1

        # Time Window
        if compare_time_windows(pred_plan.get("time_window"), gt_plan.get("time_window")):
            stats.time_window_match_count += 1
        else:
            stats.error_breakdown["TIME_WINDOW_MISMATCH"] += 1

        # Ranking
        if compare_ranking(pred_plan.get("ranking"), gt_plan.get("ranking")):
            stats.ranking_match_count += 1
        else:
            stats.error_breakdown["RANKING_MISMATCH"] += 1

        # Filters
        f_scores = compute_filter_f1(pred_plan.get("filters"), gt_plan.get("filters"))
        stats.filter_precision_sum += f_scores["precision"]
        stats.filter_recall_sum += f_scores["recall"]
        stats.filter_f1_sum += f_scores["f1"]
        stats.filter_eval_count += 1

        # Unanswerable detection
        gt_is_unans = (gt_intent == "UNANSWERABLE" or gt_plan.get("target_type") == "unanswerable")
        pred_is_unans = (pred_intent == "UNANSWERABLE" or pred_plan.get("target_type") == "unanswerable")
        if gt_is_unans and pred_is_unans:
            stats.unans_tp += 1
        elif not gt_is_unans and pred_is_unans:
            stats.unans_fp += 1
        elif gt_is_unans and not pred_is_unans:
            stats.unans_fn += 1
        else:
            stats.unans_tn += 1

    def evaluate_batch(self, pairs: List[Tuple[Any, Dict[str, Any]]]) -> DatasetEvaluationResult:
        stats = DatasetEvaluationResult()
        for raw_pred, gt_plan in pairs:
            self.evaluate_sample(raw_pred, gt_plan, stats)
        return stats
