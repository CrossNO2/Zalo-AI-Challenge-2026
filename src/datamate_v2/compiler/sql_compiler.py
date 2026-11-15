# -*- coding: utf-8 -*-
"""
Deterministic Query Compiler (Phase O)
Compiles StructuredQueryPlan instances into validated SQLite SQL queries.
"""
from __future__ import annotations

from typing import Tuple, List, Any, Optional
from datamate_v2.schemas.query_plan import StructuredQueryPlan, IntentEnum

ALLOWED_TABLES = {
    "slv_dev_009_orders",
    "slv_dev_001_sales",
    "slv_dev_004_sales_order_items",
    "slv_dev_002_orders_all",
    "slv_dev_005_orders_all",
    "v_gold_sales_orders",
    "v_gold_sales_order_items",
    "calendar"
}

ALLOWED_COLUMNS = {
    "store_id", "order_id", "order_date", "customer_name", "order_status",
    "total_amount", "item_value", "debt_amount", "collected_amount",
    "gross_revenue", "SUM(item_value)", "COUNT(DISTINCT order_id)",
    "date", "year", "month", "day", "is_weekend"
}


class SQLCompiler:
    def __init__(self, allowed_tables=None, allowed_columns=None):
        self.allowed_tables = allowed_tables or ALLOWED_TABLES
        self.allowed_columns = allowed_columns or ALLOWED_COLUMNS

    def compile(self, plan: StructuredQueryPlan) -> Tuple[Optional[str], List[Any]]:
        """
        Compiles plan into (sql_string, parameters).
        Returns (None, []) if plan is abstain or unanswerable.
        """
        if plan.abstain or plan.intent in (IntentEnum.ABSTAIN, IntentEnum.UNANSWERABLE):
            return None, []

        if plan.raw_sql:
            return plan.raw_sql, []

        table = plan.target_table
        if not table or table not in self.allowed_tables:
            raise ValueError(f"Table '{table}' is not in allowed canonical tables.")

        # Metric / Select expression
        select_expr = plan.metric
        if not select_expr:
            raise ValueError(f"Plan {plan.question_id} has no metric or select expression.")

        params: List[Any] = []
        where_clauses: List[str] = []

        for f in plan.filters:
            op = f.operator.upper()
            if op == "BETWEEN" and isinstance(f.value, (list, tuple)) and len(f.value) == 2:
                where_clauses.append(f"{f.field} BETWEEN ? AND ?")
                params.extend([f.value[0], f.value[1]])
            elif op == "IN" and isinstance(f.value, (list, tuple)):
                placeholders = ", ".join(["?"] * len(f.value))
                where_clauses.append(f"{f.field} IN ({placeholders})")
                params.extend(f.value)
            elif op == "NOT IN" and isinstance(f.value, (list, tuple)):
                placeholders = ", ".join(["?"] * len(f.value))
                where_clauses.append(f"{f.field} NOT IN ({placeholders})")
                params.extend(f.value)
            elif op in ("=", "!=", ">", "<", ">=", "<=", "LIKE"):
                where_clauses.append(f"{f.field} {op} ?")
                params.append(f.value)
            elif op in ("IS NULL", "IS NOT NULL"):
                where_clauses.append(f"{f.field} {op}")
            else:
                raise ValueError(f"Unsupported operator '{op}' in plan filter.")

        where_sql = (" WHERE " + " AND ".join(where_clauses)) if where_clauses else ""

        # Group by
        group_sql = ""
        if plan.dimensions:
            group_sql = " GROUP BY " + ", ".join(plan.dimensions)

        # Order by
        order_sql = ""
        if plan.sort:
            order_sql = f" ORDER BY {plan.sort.field} {plan.sort.direction}"

        # Limit
        limit_sql = ""
        if plan.limit is not None:
            limit_sql = f" LIMIT {plan.limit}"

        sql = f"SELECT {select_expr} FROM {table}{where_sql}{group_sql}{order_sql}{limit_sql}"
        return sql, params
