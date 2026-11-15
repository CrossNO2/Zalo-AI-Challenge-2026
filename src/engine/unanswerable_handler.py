# -*- coding: utf-8 -*-
"""
Unanswerable Handler for DataMate Semantic Engine.
Provides standardized rejection responses conforming to competition format.
"""
from typing import Dict, Any, Optional

class UnanswerableHandler:
    @staticmethod
    def handle_unanswerable(plan: Dict[str, Any]) -> Dict[str, Any]:
        qid = plan.get("question_id")
        u_ctx = plan.get("unanswerable_context") or {}
        reason = u_ctx.get("reason_category") or u_ctx.get("reason") or "OUT_OF_BUSINESS_SCOPE"
        detail = u_ctx.get("detail") or "The question cannot be answered using the available store database."

        return {
            "id": qid,
            "type": "unanswerable",
            "answer": None,
            "alias": [],
            "reason": reason,
            "detail": detail
        }
