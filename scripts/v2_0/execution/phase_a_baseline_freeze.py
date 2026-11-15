import sys
import os
import json
import hashlib
from pathlib import Path
from datetime import datetime

sys.stdout.reconfigure(encoding='utf-8')
REPO_ROOT = Path(r"D:\Github\Zalo AI Challenge")

def hash_file(filepath):
    h = hashlib.sha256()
    with open(filepath, "rb") as f:
        while chunk := f.read(1024 * 1024):
            h.update(chunk)
    return h.hexdigest()

print("Phase A: Computing baseline file hashes...")

core_files = [
    "public_test.zip",
    "train.zip",
    "colab_submission_pack.zip",
    "Zalo AI Challenge 2026.docx",
    "public_test/public_test/calendar.csv",
    "public_test/public_test/questions.jsonl",
    "public_test/public_test/rulebook.md",
    "train/train/calendar.csv",
    "train/train/questions.jsonl",
    "train/train/answers.jsonl",
    "train/train/rulebook.md",
    "colab_submission_pack/public_test_inference.db",
    "submissions/v0/submission.jsonl",
    "submissions/v0/manifest.json",
    "submissions/v1/submission.jsonl",
    "submissions/v1/manifest.json",
    "submissions/v1_1/submission.jsonl",
    "submissions/v1_1/manifest.json",
    "submissions/v1_2/submission.jsonl",
    "submissions/v1_2/manifest.json",
    "data/ml/golden_dataset_approved.jsonl",
    "data/ml/train.jsonl",
    "data/ml/processed/v1/train_sft.jsonl",
    "data/ml/processed/v1/validation_sft.jsonl"
]

manifest = {}
for rel in core_files:
    p = REPO_ROOT / rel
    if p.exists():
        manifest[rel] = {
            "size_bytes": p.stat().st_size,
            "sha256": hash_file(p),
            "status": "FROZEN_BASELINE",
            "last_modified": datetime.fromtimestamp(p.stat().st_mtime).isoformat()
        }
    else:
        manifest[rel] = {
            "status": "NOT_FOUND"
        }

out_dir = REPO_ROOT / "reports" / "v2_0" / "final_execution"
manifest_path = out_dir / "FILE_HASH_MANIFEST.json"
with open(manifest_path, "w", encoding="utf-8") as f:
    json.dump(manifest, f, indent=2)
print(f"Saved {manifest_path}")

# REPOSITORY_BASELINE.md
baseline_md = f"""# DATAMATE V2.0 — REPOSITORY BASELINE & INTEGRITY FREEZE

**Timestamp:** {datetime.now().isoformat()}  
**Status:** FROZEN READ-ONLY BASELINE  
**Audit Target:** `D:\\Github\\Zalo AI Challenge`  

## 1. Frozen Baseline Checksums

| Core File | Size (Bytes) | SHA256 Checksum | Status |
|:---|---:|:---|:---|
"""
for k, v in manifest.items():
    if v.get("status") == "FROZEN_BASELINE":
        baseline_md += f"| `{k}` | {v['size_bytes']:,} | `{v['sha256']}` | **FROZEN** |\n"

baseline_md += """
## 2. Invariance Directives
1. Raw inputs (`public_test/`, `train/`, `colab_submission_pack/`) are strictly read-only.
2. Historical submissions (V0, V1, V1.1, V1.2) are permanently frozen.
3. All V2.0 operations write only to isolated directories:
   - `data/v2_0/`
   - `src/datamate_v2/`
   - `reports/v2_0/final_execution/`
   - `submissions/v2_0/`
"""

with open(out_dir / "REPOSITORY_BASELINE.md", "w", encoding="utf-8") as f:
    f.write(baseline_md)

