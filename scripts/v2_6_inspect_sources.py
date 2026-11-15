import sys
import openpyxl
import pandas as pd
from pathlib import Path
import hashlib

sys.stdout.reconfigure(encoding="utf-8")

def get_sha256(filepath):
    h = hashlib.sha256()
    with open(filepath, "rb") as f:
        while chunk := f.read(65536):
            h.update(chunk)
    return h.hexdigest()

print("=== AUDITING DEV_012 FILES ===")
d12_dir = Path("public_test/public_test/data/dev_012")
for f in ["DanhSachTho.xlsx", "SoSuaXe.xlsx"]:
    p = d12_dir / f
    wb = openpyxl.load_workbook(p, read_only=True)
    print(f"\nFile: {f} ({p.stat().st_size:,} bytes) | SHA256: {get_sha256(p)[:12]}...")
    print(f"Sheets ({len(wb.sheetnames)}): {wb.sheetnames}")
    for sname in wb.sheetnames[:3]:
        df = pd.read_excel(p, sheet_name=sname)
        print(f"  Sheet '{sname}': {len(df)} rows, {len(df.columns)} cols -> {list(df.columns)}")
    if len(wb.sheetnames) > 3:
        print(f"  ... (and {len(wb.sheetnames) - 3} more sheets)")
    wb.close()

print("\n=== AUDITING DEV_014 FILES ===")
d14_dir = Path("public_test/public_test/data/dev_014")
for f in ["SoBanHang.xlsx", "ThuMayCu.xlsx", "SoNo.xlsx"]:
    p = d14_dir / f
    wb = openpyxl.load_workbook(p, read_only=True)
    print(f"\nFile: {f} ({p.stat().st_size:,} bytes) | SHA256: {get_sha256(p)[:12]}...")
    print(f"Sheets ({len(wb.sheetnames)}): {wb.sheetnames}")
    for sname in wb.sheetnames:
        df = pd.read_excel(p, sheet_name=sname)
        print(f"  Sheet '{sname}': {len(df)} rows, {len(df.columns)} cols -> {list(df.columns)}")
    wb.close()

