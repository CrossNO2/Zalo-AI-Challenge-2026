import json
from enum import Enum
from typing import Dict, Any, List, Optional, Union
from dataclasses import dataclass, field

from .tier1_schema import Tier1SchemaValidator
from .tier2_context import Tier2ContextValidator

class ValidationStatus(str, Enum):
    VALID = "VALID"
    INVALID_SCHEMA = "INVALID_SCHEMA"
    INVALID_CONTEXT = "INVALID_CONTEXT"
    NEEDS_CLARIFICATION = "NEEDS_CLARIFICATION"
    UNRESOLVED_AMBIGUITY = "UNRESOLVED_AMBIGUITY"
    UNANSWERABLE = "UNANSWERABLE"

@dataclass
class ValidationResult:
    status: ValidationStatus
    is_valid: bool
    plan: Optional[Dict[str, Any]] = None
    schema_errors: List[str] = field(default_factory=list)
    context_errors: List[str] = field(default_factory=list)
    clarification_state: str = "NONE"
    unanswerable_category: Optional[str] = None
    message: str = ""

    def to_dict(self) -> Dict[str, Any]:
        return {
            "status": self.status.value,
            "is_valid": self.is_valid,
            "clarification_state": self.clarification_state,
            "unanswerable_category": self.unanswerable_category,
            "schema_errors": self.schema_errors,
            "context_errors": self.context_errors,
            "message": self.message
        }

class PlanValidator:
    """
    Unified Two-Tier Plan Validator for DataMate StructuredQueryPlan v1.0.
      Tier 1: JSON Schema (Draft 2020-12) validation.
      Tier 2: Deterministic Context & Business Semantics validation.
    """

    def __init__(self, schema_path: Optional[str] = None, repo_root: Optional[str] = None):
        self.tier1 = Tier1SchemaValidator(schema_path=schema_path)
        self.tier2 = Tier2ContextValidator(repo_root=repo_root)

    def validate(self, raw_input: Union[str, Dict[str, Any]]) -> ValidationResult:
        # 1. JSON Parsing Check
        if isinstance(raw_input, str):
            try:
                plan = json.loads(raw_input)
            except json.JSONDecodeError as e:
                return ValidationResult(
                    status=ValidationStatus.INVALID_SCHEMA,
                    is_valid=False,
                    schema_errors=[f"JSONDecodeError: {str(e)}"],
                    message="Malformed JSON input"
                )
        elif isinstance(raw_input, dict):
            plan = raw_input
        else:
            return ValidationResult(
                status=ValidationStatus.INVALID_SCHEMA,
                is_valid=False,
                schema_errors=["Input must be a JSON string or dict"],
                message="Invalid input type"
            )

        # 2. Tier 1 Schema Validation
        schema_errors = self.tier1.validate(plan)
        if schema_errors:
            return ValidationResult(
                status=ValidationStatus.INVALID_SCHEMA,
                is_valid=False,
                plan=plan,
                schema_errors=schema_errors,
                message=f"Schema validation failed with {len(schema_errors)} error(s)"
            )

        # 3. Tier 2 Context & Semantic Validation
        context_errors = self.tier2.validate(plan)
        if context_errors:
            return ValidationResult(
                status=ValidationStatus.INVALID_CONTEXT,
                is_valid=False,
                plan=plan,
                context_errors=context_errors,
                message=f"Context validation failed with {len(context_errors)} error(s)"
            )

        # 4. Status Resolution for Specialized Business Conditions
        intent = plan.get("intent")
        clarification_state = plan.get("clarification_state", "NONE")
        
        if intent == "UNANSWERABLE":
            ctx = plan.get("unanswerable_context") or {}
            return ValidationResult(
                status=ValidationStatus.UNANSWERABLE,
                is_valid=True,
                plan=plan,
                clarification_state="NONE",
                unanswerable_category=ctx.get("reason_category"),
                message="Question successfully classified as UNANSWERABLE with valid evidence grounding."
            )

        if clarification_state == "NEEDS_CLARIFICATION":
            return ValidationResult(
                status=ValidationStatus.NEEDS_CLARIFICATION,
                is_valid=True,
                plan=plan,
                clarification_state="NEEDS_CLARIFICATION",
                message="Plan captures user intent but requires additional parameter clarification."
            )

        if clarification_state == "UNRESOLVED_AMBIGUITY":
            return ValidationResult(
                status=ValidationStatus.UNRESOLVED_AMBIGUITY,
                is_valid=True,
                plan=plan,
                clarification_state="UNRESOLVED_AMBIGUITY",
                message="Plan identified ambiguous terms requiring user disambiguation."
            )

        # 5. Standard Valid Plan
        return ValidationResult(
            status=ValidationStatus.VALID,
            is_valid=True,
            plan=plan,
            clarification_state="NONE",
            message="Plan is fully valid and ready for Tier 3 Semantic Engine execution."
        )
