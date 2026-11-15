import os
import sys
import sqlite3

sys.stdout.reconfigure(encoding="utf-8")
os.chdir(r"D:\Github\Zalo AI Challenge")

conn = sqlite3.connect("file:data/v2_1/canonical_v2_1.db?mode=ro", uri=True)
cur = conn.cursor()

print("slv_dev_002_orders_all distinct status:")
print(cur.execute("SELECT DISTINCT [Trạng thái đơn hàng] FROM slv_dev_002_orders_all").fetchall())

print("slv_dev_004_sales_order_items schema and status:")
print([c[1] for c in cur.execute("PRAGMA table_info(slv_dev_004_sales_order_items)").fetchall()])

print("slv_dev_005_orders_all schema and status:")
print([c[1] for c in cur.execute("PRAGMA table_info(slv_dev_005_orders_all)").fetchall()])
