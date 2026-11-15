import sys
import hashlib
from pathlib import Path
import openpyxl
import pandas as pd

sys.stdout.reconfigure(encoding="utf-8")

def get_sha256(filepath):
    h = hashlib.sha256()
    with open(filepath, "rb") as f:
        while chunk := f.read(65536):
            h.update(chunk)
    return h.hexdigest()

inventory = []

# dev_012
d12_dir = Path("public_test/public_test/data/dev_012")
for fname in ["DanhSachTho.xlsx", "SoSuaXe.xlsx"]:
    p = d12_dir / fname
    size = p.stat().st_size
    sha = get_sha256(p)
    wb = openpyxl.load_workbook(p, read_only=True)
    sheets = wb.sheetnames
    
    total_r = 0
    total_c = 0
    null_cells = 0
    total_cells = 0
    
    for sname in sheets:
        header_idx = 1 if fname == "SoSuaXe.xlsx" else 0
        df = pd.read_excel(p, sheet_name=sname, header=header_idx)
        r, c = df.shape
        total_r += r
        total_c = max(total_c, c)
        null_cells += df.isna().sum().sum()
        total_cells += (r * c)
        
    wb.close()
    null_pct = round(null_cells / total_cells * 100, 2) if total_cells > 0 else 0.0
    
    inventory.append({
        "business_id": "dev_012",
        "file_name": fname,
        "file_path": str(p).replace("\\", "/"),
        "file_size_bytes": size,
        "sha256": sha,
        "file_format": "Excel",
        "sheet_count": len(sheets),
        "sheet_names": "; ".join(sheets),
        "total_rows": total_r,
        "total_columns": total_c,
        "null_percentage": null_pct,
        "primary_key_candidate": "Họ tên" if "Tho" in fname else "Sheet + Row / (Ngày + Xe + Thợ)"
    })

# dev_014
d14_dir = Path("public_test/public_test/data/dev_014")
for fname in ["SoBanHang.xlsx", "ThuMayCu.xlsx", "SoNo.xlsx"]:
    p = d14_dir / fname
    size = p.stat().st_size
    sha = get_sha256(p)
    wb = openpyxl.load_workbook(p, read_only=True)
    sheets = wb.sheetnames
    
    total_r = 0
    total_c = 0
    null_cells = 0
    total_cells = 0
    
    for sname in sheets:
        header_idx = 1 if (fname == "SoBanHang.xlsx" and sname != "Ghi tắt") else 0
        df = pd.read_excel(p, sheet_name=sname, header=header_idx)
        r, c = df.shape
        total_r += r
        total_c = max(total_c, c)
        null_cells += df.isna().sum().sum()
        total_cells += (r * c)
        
    wb.close()
    null_pct = round(null_cells / total_cells * 100, 2) if total_cells > 0 else 0.0
    
    inventory.append({
        "business_id": "dev_014",
        "file_name": fname,
        "file_path": str(p).replace("\\", "/"),
        "file_size_bytes": size,
        "sha256": sha,
        "file_format": "Excel",
        "sheet_count": len(sheets),
        "sheet_names": "; ".join(sheets),
        "total_rows": total_r,
        "total_columns": total_c,
        "null_percentage": null_pct,
        "primary_key_candidate": "Ghi tắt / (Sheet + STT + Dòng)" if "BanHang" in fname else ("IMEI / (Ngày + Khách)" if "ThuMay" in fname else "Sheet + Row")
    })

df_inv = pd.DataFrame(inventory)
out_dir = Path("reports/v2_6")
out_dir.mkdir(parents=True, exist_ok=True)
out_file = out_dir / "WP4_SOURCE_INVENTORY.csv"
df_inv.to_csv(out_file, index=False, encoding="utf-8")
print(f"Saved {out_file} successfully:")
print(df_inv[["business_id", "file_name", "sheet_count", "total_rows", "total_columns", "null_percentage"]])

