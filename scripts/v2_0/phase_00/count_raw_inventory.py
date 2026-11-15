import sys
import os
import csv
import json
import sqlite3
from pathlib import Path
from openpyxl import load_workbook

sys.stdout.reconfigure(encoding='utf-8')
REPO_ROOT = Path(r"D:\Github\Zalo AI Challenge")

def count_csv_rows(path):
    # Try utf-8, then utf-8-sig, then latin-1
    for enc in ["utf-8", "utf-8-sig", "latin-1"]:
        try:
            with open(path, "r", encoding=enc) as f:
                reader = csv.reader(f)
                return sum(1 for _ in reader)
        except Exception:
            continue
    return 0

def count_excel_rows(path):
    sheet_counts = {}
    try:
        wb = load_workbook(path, read_only=True, data_only=True)
        for s in wb.sheetnames:
            cnt = 0
            for _ in wb[s].iter_rows(values_only=True):
                cnt += 1
            sheet_counts[s] = cnt
        wb.close()
    except Exception as e:
        sheet_counts["ERROR"] = str(e)
    return sheet_counts

def count_sqlite_rows(path):
    table_counts = {}
    if path.stat().st_size == 0:
        return {}
    try:
        conn = sqlite3.connect(path)
        cur = conn.cursor()
        cur.execute("SELECT name FROM sqlite_master WHERE type='table'")
        for r in cur.fetchall():
            t = r[0]
            cur.execute(f"SELECT COUNT(*) FROM [{t}]")
            table_counts[t] = cur.fetchone()[0]
        conn.close()
    except Exception as e:
        table_counts["ERROR"] = str(e)
    return table_counts

def profile_dataset(base_dir):
    data_dir = base_dir / "data"
    catalog = {}
    total_files = 0
    total_tables_sheets = 0
    total_rows = 0
    
    for s_dir in sorted(data_dir.iterdir()):
        if not s_dir.is_dir():
            continue
        store_id = s_dir.name
        catalog[store_id] = {}
        
        for f in sorted(s_dir.iterdir()):
            if not f.is_file() or f.name == "README.md":
                continue
            total_files += 1
            ext = f.suffix.lower()
            size = f.stat().st_size
            rel_name = f.name
            
            entry = {"size_bytes": size, "ext": ext}
            
            if ext == ".csv":
                rows = count_csv_rows(f)
                entry["rows"] = rows
                entry["sheets_or_tables"] = 1
                total_tables_sheets += 1
                total_rows += rows
            elif ext in [".xlsx", ".xls"]:
                s_counts = count_excel_rows(f)
                entry["sheet_counts"] = s_counts
                entry["sheets_or_tables"] = len(s_counts)
                total_tables_sheets += len(s_counts)
                total_rows += sum(v for v in s_counts.values() if isinstance(v, int))
            elif ext in [".sqlite", ".db"]:
                t_counts = count_sqlite_rows(f)
                entry["table_counts"] = t_counts
                entry["sheets_or_tables"] = len(t_counts)
                total_tables_sheets += len(t_counts)
                total_rows += sum(v for v in t_counts.values() if isinstance(v, int))
                
            catalog[store_id][rel_name] = entry
            
    return {
        "catalog": catalog,
        "total_files": total_files,
        "total_tables_sheets": total_tables_sheets,
        "total_rows": total_rows
    }

print("Running inventory count...")
print("Profiling public_test raw files...")
pub_stats = profile_dataset(REPO_ROOT / "public_test" / "public_test")
print(f"Public Test: {pub_stats['total_files']} data files, {pub_stats['total_tables_sheets']} tables/sheets, {pub_stats['total_rows']} total rows")

with open(REPO_ROOT / "reports" / "v2_0" / "phase_00" / "raw_inventory_public_test.json", "w", encoding="utf-8") as f:
    json.dump(pub_stats, f, indent=2, ensure_ascii=False)

print("Inventory count completed for public test.")
