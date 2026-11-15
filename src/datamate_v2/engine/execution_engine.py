# -*- coding: utf-8 -*-
"""
Deterministic Semantic Execution Engine (Phase P)
Executes compiled SQL against canonical_v2.db and formats output.
"""
from __future__ import annotations

import sqlite3
from pathlib import Path
from typing import Dict, Any, Optional, Tuple, List
from datamate_v2.schemas.query_plan import StructuredQueryPlan, QueryTypeEnum, IntentEnum
from datamate_v2.compiler.sql_compiler import SQLCompiler


class ExecutionEngine:
    def __init__(self, db_path: Path):
        self.db_path = Path(db_path)
        if not self.db_path.exists():
            raise FileNotFoundError(f"Canonical database not found at {self.db_path}")
        self.compiler = SQLCompiler()

    def get_connection(self) -> sqlite3.Connection:
        # Open in URI read-only mode to guarantee immutability
        uri = f"file:{self.db_path.as_posix()}?mode=ro"
        conn = sqlite3.connect(uri, uri=True)
        conn.row_factory = sqlite3.Row
        return conn

    def execute_plan(self, plan: StructuredQueryPlan) -> Dict[str, Any]:
        """
        Executes StructuredQueryPlan and returns standard submission record format.
        """
        qid = plan.question_id

        # 1. Direct Abstain
        if plan.abstain or plan.query_type == QueryTypeEnum.ABSTAIN:
            return {"id": qid, "type": "abstain"}

        # 2. Direct Unanswerable
        if plan.query_type == QueryTypeEnum.UNANSWERABLE:
            return {"id": qid, "type": "unanswerable"}

        # 3. Compile SQL
        try:
            sql, params = self.compiler.compile(plan)
        except Exception as e:
            # Defensive fallback
            return {"id": qid, "type": "abstain"}

        if not sql:
            return {"id": qid, "type": "abstain"}

        # 4. Execute on Canonical Database
        try:
            with self.get_connection() as conn:
                cur = conn.cursor()
                cur.execute(sql, params)
                row = cur.fetchone()

                if row is None:
                    return {"id": qid, "type": "abstain"}

                raw_val = row[0]

                if raw_val is None:
                    return {"id": qid, "type": "abstain"}

                # Format by QueryType
                if plan.query_type == QueryTypeEnum.NUMBER:
                    if isinstance(raw_val, float) and raw_val.is_integer():
                        val = int(raw_val)
                    elif isinstance(raw_val, (int, float)):
                        val = raw_val
                    else:
                        val = float(raw_val)
                        if val.is_integer():
                            val = int(val)
                    return {"id": qid, "type": "number", "answer": val}

                elif plan.query_type == QueryTypeEnum.DATE:
                    return {"id": qid, "type": "date", "answer": str(raw_val)}

                elif plan.query_type == QueryTypeEnum.PERCENTAGE:
                    return {"id": qid, "type": "percent", "answer": float(raw_val)}

                elif plan.query_type == QueryTypeEnum.STRING:
                    return {"id": qid, "type": "string", "answer": str(raw_val)}

                else:
                    return {"id": qid, "type": "abstain"}

        except Exception as e:
            # On any database error, defensively abstain
            return {"id": qid, "type": "abstain"}
