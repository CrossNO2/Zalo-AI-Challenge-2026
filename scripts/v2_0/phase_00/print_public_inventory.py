import sys
import json
from pathlib import Path

sys.stdout.reconfigure(encoding='utf-8')
REPO_ROOT = Path(r"D:\Github\Zalo AI Challenge")

with open(REPO_ROOT / "reports" / "v2_0" / "phase_00" / "raw_inventory_public_test.json", "r", encoding="utf-8") as f:
    data = json.load(f)

print(f"Total Public Test Files: {data['total_files']}")
print(f"Total Tables / Sheets: {data['total_tables_sheets']}")
print(f"Total Rows: {data['total_rows']}")
print("\nPer store breakdown:")
for sid, files in data["catalog"].items():
    st_files = len(files)
    st_sheets = sum(f.get("sheets_or_tables", 0) for f in files.values())
    st_rows = 0
    for f in files.values():
        if "rows" in f:
            st_rows += f["rows"]
        elif "sheet_counts" in f:
            st_rows += sum(v for v in f["sheet_counts"].values() if isinstance(v, int))
        elif "table_counts" in f:
            st_rows += sum(v for v in f["table_counts"].values() if isinstance(v, int))
    print(f"  {sid}: {st_files} files, {st_sheets} tables/sheets, {st_rows:,} rows")
