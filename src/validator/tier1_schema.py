import os
import json
from typing import Dict, Any, List, Optional
import jsonschema
from jsonschema import Draft202012Validator, FormatChecker

class Tier1SchemaValidator:
    """
    Tier 1 Validator: Enforces strict structural compliance with
    StructuredQueryPlan v1.0 JSON Schema (Draft 2020-12).
    """

    def __init__(self, schema_path: Optional[str] = None):
        if schema_path is None:
            # Default to docs/ml/structured_query_plan_v1.schema.json relative to repository root
            base_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
            schema_path = os.path.join(base_dir, "docs", "ml", "structured_query_plan_v1.schema.json")
        
        self.schema_path = schema_path
        if not os.path.exists(schema_path):
            raise FileNotFoundError(f"Schema file not found at: {schema_path}")
            
        with open(schema_path, "r", encoding="utf-8") as f:
            self.schema = json.load(f)
            
        # Verify schema itself conforms to Draft 2020-12
        Draft202012Validator.check_schema(self.schema)
        
        # Instantiate validator with RFC format checking (including date format)
        self.validator = Draft202012Validator(self.schema, format_checker=FormatChecker())

    def validate(self, plan: Dict[str, Any]) -> List[str]:
        """
        Validates a plan dictionary against the JSON Schema.
        Returns a list of error messages. Empty list if valid.
        """
        errors = []
        for error in self.validator.iter_errors(plan):
            path_str = " -> ".join(str(p) for p in error.absolute_path)
            if path_str:
                errors.append(f"[{path_str}] {error.message}")
            else:
                errors.append(f"[root] {error.message}")
        return errors
