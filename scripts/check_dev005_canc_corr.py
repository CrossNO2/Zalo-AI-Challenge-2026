import os
import sys
import sqlite3

sys.stdout.reconfigure(encoding="utf-8")
os.chdir(r"D:\Github\Zalo AI Challenge")

conn = sqlite3.connect("file:data/v2_1/canonical_v2_1.db?mode=ro", uri=True)
cur = conn.cursor()

# q_6cd986ac9717: Feb 2025
r_feb = cur.execute("""
    SELECT COUNT(DISTINCT [Mã đơn hàng]) 
    FROM slv_dev_005_orders_all 
    WHERE [Ngày đặt hàng] LIKE '2025-02%' 
      AND lower([Trạng thái đơn hàng]) LIKE '%hủy%' OR lower([Trạng thái đơn hàng]) LIKE '%huỷ%'
""").fetchone()[0]
print(f"dev_005 Feb 2025 cancelled: {r_feb}, submitted=20")

# With proper parentheses:
r_feb_corr = cur.execute("""
    SELECT COUNT(DISTINCT [Mã đơn hàng]) 
    FROM slv_dev_005_orders_all 
    WHERE [Ngày đặt hàng] LIKE '2025-02%' 
      AND (lower([Trạng thái đơn hàng]) LIKE '%hủy%' OR lower([Trạng thái đơn hàng]) LIKE '%huỷ%')
""").fetchone()[0]
print(f"dev_005 Feb 2025 cancelled (correct AND): {r_feb_corr}, submitted=20")

r_oct_corr = cur.execute("""
    SELECT COUNT(DISTINCT [Mã đơn hàng]) 
    FROM slv_dev_005_orders_all 
    WHERE [Ngày đặt hàng] LIKE '2025-10%' 
      AND (lower([Trạng thái đơn hàng]) LIKE '%hủy%' OR lower([Trạng thái đơn hàng]) LIKE '%huỷ%')
""").fetchone()[0]
print(f"dev_005 Oct 2025 cancelled (correct AND): {r_oct_corr}, submitted=27")
