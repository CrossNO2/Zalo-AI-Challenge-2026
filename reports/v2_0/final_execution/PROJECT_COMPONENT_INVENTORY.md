# DATAMATE V2.0 — PROJECT COMPONENT INVENTORY

## 1. Core Modules Architecture
- **Ingestion (`src/datamate_v2/ingestion/`):** Bronze extraction with full lineage.
- **Canonical Engine (`src/datamate_v2/canonical/`):** Silver transformations & Gold view compiler.
- **Semantic Compiler (`src/datamate_v2/compiler/`):** StructuredQueryPlan to Parameterized SQL.
- **Execution Engine (`src/datamate_v2/engine/`):** Deterministic query execution with safe fallbacks.
- **Validation Suite (`src/datamate_v2/validator/`):** Submission format and correctness gatekeepers.

## 2. Environment Footprint
- **Main Virtualenv:** `D:\Github\Zalo AI Challenge\.venv` (Production inference & data engineering).
- **Isolated ML Virtualenv:** `D:\Github\Zalo AI Challenge\.venv_qwen35` (PyTorch 2.6 cu124, bitsandbytes, PEFT).
- **Hardware Profile:** NVIDIA RTX 3050 Laptop GPU (6GB VRAM), 16GB System RAM, Windows 11.
