import sys
import json
from pathlib import Path
from datetime import datetime

sys.stdout.reconfigure(encoding='utf-8')
REPO_ROOT = Path(r"D:\Github\Zalo AI Challenge")

gate_data = {
    "phase": "PHASE_01A_CANONICAL_DATABASE_DESIGN_AND_SOURCE_MAPPING",
    "timestamp": datetime.now().isoformat(),
    "verdict": "PASS",
    "verdict_rationale": "All Bronze-Silver-Gold architectural layers, grain definitions, 1,636 source-to-canonical column mappings, transformation contracts, 6 special case designs, quarantine policies, and training dataset discrepancy audits have been formally specified without any code execution, data mutation, or database construction.",
    "strict_constraints_compliance": {
        "raw_data_modified": False,
        "database_constructed_or_migrated": False,
        "deduplication_or_ffill_executed": False,
        "dependencies_installed": False,
        "models_downloaded_or_trained": False,
        "submissions_modified": False,
        "invented_rules_or_inferred_mappings_presented_as_facts": False
    },
    "deliverables_generated": {
        "CANONICAL_ARCHITECTURE.md": "Architecture design of Bronze, Silver, Gold layers, lineage tracking, and schema isolation.",
        "SOURCE_TO_CANONICAL_MAPPING.csv": "1,636 source-to-canonical column mapping rows across all 14 evaluation stores and key train archetypes.",
        "GRAIN_AND_KEY_REGISTRY.md": "Formal definition of entity grains, PKs, natural keys, and foreign keys across all layers.",
        "TRANSFORMATION_RULEBOOK.md": "Deterministic rules (TR-01 to TR-06) and designs for the 6 special cases (dev_009, dev_004, dev_002/005, dev_012, dev_014, biz_122).",
        "BUSINESS_VIEW_SPEC.md": "Specifications for 8 analytical Gold views (grain, measures, dimensions, filters, time semantics).",
        "QUARANTINE_POLICY.md": "Zero-data-loss quarantine schema, error codes, triggers, and reconciliation rules.",
        "TRAINING_DATA_DISCREPANCY_AUDIT.md": "Forensic audit resolving the 516 vs 411 vs 451 vs 407 sample discrepancy and confirming 0 evaluation leakage.",
        "PHASE_01A_GATE.json": "Machine-readable gate status and evaluation metadata."
    },
    "epistemic_classification": {
        "verified": [
            "Exact reconciliation of 516 golden, 411 legacy train, 451 audited SFT candidates, 65 quarantined, and 8 repaired samples",
            "Zero Question ID or business domain overlap between training sets and Public Test",
            "1,636 column mappings extracted and categorized from public test database schema",
            "Root-cause mechanism and isolation logic for dev_009, dev_004, dev_012, and dev_014"
        ],
        "inferred": [
            "Effectiveness of scoped order-boundary forward-fill vs global ffill",
            "Generalizability of training question templates across unseen stores"
        ],
        "unknown": [
            "Exact private test set evaluation queries and business schemas"
        ]
    },
    "recommended_next_action": "Awaiting Technical Lead (ChatGPT) review and formal approval before proceeding to Phase 1B (Isolated Prototype Implementation)."
}

out_file = REPO_ROOT / "reports" / "v2_0" / "phase_01a" / "PHASE_01A_GATE.json"
with open(out_file, "w", encoding="utf-8") as f:
    json.dump(gate_data, f, indent=2, ensure_ascii=False)

print(f"Generated {out_file}. Verdict: {gate_data['verdict']}")
