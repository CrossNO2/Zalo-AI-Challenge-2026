import os
import sys
import sqlite3

sys.stdout.reconfigure(encoding="utf-8")
os.chdir(r"D:\Github\Zalo AI Challenge")

conn = sqlite3.connect("file:data/v2_1/canonical_v2_1.db?mode=ro", uri=True)
cur = conn.cursor()

print("dev_005 status value counts:")
for row in cur.execute("SELECT [Trạng thái đơn hàng], COUNT(*) FROM slv_dev_005_orders_all GROUP BY [Trạng thái đơn hàng]").fetchall():
    print(" ", row)

print("\nSample dates in dev_005:")
for row in cur.execute("SELECT DISTINCT [Ngày đặt hàng] FROM slv_dev_005_orders_all LIMIT 5").fetchall():
    print(" ", row)
