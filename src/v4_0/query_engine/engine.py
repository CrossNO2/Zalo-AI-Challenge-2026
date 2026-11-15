# ==============================================================================
# DETERMINISTIC QUERY ENGINE: MASTER COMPILER & EXECUTOR
# Package: src.v4_0.query_engine.engine
# ==============================================================================
import os
import json
from typing import Dict, Any, Optional
from src.v4_0.data_layer.loader import DataLoader
from src.v4_0.templates.registry import TemplateRegistry
from src.v4_0.query_engine.router import route_question

class QueryEngine:

    @classmethod
    def process_question(cls, q_obj: Dict[str, Any], require_verified_contract: bool = True) -> Dict[str, Any]:
        """
        Executes end-to-end question processing pipeline:
        Frame -> Route -> Contract Gatekeeper -> Template Execution -> Normalized Answer.
        Guarantees strict schema output.
        """
        qid = q_obj.get("id", "")
        bid = q_obj.get("business_id", "")
        qtext = q_obj.get("question", "")
        as_of = q_obj.get("as_of_date")

        # 1. Gatekeeper: Store Contract check
        contract = DataLoader.load_contract(bid)
        if not contract:
            return {"id": qid, "type": "abstain", "answer": None, "reason": "NO_CONTRACT"}

        if require_verified_contract and contract.get("status") != "VERIFIED":
            return {"id": qid, "type": "abstain", "answer": None, "reason": f"UNVERIFIED_CONTRACT ({contract.get('status')})"}

        # 2. Intent Routing
        tid = route_question(qtext)
        if not tid:
            return {"id": qid, "type": "abstain", "answer": None, "reason": "UNROUTED_TEMPLATE"}

        # 3. Resolve Template from Registry
        template = TemplateRegistry.get(tid)
        if not template:
            return {"id": qid, "type": "abstain", "answer": None, "reason": f"UNIMPLEMENTED_TEMPLATE ({tid})"}

        # 4. Deterministic Execution
        frame = {
            "question_id": qid,
            "business_id": bid,
            "original_question": qtext,
            "as_of_date": as_of,
            "template_id": tid
        }

        try:
            result = template.execute(bid, frame)
        except Exception as e:
            return {"id": qid, "type": "abstain", "answer": None, "reason": f"EXECUTION_ERROR ({e})"}

        # 5. Output Normalization
        if tid == "T24_UNANSWERABLE_DATA_MISSING":
            return {"id": qid, "type": "unanswerable", "answer": None}

        if result is None:
            return {"id": qid, "type": "abstain", "answer": None, "reason": "NULL_RESULT"}

        # Format according to declared output type
        out_type = template.expected_output_type
        if out_type == "number":
            return {"id": qid, "type": "number", "answer": int(result)}
        elif out_type == "date":
            return {"id": qid, "type": "date", "answer": str(result)}
        elif out_type == "string":
            return {"id": qid, "type": "string", "answer": str(result)}
        elif out_type == "percent":
            return {"id": qid, "type": "percent", "answer": float(result)}
        elif out_type == "list":
            return {"id": qid, "type": "list", "answer": list(result)}
        elif out_type == "boolean":
            return {"id": qid, "type": "boolean", "answer": bool(result)}
        elif out_type == "table":
            return {"id": qid, "type": "table", "answer": result}
        else:
            return {"id": qid, "type": "abstain", "answer": None, "reason": f"UNSUPPORTED_OUTPUT_TYPE ({out_type})"}
