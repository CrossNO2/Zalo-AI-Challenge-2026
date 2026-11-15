# ==============================================================================
# SCRIPT 1: STORE CONTRACT GENERATOR
# Project: DataMate V4.0 — Strict Store Contracts & Honest Backtesting
# ==============================================================================
import os
import sys
import json
import glob
import pandas as pd

sys.stdout.reconfigure(encoding="utf-8")

ROOT_DIR = r"D:\Github\Zalo AI Challenge"
if not os.path.exists(ROOT_DIR):
    ROOT_DIR = os.getcwd()

TRAIN_DATA_DIR = os.path.join(ROOT_DIR, "train", "train", "data")
PUBLIC_DATA_DIR = os.path.join(ROOT_DIR, "data", "public_test", "data")
if not os.path.exists(PUBLIC_DATA_DIR):
    PUBLIC_DATA_DIR = os.path.join(ROOT_DIR, "public_test", "public_test", "data")

OUTPUT_DRAFT_PATH = os.path.join(ROOT_DIR, "store_contracts_draft.json")

STATUS_KEYWORDS = ["trang_thai", "trạng thái", "status", "tinh_trang", "tình trạng", "tien_do", "tiến độ", "xu_ly", "xử lý", "tt đơn"]
PARTNER_KEYWORDS = ["doi_tac", "đối tác", "khach", "khách", "partner", "customer", "ghi_chu", "ghi chú"]

def inspect_csv_file(file_path):
    info = {
        "columns": [],
        "candidate_status_columns": {},
        "candidate_partner_columns": {}
    }
    try:
        df = pd.read_csv(file_path, nrows=500, low_memory=False)
        info["columns"] = list(df.columns)
        
        for col in df.columns:
            col_lower = str(col).lower()
            
            # Check candidate status
            if any(k in col_lower for k in STATUS_KEYWORDS):
                top_vals = [str(x) for x in df[col].dropna().unique()[:5]]
                info["candidate_status_columns"][col] = top_vals
                
            # Check candidate partner / customer
            if any(k in col_lower for k in PARTNER_KEYWORDS):
                top_vals = [str(x) for x in df[col].dropna().unique()[:5]]
                info["candidate_partner_columns"][col] = top_vals
                
    except Exception as e:
        info["error"] = str(e)
        
    return info

def generate_contracts():
    print("=" * 80)
    print("DATAMATE V4.0 — GENERATING STORE CONTRACTS SKELETON")
    print("=" * 80)
    
    contracts_draft = {}
    store_dirs = []
    
    # 1. Collect all train stores (biz_101 -> biz_130)
    if os.path.exists(TRAIN_DATA_DIR):
        for s in sorted(os.listdir(TRAIN_DATA_DIR)):
            sp = os.path.join(TRAIN_DATA_DIR, s)
            if os.path.isdir(sp):
                store_dirs.append((s, sp, "train"))
                
    # 2. Collect all public stores (dev_001 -> dev_014)
    if os.path.exists(PUBLIC_DATA_DIR):
        for s in sorted(os.listdir(PUBLIC_DATA_DIR)):
            sp = os.path.join(PUBLIC_DATA_DIR, s)
            if os.path.isdir(sp):
                store_dirs.append((s, sp, "public_test"))
                
    print(f"Discovered {len(store_dirs)} store directories.")
    
    for store_id, store_path, scope in store_dirs:
        store_entry = {
            "scope": scope,
            "store_dir": os.path.relpath(store_path, ROOT_DIR),
            "files": {},
            # Explicit Contract Placeholders (to be configured by Human)
            "target_file": None,
            "date_col": None,
            "order_id_col": None,
            "revenue_col": None,
            "status_col": None,
            "cancel_status": [],
            "exclude_summary_rule": {
                "column": None,
                "prefix": None
            }
        }
        
        # Scan all tabular files (.csv, .xlsx, .sqlite, .db) recursively
        for root, dirs, files in os.walk(store_path):
            for f in files:
                ext = f.lower().split('.')[-1]
                full_p = os.path.join(root, f)
                rel_p = os.path.relpath(full_p, store_path)
                
                if ext == "csv":
                    file_info = inspect_csv_file(full_p)
                    store_entry["files"][rel_p] = file_info
                elif ext == "xlsx":
                    try:
                        xl = pd.ExcelFile(full_p)
                        store_entry["files"][rel_p] = {
                            "type": "excel",
                            "sheets": xl.sheet_names,
                            "columns": list(pd.read_excel(full_p, sheet_name=0, nrows=5).columns)
                        }
                    except Exception as e:
                        store_entry["files"][rel_p] = {"type": "excel", "error": str(e)}
                elif ext in ("sqlite", "db"):
                    try:
                        import sqlite3
                        conn = sqlite3.connect(f"file:{full_p}?mode=ro", uri=True)
                        cur = conn.cursor()
                        tbls = [r[0] for r in cur.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall()]
                        tbl_info = {}
                        for t in tbls:
                            tbl_info[t] = [c[1] for c in cur.execute(f"PRAGMA table_info([{t}])").fetchall()]
                        conn.close()
                        store_entry["files"][rel_p] = {"type": "sqlite", "tables": tbl_info}
                    except Exception as e:
                        store_entry["files"][rel_p] = {"type": "sqlite", "error": str(e)}
                    
        contracts_draft[store_id] = store_entry
        print(f"  Processed [{scope}] {store_id}: found {len(store_entry['files'])} CSV files.")
        
    with open(OUTPUT_DRAFT_PATH, "w", encoding="utf-8") as f:
        json.dump(contracts_draft, f, indent=2, ensure_ascii=False)
        
    print("\n" + "=" * 80)
    print(f"STORE CONTRACTS DRAFT SUCCESSFULLY GENERATED!")
    print(f"Saved to: {OUTPUT_DRAFT_PATH}")
    print(f"Total stores registered: {len(contracts_draft)}")
    print("=" * 80)

if __name__ == "__main__":
    generate_contracts()
