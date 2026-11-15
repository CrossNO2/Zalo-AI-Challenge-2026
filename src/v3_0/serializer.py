"""
DataMate V3.0 — Answer Serializer
Strictly complies with Rulebook §9 Line 150:
{"id": "...", "type": "...", "answer": ...}
NEVER emits {"value": ...}.
"""
import json
import re
from typing import Any, Dict, Optional, Union

VALID_TYPES = {"number", "percent", "date", "boolean", "string", "list", "table", "abstain"}

class SubmissionSerializer:
    @staticmethod
    def serialize_record(
        question_id: str,
        answer_type: str,
        answer: Any = None,
        reason: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Serializes and validates a single submission record.
        """
        if not question_id or not isinstance(question_id, str):
            raise ValueError(f"Invalid question_id: {question_id}")
            
        if answer_type not in VALID_TYPES:
            raise ValueError(f"Invalid answer_type: {answer_type}. Must be one of {VALID_TYPES}")
            
        if answer_type == "abstain":
            return {"id": question_id, "type": "abstain"}
            
        # For non-abstain answers, validate format per Rulebook §9
        if answer is None:
            # Cannot have None substantive answer — fallback to safe abstain
            return {"id": question_id, "type": "abstain"}
            
        formatted_answer = answer
        
        if answer_type == "number":
            # JSON number, no units, no thousand separators. Money is integer VND
            if isinstance(answer, (int, float)):
                # If it's a whole number or money, cast to int
                if isinstance(answer, float) and answer.is_integer():
                    formatted_answer = int(answer)
                elif isinstance(answer, int):
                    formatted_answer = answer
                else:
                    formatted_answer = round(float(answer), 2)
            else:
                # String conversion attempt
                s = str(answer).replace(",", "").replace(".", "").replace("đ", "").strip()
                try:
                    val = float(s)
                    formatted_answer = int(val) if val.is_integer() else round(val, 2)
                except ValueError:
                    return {"id": question_id, "type": "abstain"}

        elif answer_type == "percent":
            # JSON number representing percentage without % sign (e.g. 12.4 for 12.4%)
            try:
                val = float(str(answer).replace("%", "").replace(",", ".").strip())
                formatted_answer = round(val, 2)
            except ValueError:
                return {"id": question_id, "type": "abstain"}

        elif answer_type == "date":
            # "YYYY-MM-DD" or "YYYY-MM"
            s = str(answer).strip()
            if not (re.match(r"^\d{4}-\d{2}-\d{2}$", s) or re.match(r"^\d{4}-\d{2}$", s)):
                return {"id": question_id, "type": "abstain"}
            formatted_answer = s

        elif answer_type == "boolean":
            if isinstance(answer, bool):
                formatted_answer = answer
            elif str(answer).lower() in ("true", "1", "có"):
                formatted_answer = True
            elif str(answer).lower() in ("false", "0", "không"):
                formatted_answer = False
            else:
                return {"id": question_id, "type": "abstain"}

        elif answer_type == "string":
            formatted_answer = str(answer).strip()

        elif answer_type == "list":
            if isinstance(answer, list):
                formatted_answer = answer
            else:
                return {"id": question_id, "type": "abstain"}

        elif answer_type == "table":
            if isinstance(answer, dict) and "columns" in answer and "rows" in answer:
                formatted_answer = answer
            else:
                return {"id": question_id, "type": "abstain"}

        # Return strictly standard dictionary
        return {
            "id": question_id,
            "type": answer_type,
            "answer": formatted_answer
        }
