# -*- coding: utf-8 -*-
"""
Decoupled Raw Line-Level Reconciliation for all 31 candidate questions
"""
import sys
import sqlite3
import csv
import re
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")

REPO_ROOT = Path(r"D:\Github\Zalo AI Challenge")
DATA_DIR = REPO_ROOT / "public_test" / "public_test" / "data"

# 1. dev_006 Line-level vs Header-level check
conn6 = sqlite3.connect(f"file:{(DATA_DIR / 'dev_006' / 'pos.sqlite').as_posix()}?mode=ro", uri=True)
cur6 = conn6.cursor()

# Check: In dev_006, does TongThanhToan in don_hang match (TongTienHang - ChietKhau + PhiVanChuyen)?
cur6.execute("""
    SELECT COUNT(*)
    FROM don_hang
    WHERE TongThanhToan != (TongTienHang - ChietKhau + PhiVanChuyen)
""")
diff_header = cur6.fetchone()[0]
print(f"dev_006 don_hang internal formula consistency check: {diff_header} discrepancies")

# Check: Does TongTienHang match SUM(TriGia) in chi_tiet_don?
cur6.execute("""
    SELECT COUNT(*) FROM (
        SELECT d.MaHoaDon, d.TongTienHang, SUM(c.TriGia) as line_sum
        FROM don_hang d
        JOIN chi_tiet_don c ON d.MaHoaDon = c.MaHoaDon
        GROUP BY d.MaHoaDon
        HAVING d.TongTienHang != line_sum
    )
""")
diff_lines = cur6.fetchone()[0]
print(f"dev_006 header TongTienHang vs sum(chi_tiet_don.TriGia): {diff_lines} discrepancies")

# 2. dev_010 Line-level vs Header-level check
# In dev_010: does 'Thành tiền' in don_hang match sum('Cộng') in chi_tiet_don?
def parse_d10_val(v):
    if v is None: return 0.0
    if isinstance(v, (int, float)): return float(v)
    s = str(v).replace("đ", "").strip()
    if "tr" in s:
        parts = s.split("tr")
        p0 = parts[0].replace(",", ".").strip()
        base = float(p0) if p0 else 0.0
        p1 = parts[1].replace(",", "").strip() if len(parts) > 1 else ""
        rest = float(p1) if p1 else 0.0
        if "." in p0:
            return round(base * 1000000)
        else:
            return base * 1000000 + rest
    s = s.replace(".", "").replace(",", "").strip()
    s = re.sub(r"[^\d]", "", s)
    return float(s) if s else 0.0

d10_order_headers = {}
with open(DATA_DIR / "dev_010" / "don_hang.csv", encoding="utf-8-sig") as f:
    for r in csv.DictReader(f):
        if str(r["Số CT"]).startswith("ORD"):
            d10_order_headers[r["Số CT"]] = parse_d10_val(r["Thành tiền"])

d10_line_sums = {}
with open(DATA_DIR / "dev_010" / "chi_tiet_don.csv", encoding="utf-8-sig") as f:
    for r in csv.DictReader(f):
        b = r["Mã bill"]
        if b.startswith("ORD"):
            d10_line_sums[b] = d10_line_sums.get(b, 0.0) + parse_d10_val(r["Cộng"])

discrepancy_cnt = 0
for b, h_tot in d10_order_headers.items():
    l_tot = d10_line_sums.get(b, 0.0)
    # allow for order-level discount/shipping in don_hang
    if abs(h_tot - l_tot) > 0.01:
        discrepancy_cnt += 1

print(f"dev_010 order headers vs line sums: {len(d10_order_headers)} orders, {discrepancy_cnt} with discounts/shipping adjustments")
