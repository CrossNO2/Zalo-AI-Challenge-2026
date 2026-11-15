# -*- coding: utf-8 -*-
import sys
import sqlite3
import openpyxl
import re
from collections import defaultdict

sys.stdout.reconfigure(encoding="utf-8")

# 1. Silver check
conn = sqlite3.connect("file:data/v2_1/canonical_v2_1.db?mode=ro", uri=True)
cur = conn.cursor()

# 8/2025 >= 180k
cur.execute("""
    SELECT COUNT(*) FROM (
        SELECT order_id, SUM(line_total) as tot
        FROM slv_dev_001_sales
        WHERE order_date LIKE '2025-08%'
          AND order_status IN ('Hoàn thành', 'đã xong')
        GROUP BY order_id
        HAVING tot >= 180000
    )
""")
slv_aug = cur.fetchone()[0]

# 11/2025 >= 400k
cur.execute("""
    SELECT COUNT(*) FROM (
        SELECT order_id, SUM(line_total) as tot
        FROM slv_dev_001_sales
        WHERE order_date LIKE '2025-11%'
          AND order_status IN ('Hoàn thành', 'đã xong')
        GROUP BY order_id
        HAVING tot >= 400000
    )
""")
slv_nov = cur.fetchone()[0]

print(f"Silver dev_001 2025-08 orders >= 180k: {slv_aug}")
print(f"Silver dev_001 2025-11 orders >= 400k: {slv_nov}")

# 2. Raw check directly from So_chi_tiet_ban_hang.xlsx
wb = openpyxl.load_workbook("public_test/public_test/data/dev_001/So_chi_tiet_ban_hang.xlsx", data_only=True)
ws = wb.active

raw_aug_orders = defaultdict(float)
raw_nov_orders = defaultdict(float)

for idx, r in enumerate(ws.iter_rows(min_row=5, values_only=True), start=5):
    dt_val, oid, pname, unit, qty, price, amount, status = r[0], r[1], r[2], r[3], r[4], r[5], r[6], r[7]
    if pname and "cộng ngày" in str(pname).lower():
        continue
    if status not in ("Hoàn thành", "đã xong"):
        continue
    dt_str = ""
    if hasattr(dt_val, "strftime"):
        dt_str = dt_val.strftime("%Y-%m-%d")
    elif dt_val:
        parts = str(dt_val).split("/")
        if len(parts) == 3:
            dt_str = f"{parts[2]}-{parts[1].zfill(2)}-{parts[0].zfill(2)}"
        else:
            dt_str = str(dt_val)[:10]

    val = 0.0
    if amount is not None:
        if isinstance(amount, (int, float)):
            val = float(amount)
        else:
            s = re.sub(r"[^\d\.]", "", str(amount).replace(",", ""))
            if s: val = float(s)

    if dt_str.startswith("2025-08"):
        raw_aug_orders[str(oid)] += val
    elif dt_str.startswith("2025-11"):
        raw_nov_orders[str(oid)] += val

raw_aug_high = sum(1 for oid, tot in raw_aug_orders.items() if tot >= 180000)
raw_nov_high = sum(1 for oid, tot in raw_nov_orders.items() if tot >= 400000)

print(f"Raw dev_001 2025-08 orders >= 180k: {raw_aug_high}")
print(f"Raw dev_001 2025-11 orders >= 400k: {raw_nov_high}")
print(f"Agreement 2025-08: {slv_aug == raw_aug_high}")
print(f"Agreement 2025-11: {slv_nov == raw_nov_high}")
