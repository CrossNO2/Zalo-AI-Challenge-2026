# -*- coding: utf-8 -*-
"""
StructuredQueryPlan Contract & Schema Definition (Draft 2020-12 Compatible)
DataMate V2.0 Architecture.
"""
from __future__ import annotations

import json
from enum import Enum
from typing import List, Dict, Any, Optional, Union
from pydantic import BaseModel, Field

STRUCTURED_QUERY_PLAN_SCHEMA_JSON = {
    "$schema": "https://json-schema.org/draft/2020-12/schema",
    "title": "StructuredQueryPlan",
    "description": "Deterministic semantic query plan representation for DataMate V2.0",
    "type": "object",
    "required": ["question_id", "store_id", "intent", "query_type", "confidence"],
    "properties": {
        "question_id": {"type": "string"},
        "store_id": {"type": "string", "enum": ["dev_001", "dev_002", "dev_003", "dev_004", "dev_005", "dev_006", "dev_007", "dev_008", "dev_009", "dev_010", "dev_011", "dev_012", "dev_013", "dev_014", "unknown"]},
        "target_table": {"type": "string"},
        "intent": {
            "type": "string",
            "enum": ["revenue_aggregate", "order_count", "customer_count", "top_k", "date_lookup", "unanswerable", "abstain", "custom"]
        },
        "query_type": {
            "type": "string",
            "enum": ["number", "date", "string", "percentage", "list", "unanswerable", "abstain"]
        },
        "metric": {"type": ["string", "null"]},
        "dimensions": {
            "type": "array",
            "items": {"type": "string"}
        },
        "filters": {
            "type": "array",
            "items": {
                "type": "object",
                "required": ["field", "operator", "value"],
                "properties": {
                    "field": {"type": "string"},
                    "operator": {"type": "string", "enum": ["=", "!=", ">", "<", ">=", "<=", "BETWEEN", "LIKE", "IN", "NOT IN", "IS NULL", "IS NOT NULL"]},
                    "value": {}
                }
            }
        },
        "sort": {
            "type": ["object", "null"],
            "properties": {
                "field": {"type": "string"},
                "direction": {"type": "string", "enum": ["ASC", "DESC"]}
            }
        },
        "limit": {"type": ["integer", "null"]},
        "confidence": {"type": "number", "minimum": 0.0, "maximum": 1.0},
        "abstain": {"type": "boolean"},
        "abstain_reason": {"type": ["string", "null"]},
        "raw_sql": {"type": ["string", "null"]}
    }
}


class IntentEnum(str, Enum):
    REVENUE = "revenue_aggregate"
    ORDER_COUNT = "order_count"
    CUSTOMER_COUNT = "customer_count"
    TOP_K = "top_k"
    DATE_LOOKUP = "date_lookup"
    UNANSWERABLE = "unanswerable"
    ABSTAIN = "abstain"
    CUSTOM = "custom"


class QueryTypeEnum(str, Enum):
    NUMBER = "number"
    DATE = "date"
    STRING = "string"
    PERCENTAGE = "percentage"
    LIST = "list"
    UNANSWERABLE = "unanswerable"
    ABSTAIN = "abstain"


class FilterCondition(BaseModel):
    field: str
    operator: str
    value: Any


class SortSpec(BaseModel):
    field: str
    direction: str = "ASC"


class StructuredQueryPlan(BaseModel):
    question_id: str
    store_id: str
    target_table: Optional[str] = None
    intent: IntentEnum
    query_type: QueryTypeEnum
    metric: Optional[str] = None
    dimensions: List[str] = Field(default_factory=list)
    filters: List[FilterCondition] = Field(default_factory=list)
    sort: Optional[SortSpec] = None
    limit: Optional[int] = None
    confidence: float = 1.0
    abstain: bool = False
    abstain_reason: Optional[str] = None
    raw_sql: Optional[str] = None

    def to_json(self) -> str:
        return self.model_dump_json(indent=2)
