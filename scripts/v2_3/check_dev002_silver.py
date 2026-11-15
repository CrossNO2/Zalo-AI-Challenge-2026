# -*- coding: utf-8 -*-
import sys
import sqlite3

sys.stdout.reconfigure(encoding="utf-8")

conn = sqlite3.connect("file:data/v2_1/canonical_v2_1.db?mode=ro", uri=True)
cur = conn.cursor()

cur.execute("SELECT COUNT(*) FROM slv_dev_002_orders_all WHERE [Mã đơn hàng] LIKE '%TỔNG%'")
print("TỔNG rows in slv_dev_002_orders_all:", cur.fetchone()[0])

cur.execute("SELECT COUNT(*) FROM slv_dev_002_orders_all WHERE [Mã đơn hàng] LIKE '%CỘNG%'")
print("CỘNG rows in slv_dev_002_orders_all:", cur.fetchone()[0])

cur.execute("SELECT COUNT(*) FROM slv_dev_002_orders_all")
print("Total rows in slv_dev_002_orders_all:", cur.fetchone()[0])

cur.execute("SELECT DISTINCT [Mã đơn hàng] FROM slv_dev_002_orders_all WHERE [Mã đơn hàng] NOT LIKE 'ORD%'")
non_ord = cur.fetchall()
print(f"Non-ORD order ids: {len(non_ord)}")
for r in non_ord[:10]:
    print(" ", r[0])
