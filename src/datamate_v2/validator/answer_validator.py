# -*- coding: utf-8 -*-
"""
Answer Validator Gatekeeper (Phase Q)
Verifies answer formats against the 12 official competition criteria.
"""
from __future__ import annotations

import math
from typing import Dict, Any, List, Tuple

VALID_TYPES = {"number", "percent", "string", "date", "boolean", "list", "table", "unanswerable", "abstain"}


class AnswerValidator:
    @staticmethod
    def validate_record(rec: Dict[str, Any]) -> Tuple[bool, str]:
        if not isinstance(rec, dict):
            return False, "Record is not a dict"

        if "id" not in rec or not rec["id"]:
            return False, "Missing 'id'"

        if "type" not in rec or not rec["type"]:
            return False, "Missing 'type'"

        t = rec["type"]
        if t not in VALID_TYPES:
            return False, f"Invalid type '{t}'"

        if t in ("abstain", "unanswerable"):
            return True, "Valid abstain/unanswerable"

        if "answer" not in rec or rec["answer"] is None:
            return False, f"Type '{t}' has null answer"

        ans = rec["answer"]

        if t in ("number", "percent"):
            if not isinstance(ans, (int, float)):
                return False, f"Type '{t}' answer must be int or float, got {type(ans)}"
            if math.isnan(ans) or math.isinf(ans):
                return False, f"Numeric answer is NaN or Inf"

        elif t in ("string", "date"):
            if not isinstance(ans, str) or not ans.strip():
                return False, f"Type '{t}' answer must be non-empty string"

        elif t == "boolean":
            if not isinstance(ans, bool):
                return False, f"Type '{t}' answer must be boolean"

        elif t == "list":
            if not isinstance(ans, list):
                return False, f"Type '{t}' answer must be list"

        elif t == "table":
            if not isinstance(ans, dict):
                return False, f"Type '{t}' answer must be dict"

        return True, "Valid"
