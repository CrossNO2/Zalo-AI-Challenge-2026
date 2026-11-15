# -*- coding: utf-8 -*-
import sys
import csv
import re
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")

REPO_ROOT = Path(r"D:\Github\Zalo AI Challenge")
DATA_DIR = REPO_ROOT / "public_test" / "public_test" / "data" / "dev_010"

# Load products
products = {}
with open(DATA_DIR / "san_pham.csv", encoding="utf-8-sig") as f:
    for r in csv.DictReader(f):
        products[r["Mã vạch"]] = r["ten_hang"]

# Find matching products
p_gang_tay = [code for code, name in products.items() if "găng tay tất chân sơ sinh set 3 đôi" in name.lower()]
p_dnee = [code for code, name in products.items() if "d-nee 3000ml" in name.lower()]
print(f"Găng tay codes: {p_gang_tay}")
print(f"D-nee codes: {p_dnee}")

# Load orders with completion status and date
orders = {}
with open(DATA_DIR / "don_hang.csv", encoding="utf-8-sig") as f:
    for r in csv.DictReader(f):
        if str(r["Số CT"]).startswith("ORD"):
            orders[r["Số CT"]] = (r["Date"], r["Xử lý"])

# Load details
rev_gang_tay_jan26 = 0
rev_dnee_sep25 = 0

def parse_val(v):
    if v is None: return 0.0
    if isinstance(v, (int, float)): return float(v)
    s = re.sub(r"[^\d]", "", str(v).replace(".", "").replace(",", ""))
    return float(s) if s else 0.0

with open(DATA_DIR / "chi_tiet_don.csv", encoding="utf-8-sig") as f:
    for r in csv.DictReader(f):
        bill = r["Mã bill"]
        pcode = r["Mã H.hóa"]
        amount = parse_val(r["Cộng"]) # 'Cộng' is the line total in chi_tiet_don
        
        if bill in orders:
            dt, status = orders[bill]
            if status == "completed":
                if pcode in p_gang_tay and dt.startswith("2026-01"):
                    rev_gang_tay_jan26 += amount
                if pcode in p_dnee and dt.startswith("2025-09"):
                    rev_dnee_sep25 += amount

print(f"q_2f1be262f623 (Găng tay Jan 2026): {round(rev_gang_tay_jan26)}")
print(f"q_427b79554ed7 (D-nee Sep 2025): {round(rev_dnee_sep25)}")
