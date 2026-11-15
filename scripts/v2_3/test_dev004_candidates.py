# -*- coding: utf-8 -*-
import sys
import sqlite3
import openpyxl

sys.stdout.reconfigure(encoding="utf-8")

conn = sqlite3.connect("file:data/v2_1/canonical_v2_1.db?mode=ro", uri=True)
cur = conn.cursor()

# 1. q_009187cd2960: Tháng 5/2026 bán ra bao nhiêu cây Ống PVC Bình Minh D50 cây 4m?
cur.execute("""
    SELECT SUM(quantity)
    FROM slv_dev_004_sales_order_items
    WHERE order_date LIKE '2026-05%'
      AND order_status IN ('Hoàn thành', 'Đã hoàn thành', 'đã xong')
      AND product_name LIKE '%Ống PVC Bình Minh D50 cây 4m%'
""")
slv_pvc50 = cur.fetchone()[0]

# 2. q_02feb595d6b7: Tháng 3/2026 bán ra bao nhiêu cây Ống PVC Bình Minh D32 cây 4m?
cur.execute("""
    SELECT SUM(quantity)
    FROM slv_dev_004_sales_order_items
    WHERE order_date LIKE '2026-03%'
      AND order_status IN ('Hoàn thành', 'Đã hoàn thành', 'đã xong')
      AND product_name LIKE '%Ống PVC Bình Minh D32 cây 4m%'
""")
slv_pvc32 = cur.fetchone()[0]

# 3. q_617cccfd98d1: Hồi T3/2025 bị huỷ mấy đơn vậy?
cur.execute("""
    SELECT COUNT(DISTINCT order_id)
    FROM slv_dev_004_sales_order_items
    WHERE order_date LIKE '2025-03%'
      AND order_status IN ('Huỷ đơn', 'Không giao được', 'hàng trả về', 'trả lại', 'Đã trả hàng', 'Đổi trả')
""")
slv_cancel_all = cur.fetchone()[0]

cur.execute("""
    SELECT COUNT(DISTINCT order_id)
    FROM slv_dev_004_sales_order_items
    WHERE order_date LIKE '2025-03%'
      AND order_status = 'Huỷ đơn'
""")
slv_cancel_huy = cur.fetchone()[0]

# 4. q_c03e79a805ac: Th9/2025 tiem tong doanh thu duoc bao nhieu vay?
cur.execute("""
    SELECT SUM(line_amount)
    FROM slv_dev_004_sales_order_items
    WHERE order_date LIKE '2025-09%'
      AND order_status IN ('Hoàn thành', 'Đã hoàn thành', 'đã xong')
""")
slv_rev_sep25 = cur.fetchone()[0]

# 5. q_f82dc784b8c9: 4/26 doanh thu đạt bao nhiêu ạ?
cur.execute("""
    SELECT SUM(line_amount)
    FROM slv_dev_004_sales_order_items
    WHERE order_date LIKE '2026-04%'
      AND order_status IN ('Hoàn thành', 'Đã hoàn thành', 'đã xong')
""")
slv_rev_apr26 = cur.fetchone()[0]

# 6. q_ab1417ed8c1b: Tháng 5/2026 có bao nhiêu đơn hàng có doanh thu từ 1.800.000 đồng trở lên?
cur.execute("""
    SELECT COUNT(*) FROM (
        SELECT order_id, SUM(line_amount) as total
        FROM slv_dev_004_sales_order_items
        WHERE order_date LIKE '2026-05%'
          AND order_status IN ('Hoàn thành', 'Đã hoàn thành', 'đã xong')
        GROUP BY order_id
        HAVING total >= 1800000
    )
""")
slv_high_val = cur.fetchone()[0]

print(f"Silver results for dev_004:")
print(f"  PVC D50 (2026-05)     : {slv_pvc50}")
print(f"  PVC D32 (2026-03)     : {slv_pvc32}")
print(f"  Cancelled (Huỷ đơn)   : {slv_cancel_huy}")
print(f"  Cancelled (All return): {slv_cancel_all}")
print(f"  Rev Sep 2025          : {slv_rev_sep25}")
print(f"  Rev Apr 2026          : {slv_rev_apr26}")
print(f"  High Val Orders >=1.8M: {slv_high_val}")

# Now raw check directly on SoBanHang.xlsx
wb = openpyxl.load_workbook("public_test/public_test/data/dev_004/SoBanHang.xlsx", data_only=True)
print("\nSheets in dev_004 SoBanHang.xlsx:", len(wb.sheetnames))
