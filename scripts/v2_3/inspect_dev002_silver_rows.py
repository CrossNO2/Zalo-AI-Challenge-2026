# -*- coding: utf-8 -*-
import sys
import sqlite3

sys.stdout.reconfigure(encoding="utf-8")

conn = sqlite3.connect("file:data/v2_1/canonical_v2_1.db?mode=ro", uri=True)
cur = conn.cursor()

cur.execute("""
    SELECT _source_table, [Mã đơn hàng], [Ngày đặt hàng], [Tên sản phẩm], [Số lượng sản phẩm], [Giá sản phẩm], [Tổng tiền]
    FROM slv_dev_002_orders_all
    WHERE [Ngày đặt hàng] LIKE '2025-05%'
    LIMIT 15
""")
for r in cur.fetchall():
    print(r)

# Check distinct _source_table for dev_002 2025-05
cur.execute("""
    SELECT DISTINCT _source_table, COUNT(*)
    FROM slv_dev_002_orders_all
    WHERE [Ngày đặt hàng] LIKE '2025-05%'
    GROUP BY _source_table
""")
print("\nSource tables for 2025-05:")
for r in cur.fetchall():
    print(" ", r)
