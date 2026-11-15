# -*- coding: utf-8 -*-
"""
Query Plan Executor for DataMate Semantic Engine.
Dispatches StructuredQueryPlan to corresponding metric calculators or rankers.
"""
import sqlite3
from typing import Dict, Any, Optional

from .metrics_calculator import MetricsCalculator
from .ranker import Ranker
from .comparator import Comparator
from .unanswerable_handler import UnanswerableHandler

class PlanExecutor:
    def __init__(self):
        self.calc = MetricsCalculator()
        self.ranker = Ranker(self.calc)
        self.comparator = Comparator(self.calc)
        self.unanswerable_handler = UnanswerableHandler()

    def execute(self, plan: Dict[str, Any], conn: sqlite3.Connection) -> Dict[str, Any]:
        intent = plan.get("intent")
        target_type = plan.get("target_type")
        qid = plan.get("question_id")
        metric = plan.get("metric")
        dimension = plan.get("dimension")
        tw = plan.get("time_window")
        filters = plan.get("filters")
        ranking = plan.get("ranking")
        comparison = plan.get("comparison")

        if intent == "UNANSWERABLE" or target_type == "unanswerable":
            return self.unanswerable_handler.handle_unanswerable(plan)

        if intent == "GROUP_BY_RANKING":
            ranked_list = self.ranker.execute_ranking(conn, dimension or "product", metric or "quantity_sold", tw, filters, ranking)
            return {
                "id": qid,
                "type": "list",
                "answer": ranked_list,
                "alias": []
            }

        if intent == "PERIOD_COMPARISON":
            pct = self.comparator.execute_comparison(conn, metric or "gross_revenue", tw, comparison, filters)
            return {
                "id": qid,
                "type": "percent" if target_type == "percent" else "number",
                "answer": pct,
                "alias": []
            }

        # METRIC_AGGREGATE or CUMULATIVE_STATUS
        if metric == "gross_revenue":
            val = self.calc.calculate_gross_revenue(conn, tw, filters)
            ans = int(val) if val.is_integer() else round(val, 2)
        elif metric == "order_count":
            ans = self.calc.calculate_order_count(conn, tw, filters)
        elif metric == "cancellation_rate":
            ans = self.calc.calculate_cancellation_rate(conn, tw, filters)
        elif metric == "quantity_sold":
            val = self.calc.calculate_quantity_sold(conn, tw, filters)
            ans = int(val) if val.is_integer() else round(val, 2)
        elif metric == "receivables_balance":
            val = self.calc.calculate_receivables_balance(conn, tw, filters)
            ans = int(val) if val.is_integer() else round(val, 2)
        else:
            ans = 0

        return {
            "id": qid,
            "type": target_type or "number",
            "answer": ans,
            "alias": []
        }
