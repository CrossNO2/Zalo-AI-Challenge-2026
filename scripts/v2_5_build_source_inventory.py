import sys
import hashlib
from pathlib import Path
import pandas as pd

sys.stdout.reconfigure(encoding="utf-8")

def get_sha256(filepath):
    h = hashlib.sha256()
    with open(filepath, "rb") as f:
        while chunk := f.read(65536):
            h.update(chunk)
    return h.hexdigest()

files_info = []

# dev_007
d7_dir = Path("public_test/public_test/data/dev_007")
for fname in ["chi_tiet_hoa_don.csv", "danh_muc_hang.csv", "chi_tiet_nhap_hang.csv"]:
    p = d7_dir / fname
    size = p.stat().st_size
    sha = get_sha256(p)
    df = pd.read_csv(p, low_memory=False)
    rows, cols = df.shape
    null_cells = df.isna().sum().sum()
    total_cells = rows * cols
    null_pct = round(null_cells / total_cells * 100, 2)
    
    summary_rows = 0
    tx_rows = rows
    if fname == "chi_tiet_hoa_don.csv":
        summary_rows = (df['Mã bill'].isna() | (df['Mã bill'].astype(str).str.strip() == "")).sum()
        tx_rows = rows - summary_rows
        
    files_info.append({
        "business_id": "dev_007",
        "file_name": fname,
        "file_path": str(p).replace("\\", "/"),
        "file_size_bytes": size,
        "sha256": sha,
        "file_format": "CSV",
        "sheet_name": "N/A",
        "total_rows": rows,
        "total_columns": cols,
        "null_percentage": null_pct,
        "summary_rows_count": summary_rows,
        "transaction_rows_count": tx_rows,
        "primary_key_candidate": "Mã SKU" if "danh_muc" in fname else ("Mã phiếu nhập + STT" if "nhap_hang" in fname else "Mã bill + No.")
    })

# dev_008
d8_dir = Path("public_test/public_test/data/dev_008")
for fname in ["DanhMucHang.xlsx", "ChiTietNhapHang.xlsx", "ChiTietHoaDon_1.xlsx", "ChiTietHoaDon_2.xlsx"]:
    p = d8_dir / fname
    size = p.stat().st_size
    sha = get_sha256(p)
    df = pd.read_excel(p)
    rows, cols = df.shape
    null_cells = df.isna().sum().sum()
    total_cells = rows * cols
    null_pct = round(null_cells / total_cells * 100, 2)
    
    summary_rows = 0
    tx_rows = rows
    if "ChiTietHoaDon" in fname:
        summary_rows = (df['Bill'].isna() | (df['Bill'].astype(str).str.strip() == "") | (~df['Bill'].astype(str).str.startswith("ORD"))).sum()
        tx_rows = rows - summary_rows
        
    files_info.append({
        "business_id": "dev_008",
        "file_name": fname,
        "file_path": str(p).replace("\\", "/"),
        "file_size_bytes": size,
        "sha256": sha,
        "file_format": "Excel",
        "sheet_name": "Sheet1",
        "total_rows": rows,
        "total_columns": cols,
        "null_percentage": null_pct,
        "summary_rows_count": summary_rows,
        "transaction_rows_count": tx_rows,
        "primary_key_candidate": "Mã sản phẩm bán" if "DanhMuc" in fname else ("Mã phiếu nhập + STT" if "NhapHang" in fname else "Bill + Số dòng")
    })

df_out = pd.DataFrame(files_info)
Path("reports/v2_5").mkdir(parents=True, exist_ok=True)
df_out.to_csv("reports/v2_5/WP3_SOURCE_INVENTORY.csv", index=False, encoding="utf-8")
print("Saved WP3_SOURCE_INVENTORY.csv successfully:")
print(df_out[["business_id", "file_name", "total_rows", "summary_rows_count", "transaction_rows_count"]])
