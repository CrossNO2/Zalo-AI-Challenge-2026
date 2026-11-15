# -*- coding: utf-8 -*-
"""
Period and Group Comparator for DataMate Semantic Engine.
Calculates percentage change or absolute differences between base and comparison windows.
"""
import sqlite3
from typing import Dict, Any, List, Optional
from .metrics_calculator import MetricsCalculator

class Comparator:
    def __init__(self, metrics_calculator: Optional[MetricsCalculator] = None):
        self.calc = metrics_calculator or MetricsCalculator()

    def execute_comparison(
        self,
        conn: sqlite3.Connection,
        metric: str,
        time_window: Optional[Dict[str, Any]],
        comparison_spec: Optional[Dict[str, Any]],
        filters: Optional[List[Dict[str, Any]]]
    ) -> float:
        # Determine baseline and comparison windows
        curr_val = self._compute_single(conn, metric, time_window, filters)
        
        comp_tw = (comparison_spec or {}).get("baseline_window")
        prev_val = self._compute_single(conn, metric, comp_tw, filters)

        comp_type = (comparison_spec or {}).get("comparison_type", "PERCENT_CHANGE")
        if comp_type == "PERCENT_CHANGE":
            if prev_val == 0.0:
                return 0.0
            return round(((curr_val - prev_val) / prev_val) * 100.0, 2)
        else:
            return round(curr_val - prev_val, 2)

    def _compute_single(self, conn: sqlite3.Connection, metric: str, tw: Optional[Dict[str, Any]], filters: Optional[List[Dict[str, Any]]]) -> float:
        if metric == "gross_revenue":
            return self.calc.calculate_gross_revenue(conn, tw, filters)
        elif metric == "order_count":
            return float(self.calc.calculate_order_count(conn, tw, filters))
        elif metric == "cancellation_rate":
            return self.calc.calculate_cancellation_rate(conn, tw, filters)
        elif metric == "quantity_sold":
            return self.calc.calculate_quantity_sold(conn, tw, filters)
        elif metric == "receivables_balance":
            return self.calc.calculate_receivables_balance(conn, tw, filters)
        return 0.0
