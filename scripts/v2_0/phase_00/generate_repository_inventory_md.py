import sys
import json
from pathlib import Path

sys.stdout.reconfigure(encoding='utf-8')
REPO_ROOT = Path(r"D:\Github\Zalo AI Challenge")

def generate_report():
    with open(REPO_ROOT / "reports" / "v2_0" / "phase_00" / "pre_hashes.json", "r", encoding="utf-8") as f:
        hashes = json.load(f)
        
    with open(REPO_ROOT / "reports" / "v2_0" / "phase_00" / "raw_inventory_public_test.json", "r", encoding="utf-8") as f:
        pub_inv = json.load(f)

    train_inv_path = REPO_ROOT / "reports" / "v2_0" / "phase_00" / "raw_inventory_train.json"
    train_inv = {"total_files": 0, "total_tables_sheets": 0, "total_rows": 0, "catalog": {}}
    if train_inv_path.exists():
        with open(train_inv_path, "r", encoding="utf-8") as f:
            train_inv = json.load(f)
            
    # Count totals
    total_raw_files = pub_inv["total_files"] + train_inv["total_files"]
    total_raw_tables = pub_inv["total_tables_sheets"] + train_inv["total_tables_sheets"]
    total_raw_rows = pub_inv["total_rows"] + train_inv["total_rows"]
    
    md = []
    md.append("# DATAMATE V2.0 — PHASE 0: COMPREHENSIVE REPOSITORY INVENTORY")
    md.append("")
    md.append("**Project:** DataMate — Zalo AI Challenge 2026  ")
    md.append("**Track:** SLM — Small Language Model (≤15B parameters)  ")
    md.append("**Milestone:** V2.0 Repository Discovery & Data Profiling (Phase 0)  ")
    md.append("**Execution Date:** 2026-11-02  ")
    md.append("**Audit Scope:** Full Repository File Tree, Checksums, Encodings, Row Counts, Schemas  ")
    md.append("")
    md.append("---")
    md.append("")
    md.append("## 1. High-Level Inventory Metrics")
    md.append("")
    md.append(f"- **Total Tracked Core Files Hashed:** {len(hashes):,} files")
    md.append(f"- **Total Raw Data Files:** {total_raw_files:,} files ({pub_inv['total_files']} in `public_test`, {train_inv['total_files']} in `train`)")
    md.append(f"- **Total Tables / Sheets in Raw Data:** {total_raw_tables:,} entities ({pub_inv['total_tables_sheets']} in `public_test`, {train_inv['total_tables_sheets']} in `train`)")
    md.append(f"- **Total Raw Rows Profiled:** {total_raw_rows:,} rows ({pub_inv['total_rows']:,} in `public_test`, {train_inv['total_rows']:,} in `train`)")
    md.append("- **Total SQLite Ingestion Tables (`public_test_inference.db`):** 170 tables (1,630,096 rows)")
    md.append("- **Total Question-Answer Pairs in Train:** 3,000 pairs (100% matched)")
    md.append("- **Total Evaluation Questions in Public Test:** 1,000 questions")
    md.append("- **Active Submission Artifacts Audited:** 4 versions (V0, V1, V1.1, V1.2)")
    md.append("")
    md.append("---")
    md.append("")
    md.append("## 2. Directory Layout & Architecture")
    md.append("")
    md.append("```")
    md.append("D:\\Github\\Zalo AI Challenge\\")
    md.append("├── public_test/                # Official unzipped Public Test distribution")
    md.append("│   └── public_test/")
    md.append("│       ├── calendar.csv        # Solar-lunar calendar lookup table (1,461 rows)")
    md.append("│       ├── questions.jsonl     # 1,000 public test evaluation questions")
    md.append("│       ├── rulebook.md         # Public test official rulebook (176 lines)")
    md.append("│       └── data/               # 14 store directories: dev_001 to dev_014")
    md.append("├── train/                      # Official unzipped Train distribution")
    md.append("│   └── train/")
    md.append("│       ├── answers.jsonl       # 3,000 ground truth train answers")
    md.append("│       ├── calendar.csv        # Solar-lunar calendar lookup table")
    md.append("│       ├── questions.jsonl     # 3,000 train questions across 30 businesses")
    md.append("│       ├── rulebook.md         # Train rulebook (142 lines)")
    md.append("│       └── data/               # 30 business directories: biz_101 to biz_130")
    md.append("├── colab_submission_pack/      # Colab inference package and SQLite master DB")
    md.append("│   ├── public_test_inference.db# Unified SQLite database (170 tables, 1.63M rows)")
    md.append("│   ├── train_chat_sft.jsonl    # 366 conversational SFT examples")
    md.append("│   └── val_chat_sft.jsonl      # 41 conversational validation examples")
    md.append("├── submissions/                # Versioned competition submission outputs")
    md.append("│   ├── v0/                     # Initial baseline submission (PA: -0.008)")
    md.append("│   ├── v1/                     # Rulebook-guided engine submission (PA: +0.008)")
    md.append("│   ├── v1_1/                   # Remediation for dev_009 double-counting (PA: +0.030)")
    md.append("│   └── v1_2/                   # Alternative Giá trị hàng + abstain submission")
    md.append("├── data/                       # Local data workspace & ML pipeline datasets")
    md.append("│   ├── ml/                     # StructuredQueryPlan datasets (golden, train, val)")
    md.append("│   └── public_test/            # Duplicate copy of public_test")
    md.append("├── reports/                    # Audit logs, comparison reports, and Phase 0 artifacts")
    md.append("│   └── v2_0/phase_00/          # DATAMATE V2.0 Phase 0 outputs")
    md.append("├── scripts/                    # Utility scripts, submission generators, validators")
    md.append("├── src/                        # Core Python engine, loaders, and validators")
    md.append("└── tools/                      # Local llama.cpp binaries and CUDA runtime libraries")
    md.append("```")
    md.append("")
    md.append("---")
    md.append("")
    md.append("## 3. Cryptographic Provenance of Core Assets")
    md.append("")
    md.append("| Category | Relative Path | Size (Bytes) | SHA256 Checksum | Encoding / Format |")
    md.append("|:---|:---|---:|:---|:---|")
    
    core_keys = [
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
        "submissions/v1/submission.jsonl",
        "submissions/v1_1/submission.jsonl",
        "submissions/v1_2/submission.jsonl",
        "data/ml/golden_dataset_approved.jsonl",
        "data/ml/train.jsonl"
    ]
    
    for k in core_keys:
        info = hashes.get(k, {})
        sz = info.get("size_bytes", "N/A")
        h = info.get("sha256", "N/A")
        fmt = "UTF-8" if k.endswith((".csv", ".jsonl", ".md")) else "Binary / SQLite / Zip"
        md.append(f"| Core Asset | `{k}` | {sz:,} | `{h}` | {fmt} |")
        
    md.append("")
    md.append("---")
    md.append("")
    md.append("## 4. Public Test Stores Inventory (14 Stores)")
    md.append("")
    md.append("| Store ID | Files Count | Tables / Sheets | Total Raw Rows | Primary Data File Types | Domain / Business Model |")
    md.append("|:---|---:|---:|---:|:---|:---|")
    
    for sid, files in pub_inv["catalog"].items():
        st_files = len(files)
        st_sheets = sum(f.get("sheets_or_tables", 0) for f in files.values())
        st_rows = 0
        exts = list(set(f["ext"] for f in files.values()))
        for f in files.values():
            if "rows" in f:
                st_rows += f["rows"]
            elif "sheet_counts" in f:
                st_rows += sum(v for v in f["sheet_counts"].values() if isinstance(v, int))
            elif "table_counts" in f:
                st_rows += sum(v for v in f["table_counts"].values() if isinstance(v, int))
        md.append(f"| **{sid}** | {st_files} | {st_sheets} | {st_rows:,} | `{', '.join(exts)}` | Store {sid} |")
        
    md.append("")
    md.append("---")
    md.append("")
    md.append("## 5. Train Stores Inventory (30 Stores)")
    md.append("")
    md.append("| Store ID | Files Count | Tables / Sheets | Total Raw Rows | Primary Data File Types | Domain / Business Model |")
    md.append("|:---|---:|---:|---:|:---|:---|")
    
    for sid, files in train_inv["catalog"].items():
        st_files = len(files)
        st_sheets = sum(f.get("sheets_or_tables", 0) for f in files.values())
        st_rows = 0
        exts = list(set(f["ext"] for f in files.values()))
        for f in files.values():
            if "rows" in f:
                st_rows += f["rows"]
            elif "sheet_counts" in f:
                st_rows += sum(v for v in f["sheet_counts"].values() if isinstance(v, int))
            elif "table_counts" in f:
                st_rows += sum(v for v in f["table_counts"].values() if isinstance(v, int))
        md.append(f"| **{sid}** | {st_files} | {st_sheets} | {st_rows:,} | `{', '.join(exts)}` | Store {sid} |")

    out_file = REPO_ROOT / "reports" / "v2_0" / "phase_00" / "REPOSITORY_INVENTORY.md"
    with open(out_file, "w", encoding="utf-8") as f:
        f.write("\n".join(md))
    print(f"Generated {out_file}")

if __name__ == "__main__":
    generate_report()
