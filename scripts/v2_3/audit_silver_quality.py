# -*- coding: utf-8 -*-
"""
Audit Silver data quality, order statuses, date formats, and summary row presence
"""
import sys
import sqlite3
from collections import Counter

sys.stdout.reconfigure(encoding="utf-8")

db_path = "data/v2_1/canonical_v2_1.db"
conn = sqlite3.connect(f"file:{db_path}?mode=ro", uri=True)
cur = conn.cursor()

# 1. Check order statuses for dev_001
print("--- dev_001 order_status values ---")
cur.execute("SELECT order_status, COUNT(*) FROM slv_dev_001_sales GROUP BY order_status")
for r in cur.fetchall():
    print(f"  {r[0]}: {r[1]}")

# 2. Check dev_002
print("\n--- dev_002 Trạng thái đơn hàng values ---")
cur.execute("SELECT [Trạng thái đơn hàng], COUNT(*) FROM slv_dev_002_orders_all GROUP BY [Trạng thái đơn hàng]")
for r in cur.fetchall():
    print(f"  {r[0]}: {r[1]}")

# Check summary rows in dev_002
cur.execute("SELECT COUNT(*) FROM slv_dev_002_orders_all WHERE [Mã đơn hàng] LIKE '%tổng%' OR [Tên sản phẩm] LIKE '%tổng%' OR [Mã đơn hàng] LIKE '%cộng%'")
print(f"  dev_002 summary rows check: {cur.fetchone()[0]}")

# 3. Check dev_004
print("\n--- dev_004 order_status values ---")
cur.execute("SELECT order_status, COUNT(*) FROM slv_dev_004_sales_order_items GROUP BY order_status")
for r in cur.fetchall():
    print(f"  {r[0]}: {r[1]}")

# Check summary rows in dev_004
cur.execute("SELECT COUNT(*) FROM slv_dev_004_sales_order_items WHERE order_id LIKE '%tổng%' OR product_name LIKE '%tổng%' OR order_id LIKE '%cộng%'")
print(f"  dev_004 summary rows check: {cur.fetchone()[0]}")

# 4. Check dev_005
print("\n--- dev_005 Trạng thái đơn hàng values ---")
cur.execute("SELECT [Trạng thái đơn hàng], COUNT(*) FROM slv_dev_005_orders_all GROUP BY [Trạng thái đơn hàng]")
for r in cur.fetchall():
    print(f"  {r[0]}: {r[1]}")

# Check summary rows in dev_005
cur.execute("SELECT COUNT(*) FROM slv_dev_005_orders_all WHERE [Mã đơn hàng] LIKE '%tổng%' OR [Tên sản phẩm] LIKE '%tổng%' OR [Mã đơn hàng] LIKE '%cộng%'")
print(f"  dev_005 summary rows check: {cur.fetchone()[0]}")
