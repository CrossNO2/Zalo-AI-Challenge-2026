# ==============================================================================
# COMPUTATIONAL TEMPLATE ENGINE: REGISTRY
# Package: src.v4_0.templates.registry
# ==============================================================================
import os
import json
from typing import Dict, Optional, Any
from src.v4_0.templates.base import BaseTemplate
from src.v4_0.templates.tier1_core import (
    TemplateStoreRevenueTimeRange,
    TemplateStoreOrderCountTimeRange,
    TemplatePeakMetricDate,
    TemplateAverageOrderValue,
    TemplateUnanswerable
)

ROOT_DIR = r"D:\Github\Zalo AI Challenge"
REGISTRY_JSON = os.path.join(ROOT_DIR, "data", "v4_0", "template_registry.json")

class TemplateRegistry:
    _templates: Dict[str, BaseTemplate] = {}

    @classmethod
    def register(cls, template_instance: BaseTemplate):
        cls._templates[template_instance.template_id] = template_instance

    @classmethod
    def get(cls, template_id: str) -> Optional[BaseTemplate]:
        return cls._templates.get(template_id)

    @classmethod
    def all_templates(cls) -> Dict[str, BaseTemplate]:
        return dict(cls._templates)

    @classmethod
    def save_manifest(cls):
        manifest = {}
        for tid, t in cls._templates.items():
            manifest[tid] = {
                "template_id": t.template_id,
                "name": t.name,
                "expected_output_type": t.expected_output_type,
                "required_grain": t.required_grain
            }
        os.makedirs(os.path.dirname(REGISTRY_JSON), exist_ok=True)
        with open(REGISTRY_JSON, "w", encoding="utf-8") as f:
            json.dump(manifest, f, indent=2, ensure_ascii=False)

# Register default core templates
TemplateRegistry.register(TemplateStoreRevenueTimeRange())
TemplateRegistry.register(TemplateStoreOrderCountTimeRange())
TemplateRegistry.register(TemplatePeakMetricDate())
TemplateRegistry.register(TemplateAverageOrderValue())
TemplateRegistry.register(TemplateUnanswerable())
TemplateRegistry.save_manifest()
