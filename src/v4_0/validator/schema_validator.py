# ==============================================================================
# INDEPENDENT VALIDATION LAYER: SCHEMA VALIDATOR
# Package: src.v4_0.validator.schema_validator
# ==============================================================================
import re
import math
from typing import Dict, Any, Tuple

VALID_ANSWER_TYPES = {
    "number", "percent", "date", "string", "list", "boolean", "table", "abstain", "unanswerable"
}

def validate_prediction_schema(record: Dict[str, Any]) -> Tuple[bool, str]:
    """
    Validates a prediction record against the official Zalo AI Challenge schema.
    Returns (is_valid, error_message).
    """
    if not isinstance(record, dict):
        return False, "Record is not a dictionary"

    qid = record.get("id")
    if not qid or not isinstance(qid, str) or not qid.startswith("q_"):
        return False, f"Invalid or missing question ID: {qid}"

    ans_type = record.get("type")
    if ans_type not in VALID_ANSWER_TYPES:
        return False, f"Invalid answer type: {ans_type}"

    ans = record.get("answer")

    if ans_type in ["abstain", "unanswerable"]:
        if ans is not None:
            return False, f"Type {ans_type} must have answer: null, got {ans}"
        return True, "Valid"

    if ans is None:
        return False, f"Non-abstain type {ans_type} cannot have null answer"

    if ans_type == "number":
        if not isinstance(ans, (int, float)) or isinstance(ans, bool):
            return False, f"Type number must be int or float, got {type(ans)}"
        if math.isnan(ans) or math.isinf(ans):
            return False, "Number cannot be NaN or Infinite"
        return True, "Valid"

    if ans_type == "percent":
        if not isinstance(ans, (int, float)) or isinstance(ans, bool):
            return False, f"Type percent must be numeric, got {type(ans)}"
        if math.isnan(ans) or math.isinf(ans):
            return False, "Percent cannot be NaN or Infinite"
        return True, "Valid"

    if ans_type == "date":
        if not isinstance(ans, str) or not re.match(r"^\d{4}-\d{2}-\d{2}$", ans):
            return False, f"Type date must be ISO YYYY-MM-DD string, got {ans}"
        return True, "Valid"

    if ans_type == "string":
        if not isinstance(ans, str) or not ans.strip():
            return False, f"Type string must be non-empty string, got {ans}"
        return True, "Valid"

    if ans_type == "list":
        if not isinstance(ans, list) or len(ans) == 0:
            return False, f"Type list must be non-empty list, got {ans}"
        return True, "Valid"

    if ans_type == "boolean":
        if not isinstance(ans, bool):
            return False, f"Type boolean must be True or False, got {ans}"
        return True, "Valid"

    if ans_type == "table":
        if not isinstance(ans, dict) or "columns" not in ans or "rows" not in ans:
            return False, f"Type table must be dict with 'columns' and 'rows', got {ans}"
        return True, "Valid"

    return False, "Unknown schema violation"
