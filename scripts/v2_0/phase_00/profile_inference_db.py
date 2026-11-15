import sys
import os
import json
import sqlite3
import unicodedata
from pathlib import Path
from collections import Counter

sys.stdout.reconfigure(encoding='utf-8')
REPO_ROOT = Path(r"D:\Github\Zalo AI Challenge")
db_path = REPO_ROOT / "colab_submission_pack" / "public_test_inference.db"

def remove_accents(input_str):
    if not input_str:
        return ""
    nfkd_form = unicodedata.normalize('NFKD', str(input_str))
    return "".join([c for c in nfkd_form if not unicodedata.combining(c)]).lower()

conn = sqlite3.connect(db_path)
cur = conn.cursor()

cur.execute("SELECT name FROM sqlite_master WHERE type='table'")
tables = [r[0] for r in cur.fetchall()]

print(f"Profiling {len(tables)} tables in public_test_inference.db...")

SUMMARY_KEYWORDS = ["tong ngay", "cong ngay", "tong cong", "cong tong", "tong doanh thu", "tong tien"]

table_profiles = []
total_db_rows = 0

for idx, tbl in enumerate(tables):
    cur.execute(f"PRAGMA table_info([{tbl}])")
    col_info = cur.fetchall()
    col_names = [c[1] for c in col_info]
    
    cur.execute(f"SELECT COUNT(*) FROM [{tbl}]")
    row_count = cur.fetchone()[0]
    total_db_rows += row_count
    
    col_profiles = {}
    candidate_pks = []
    
    for c in col_names:
        cur.execute(f"SELECT COUNT(*) FROM [{tbl}] WHERE [{c}] IS NULL OR [{c}] = ''")
        null_cnt = cur.fetchone()[0]
        cur.execute(f"SELECT COUNT(DISTINCT [{c}]) FROM [{tbl}]")
        dist_cnt = cur.fetchone()[0]
        
        # Check numeric min/max
        min_v, max_v = None, None
        try:
            cur.execute(f"SELECT MIN(CAST(REPLACE(REPLACE([{c}], ',', ''), ' ', '') AS REAL)), MAX(CAST(REPLACE(REPLACE([{c}], ',', ''), ' ', '') AS REAL)) FROM [{tbl}] WHERE [{c}] IS NOT NULL AND [{c}] != ''")
            r_num = cur.fetchone()
            if r_num and r_num[0] is not None:
                min_v, max_v = r_num[0], r_num[1]
        except Exception:
            pass
            
        col_profiles[c] = {
            "null_count": null_cnt,
            "null_pct": round(null_cnt / row_count * 100, 2) if row_count > 0 else 0,
            "distinct_count": dist_cnt,
            "numeric_min": min_v,
            "numeric_max": max_v
        }
        if dist_cnt == row_count and null_cnt == 0 and row_count > 0:
            candidate_pks.append(c)
            
    # Check for summary rows in text columns
    summary_count = 0
    text_cols = [c for c in col_names if "ten" in remove_accents(c) or "doi tac" in remove_accents(c) or "khach" in remove_accents(c) or "ghi chu" in remove_accents(c)]
    for tc in text_cols:
        for kw in ["Tong ngay%", "Tong cong%", "Cong ngay%", "%Tong ngay%"]:
            cur.execute(f"SELECT COUNT(*) FROM [{tbl}] WHERE [{tc}] LIKE ?", (kw,))
            cnt = cur.fetchone()[0]
            if cnt > 0:
                summary_count += cnt
                
    # Infer grain
    norm_cols = [remove_accents(c) for c in col_names]
    has_item = any("san pham" in c or "hang hoa" in c or "mat hang" in c or "ten hang" in c for c in norm_cols)
    has_order = any("ma don" in c or "ma hoa don" in c or "so hoa don" in c for c in norm_cols)
    has_nhap = any("nhap" in c for c in norm_cols)
    has_ton = any("ton" in c for c in norm_cols)
    has_khach = any("khach hang" in c or "ma khach" in c for c in norm_cols)
    
    if has_ton:
        grain = "Inventory Snapshot / Balance Record"
    elif has_nhap and has_item:
        grain = "Purchase Order Line Item"
    elif has_nhap:
        grain = "Purchase Order Header / Batch"
    elif has_order and has_item:
        grain = "Sales Order Line Item"
    elif has_order:
        grain = "Sales Order Header"
    elif has_khach and row_count < 5000:
        grain = "Customer Master Record"
    else:
        grain = "Transaction / Reference Entity"
        
    table_profiles.append({
        "table_name": tbl,
        "row_count": row_count,
        "col_count": len(col_names),
        "columns": col_names,
        "candidate_pks": candidate_pks,
        "summary_rows_detected": summary_count,
        "inferred_grain": grain,
        "column_profiles": col_profiles
    })
    
    if (idx + 1) % 30 == 0 or (idx + 1) == len(tables):
        print(f"  Processed {idx + 1}/{len(tables)} tables...")

conn.close()

out_file = REPO_ROOT / "reports" / "v2_0" / "phase_00" / "public_test_inference_profile.json"
with open(out_file, "w", encoding="utf-8") as f:
    json.dump({
        "total_tables": len(tables),
        "total_rows": total_db_rows,
        "tables": table_profiles
    }, f, indent=2, ensure_ascii=False)

print(f"Profile saved to {out_file}. Total rows: {total_db_rows}")