# PROJECT_COMPONENT_INVENTORY.md
comp_md = """# DATAMATE V2.0 — PROJECT COMPONENT INVENTORY

## 1. Core Modules Architecture
- **Ingestion (`src/datamate_v2/ingestion/`):** Bronze extraction with full lineage.
- **Canonical Engine (`src/datamate_v2/canonical/`):** Silver transformations & Gold view compiler.
- **Semantic Compiler (`src/datamate_v2/compiler/`):** StructuredQueryPlan to Parameterized SQL.
- **Execution Engine (`src/datamate_v2/engine/`):** Deterministic query execution with safe fallbacks.
- **Validation Suite (`src/datamate_v2/validator/`):** Submission format and correctness gatekeepers.

## 2. Environment Footprint
- **Main Virtualenv:** `D:\\Github\\Zalo AI Challenge\\.venv` (Production inference & data engineering).
- **Isolated ML Virtualenv:** `D:\\Github\\Zalo AI Challenge\\.venv_qwen35` (PyTorch 2.6 cu124, bitsandbytes, PEFT).
- **Hardware Profile:** NVIDIA RTX 3050 Laptop GPU (6GB VRAM), 16GB System RAM, Windows 11.
"""
with open(out_dir / "PROJECT_COMPONENT_INVENTORY.md", "w", encoding="utf-8") as f:
    f.write(comp_md)

# EXECUTION_PLAN_STATUS.json
phases = [
    ("PHASE_A", "Repository Discovery and Baseline Freeze", "DONE"),
    ("PHASE_B", "Data Quality and Source Semantics Audit", "PENDING"),
    ("PHASE_C", "Bronze Data Layer Construction", "PENDING"),
    ("PHASE_D", "Silver Data Quality and Transformation", "PENDING"),
    ("PHASE_E", "Gold Canonical Business Layer Construction", "PENDING"),
    ("PHASE_F", "Data Reconciliation and Gold Acceptance", "PENDING"),
    ("PHASE_G", "Training Data Discovery and Reconciliation", "PENDING"),
    ("PHASE_H", "Training Data Preprocessing and Leakage Removal", "PENDING"),
    ("PHASE_I", "Training Readiness Decision Gate", "PENDING"),
    ("PHASE_J", "Model Compatibility and Resource Preflight", "PENDING"),
    ("PHASE_K", "QLoRA Smoke Test Execution", "PENDING"),
    ("PHASE_L", "SLM Fine-Tuning Execution / Fallback Evaluation", "PENDING"),
    ("PHASE_M", "Structured Query Plan Contract Definition", "PENDING"),
    ("PHASE_N", "Natural Language Understanding Pipeline", "PENDING"),
    ("PHASE_O", "Deterministic Query Compiler Construction", "PENDING"),
    ("PHASE_P", "Deterministic Semantic Execution Engine", "PENDING"),
    ("PHASE_Q", "Answer Validation Gatekeeper", "PENDING"),
    ("PHASE_R", "Evaluation Framework Implementation", "PENDING"),
    ("PHASE_S", "Error Analysis and Regression Improvement", "PENDING"),
    ("PHASE_T", "Public Test Full Inference Execution", "PENDING"),
    ("PHASE_U", "Final Submission Validation Gate", "PENDING"),
    ("PHASE_V", "Performance and Resource Optimization", "PENDING"),
    ("PHASE_W", "Final Reproducibility Pipeline", "PENDING"),
    ("PHASE_X", "Final Project Documentation", "PENDING"),
    ("PHASE_Y", "Final Acceptance Test Suite", "PENDING"),
    ("PHASE_Z", "Final Delivery and Acceptance Report", "PENDING")
]

status_registry = {
    "project": "DataMate V2.0",
    "updated_at": datetime.now().isoformat(),
    "phases": {p[0]: {"title": p[1], "status": p[2], "updated_at": datetime.now().isoformat()} for p in phases}
}

with open(out_dir / "EXECUTION_PLAN_STATUS.json", "w", encoding="utf-8") as f:
    json.dump(status_registry, f, indent=2)
print("Phase A complete: Baseline frozen.")
