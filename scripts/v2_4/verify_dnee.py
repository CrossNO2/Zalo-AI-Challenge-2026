import sys, csv, re
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
DATA_DIR = Path(r"D:\Github\Zalo AI Challenge\public_test\public_test\data\dev_010")

def parse_val(v):
    if v is None: return 0.0
    s = re.sub(r"[^\d]", "", str(v))
    return float(s) if s else 0.0

# Completed order IDs
completed_orders = set()
with open(DATA_DIR / "don_hang.csv", encoding="utf-8-sig") as f:
    for r in csv.DictReader(f):
        if str(r.get("Số CT", "")).startswith("ORD"):
            if r.get("Date", "").startswith("2025-09") and r.get("Xử lý", "") == "completed":
                completed_orders.add(r["Số CT"])

# Sum D-nee 3000ml
dnee_tot = 0.0
with open(DATA_DIR / "chi_tiet_don.csv", encoding="utf-8-sig") as f:
    for r in csv.DictReader(f):
        if r.get("Mã bill") in completed_orders:
            name = r.get("Tên sản phẩm", "")
            if "d-nee" in name.lower() and "3000" in name:
                dnee_tot += parse_val(r.get("Cộng", 0))

print(f"D-nee 3000ml Sep 2025 completed revenue: {round(dnee_tot)}")
