import os
import sys
import json
from enum import Enum
from typing import Dict, Any, List, Optional
from dataclasses import dataclass, field
from collections import Counter

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SRC_DIR = os.path.join(REPO_ROOT, "src")
if SRC_DIR not in sys.path:
    sys.path.insert(0, SRC_DIR)

from validator import PlanValidator, ValidationStatus

class ErrorCategory(str, Enum):
    PARSE_ERROR = "PARSE_ERROR"
    SCHEMA_ERROR = "SCHEMA_ERROR"
    INTENT_ERROR = "INTENT_ERROR"
    METRIC_ERROR = "METRIC_ERROR"
    DIMENSION_ERROR = "DIMENSION_ERROR"
    TIME_ERROR = "TIME_ERROR"
    FILTER_ERROR = "FILTER_ERROR"
    RANKING_ERROR = "RANKING_ERROR"
    COMPARISON_ERROR = "COMPARISON_ERROR"
    CLARIFICATION_ERROR = "CLARIFICATION_ERROR"
    UNSUPPORTED_FIELD = "UNSUPPORTED_FIELD"
    CONTEXT_ERROR = "CONTEXT_ERROR"

@dataclass
class EvaluationReport:
    total_samples: int = 0
    parse_success_count: int = 0
    schema_valid_count: int = 0
    context_valid_count: int = 0
    intent_match_count: int = 0
    metric_match_count: int = 0
    dimension_match_count: int = 0
    time_window_match_count: int = 0
    target_type_match_count: int = 0
    exact_plan_match_count: int = 0
    error_counts: Dict[str, int] = field(default_factory=Counter)

    def summary(self) -> Dict[str, Any]:
        if self.total_samples == 0:
            return {"total_samples": 0}
        n = self.total_samples
        return {
            "total_evaluated": n,
            "structural_metrics": {
                "json_parse_rate": round(self.parse_success_count / n * 100, 2),
                "schema_valid_rate": round(self.schema_valid_count / n * 100, 2),
                "context_valid_rate": round(self.context_valid_count / n * 100, 2)
            },
            "semantic_metrics": {
                "intent_accuracy": round(self.intent_match_count / n * 100, 2),
                "metric_accuracy": round(self.metric_match_count / n * 100, 2),
                "dimension_accuracy": round(self.dimension_match_count / n * 100, 2),
                "time_window_accuracy": round(self.time_window_match_count / n * 100, 2),
                "target_type_accuracy": round(self.target_type_match_count / n * 100, 2),
                "exact_plan_match_rate": round(self.exact_plan_match_count / n * 100, 2)
            },
            "error_distribution": dict(self.error_counts)
        }

class PlanEvaluator:
    """
    Evaluation Framework for DataMate Qwen3.5-9B Structured Query Plan predictions.
    Computes structural, semantic, and business safety metrics against ground truth.
    """

    def __init__(self, repo_root: Optional[str] = None):
        self.validator = PlanValidator(repo_root=repo_root or REPO_ROOT)

    def evaluate_pair(self, raw_pred: str, gt_plan: Dict[str, Any], report: EvaluationReport):
        report.total_samples += 1
        
        # 1. Structural Parse Check
        try:
            pred_plan = json.loads(raw_pred)
            report.parse_success_count += 1
        except json.JSONDecodeError:
            report.error_counts[ErrorCategory.PARSE_ERROR.value] += 1
            return

        # 2. Tier 1 Schema Check
        val_res = self.validator.validate(pred_plan)
        if val_res.status == ValidationStatus.INVALID_SCHEMA:
            report.error_counts[ErrorCategory.SCHEMA_ERROR.value] += 1
            return
        report.schema_valid_count += 1

        # 3. Tier 2 Context Check
        if val_res.status == ValidationStatus.INVALID_CONTEXT:
            report.error_counts[ErrorCategory.CONTEXT_ERROR.value] += 1
            return
        report.context_valid_count += 1

        # 4. Semantic Matching Against Ground Truth
        intent_match = pred_plan.get("intent") == gt_plan.get("intent")
        if intent_match:
            report.intent_match_count += 1
        else:
            report.error_counts[ErrorCategory.INTENT_ERROR.value] += 1

        metric_match = pred_plan.get("metric") == gt_plan.get("metric")
        if metric_match:
            report.metric_match_count += 1
        else:
            report.error_counts[ErrorCategory.METRIC_ERROR.value] += 1

        dim_match = pred_plan.get("dimension") == gt_plan.get("dimension")
        if dim_match:
            report.dimension_match_count += 1
        else:
            report.error_counts[ErrorCategory.DIMENSION_ERROR.value] += 1

        tw_pred = pred_plan.get("time_window") or {}
        tw_gt = gt_plan.get("time_window") or {}
        tw_match = (
            tw_pred.get("type") == tw_gt.get("type") and
            tw_pred.get("start_date") == tw_gt.get("start_date") and
            tw_pred.get("end_date") == tw_gt.get("end_date")
        )
        if tw_match:
            report.time_window_match_count += 1
        else:
            report.error_counts[ErrorCategory.TIME_ERROR.value] += 1

        tt_match = pred_plan.get("target_type") == gt_plan.get("target_type")
        if tt_match:
            report.target_type_match_count += 1

        # Exact Match Check
        if intent_match and metric_match and dim_match and tw_match and tt_match:
            report.exact_plan_match_count += 1

if __name__ == "__main__":
    evaluator = PlanEvaluator()
    rep = EvaluationReport()
    print("PlanEvaluator initialized successfully. Error taxonomy and metric calculators ready.")
