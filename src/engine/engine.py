# -*- coding: utf-8 -*-
"""
Deterministic Semantic Engine for DataMate.
Entry point: plan_to_result(plan: dict, db_path: Optional[str] = None) -> dict.
"""
import os
import sys
from typing import Dict, Any, Optional

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SRC_DIR = os.path.join(REPO_ROOT, "src")
if SRC_DIR not in sys.path:
    sys.path.insert(0, SRC_DIR)

from validator import PlanValidator, ValidationStatus
from .resolver import DBResolver
from .executor import PlanExecutor

class SemanticEngine:
    def __init__(self, repo_root: Optional[str] = None):
        self.repo_root = repo_root or REPO_ROOT
        self.validator = PlanValidator(repo_root=self.repo_root)
        self.resolver = DBResolver(repo_root=self.repo_root)
        self.executor = PlanExecutor()

    def plan_to_result(self, plan: Dict[str, Any], db_path: Optional[str] = None) -> Dict[str, Any]:
        # 1. Validation check
        val_res = self.validator.validate(plan)
        if not val_res.is_valid:
            return {
                "id": plan.get("question_id"),
                "status": "VALIDATION_FAILED",
                "validation_status": val_res.status.value,
                "errors": (val_res.schema_errors or []) + (val_res.context_errors or []),
                "answer": None
            }

        # 2. Connection resolution
        biz_id = plan.get("business_id", "")
        conn = self.resolver.get_connection(biz_id, db_path=db_path)

        # 3. Execution
        try:
            return self.executor.execute(plan, conn)
        except Exception as e:
            return {
                "id": plan.get("question_id"),
                "status": "EXECUTION_ERROR",
                "error": str(e),
                "answer": None
            }

_default_engine = None

def plan_to_result(plan: Dict[str, Any], db_path: Optional[str] = None) -> Dict[str, Any]:
    global _default_engine
    if _default_engine is None:
        _default_engine = SemanticEngine()
    return _default_engine.plan_to_result(plan, db_path=db_path)
