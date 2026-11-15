import sys, os, csv
from pathlib import Path
import openpyxl

sys.stdout.reconfigure(encoding="utf-8")

REPO_ROOT = Path(r"D:\Github\Zalo AI Challenge")
DATA_DIR = REPO_ROOT / "public_test" / "public_test" / "data"

for b in ["dev_007", "dev_008"]:
    b_path = DATA_DIR / b
    print(f"\n==================== {b} ====================")
    for f in b_path.iterdir():
        if f.name.endswith(".md"): continue
        print(f"\nFile: {f.name} ({f.stat().st_size:,} bytes)")
        if f.suffix == ".csv":
            with open(f, encoding="utf-8-sig") as fp:
                r = csv.reader(fp)
                hdr = next(r)
                row_cnt = 1 + sum(1 for _ in fp)
                print(f"  Rows: {row_cnt:,}, Cols: {len(hdr)}")
                print(f"  Header: {hdr[:10]}...")
        elif f.suffix == ".xlsx":
            wb = openpyxl.load_workbook(f, read_only=True)
            print(f"  Sheets: {wb.sheetnames}")
            for sname in wb.sheetnames:
                ws = wb[sname]
                rows = list(ws.iter_rows(values_only=True))
                print(f"  Sheet '{sname}': {len(rows):,} rows")
                if rows:
                    print(f"    Row 1: {rows[0][:8]}")
                    if len(rows) > 1:
                        print(f"    Row 2: {rows[1][:8]}")
