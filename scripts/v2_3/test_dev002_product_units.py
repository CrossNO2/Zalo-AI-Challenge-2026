# -*- coding: utf-8 -*-
import sys
import sqlite3
import openpyxl
import re

sys.stdout.reconfigure(encoding="utf-8")

conn = sqlite3.connect("file:data/v2_1/canonical_v2_1.db?mode=ro", uri=True)
cur = conn.cursor()

# 1. q_b2bbe9c1e9fc: Tháng 2/2025 bán ra bao nhiêu ly Cà phê sữa (M)?
cur.execute("""
    SELECT [Tên sản phẩm], [Số lượng sản phẩm]
    FROM slv_dev_002_orders_all
    WHERE [Ngày đặt hàng] LIKE '2025-02%'
      AND [Trạng thái đơn hàng] = 'Đã hoàn thành'
      AND [Tên sản phẩm] LIKE '%Cà phê sữa (M)%'
""")
rows = cur.fetchall()
slv_qty = 0
for r in rows:
    # parse number from '1 ly', 1, etc.
    q_str = re.sub(r"[^\d]", "", str(r[1]))
    if q_str: slv_qty += int(q_str)
print(f"Silver Cà phê sữa (M) 2025-02: {slv_qty} (from {len(rows)} lines)")

# Raw Excel check
wb = openpyxl.load_workbook("public_test/public_test/data/dev_002/BanHang_T2_2025.xlsx", data_only=True)
ws = wb["DonHang_ChiTiet"]
raw_qty = 0
raw_lines = 0
for r in ws.iter_rows(min_row=5, values_only=True):
    pname, q_val, status = r[4], r[5], r[2]
    if status == "Đã hoàn thành" and pname and "cà phê sữa (m)" in str(pname).lower():
        q_str = re.sub(r"[^\d]", "", str(q_val))
        if q_str:
            raw_qty += int(q_str)
            raw_lines += 1

print(f"Raw Excel Cà phê sữa (M) 2025-02: {raw_qty} (from {raw_lines} lines)")
print(f"Agreement: {slv_qty == raw_qty}")

# 2. q_dec759a2f085: Tháng 4/2026 bán ra bao nhiêu ly Latte (M)?
cur.execute("""
    SELECT [Tên sản phẩm], [Số lượng sản phẩm]
    FROM slv_dev_002_orders_all
    WHERE [Ngày đặt hàng] LIKE '2026-04%'
      AND [Trạng thái đơn hàng] = 'Đã hoàn thành'
      AND [Tên sản phẩm] LIKE '%Latte (M)%'
""")
rows = cur.fetchall()
slv_latte = 0
for r in rows:
    q_str = re.sub(r"[^\d]", "", str(r[1]))
    if q_str: slv_latte += int(q_str)
print(f"\nSilver Latte (M) 2026-04: {slv_latte} (from {len(rows)} lines)")

wb = openpyxl.load_workbook("public_test/public_test/data/dev_002/BanHang_T4_2026.xlsx", data_only=True)
ws = wb["DonHang_ChiTiet"]
raw_latte = 0
raw_latte_lines = 0
for r in ws.iter_rows(min_row=5, values_only=True):
    pname, q_val, status = r[4], r[5], r[2]
    if status == "Đã hoàn thành" and pname and "latte (m)" in str(pname).lower():
        q_str = re.sub(r"[^\d]", "", str(q_val))
        if q_str:
            raw_latte += int(q_str)
            raw_latte_lines += 1

print(f"Raw Excel Latte (M) 2026-04: {raw_latte} (from {raw_latte_lines} lines)")
print(f"Agreement: {slv_latte == raw_latte}")
