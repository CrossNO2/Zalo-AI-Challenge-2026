# ==============================================================================
# COMPUTATIONAL TEMPLATE ENGINE: BASE CLASS
# Package: src.v4_0.templates.base
# ==============================================================================
from abc import ABC, abstractmethod
from typing import Any, Dict, Optional

class BaseTemplate(ABC):
    template_id: str = ""
    name: str = ""
    expected_output_type: str = ""
    required_grain: str = ""

    @abstractmethod
    def execute(self, store_id: str, frame: Dict[str, Any]) -> Any:
        """
        Executes deterministic computation for given store_id and question frame.
        Must return result matching expected_output_type or None if unexecutable.
        """
        pass
