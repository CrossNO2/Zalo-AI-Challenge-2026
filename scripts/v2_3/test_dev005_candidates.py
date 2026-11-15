# -*- coding: utf-8 -*-
"""
Test dev_005 candidates on Silver slv_dev_005_orders_all
"""
import sys
import sqlite3

sys.stdout.reconfigure(encoding="utf-8")

conn = sqlite3.connect("file:data/v2_1/canonical_v2_1.db?mode=ro", uri=True)
cur = conn.cursor()

# 1. q_6cd986ac9717: Số đơn huỷ th2/2025?
cur.execute("""
    SELECT COUNT(DISTINCT [Mã đơn hàng])
    FROM slv_dev_005_orders_all
    WHERE [Ngày đặt hàng] LIKE '2025-02%'
      AND [Trạng thái đơn hàng] IN ('hủy', 'Đã huỷ')
""")
slv_cancel_feb25 = cur.fetchone()[0]

# 2. q_cc69cb411f24: có bao nhiêu đơn huỷ trong th10/2025
cur.execute("""
    SELECT COUNT(DISTINCT [Mã đơn hàng])
    FROM slv_dev_005_orders_all
    WHERE [Ngày đặt hàng] LIKE '2025-10%'
      AND [Trạng thái đơn hàng] IN ('hủy', 'Đã huỷ')
""")
slv_cancel_oct25 = cur.fetchone()[0]

# 3. q_5b50ea8b0bae: Tiền bán Savi Losartan 50mg hộp 3 vỉ x 10 viên tháng 2/2025 là bao nhiêu?
cur.execute("""
    SELECT ROUND(SUM(CAST([Tổng tiền] AS REAL)), 0)
    FROM slv_dev_005_orders_all
    WHERE [Ngày đặt hàng] LIKE '2025-02%'
      AND [Trạng thái đơn hàng] IN ('ok', 'Đã giao')
      AND [Tên sản phẩm] LIKE '%Savi Losartan 50mg%'
""")
slv_losartan_feb25 = cur.fetchone()[0]

# 4. q_69cc1e2a87ca: Tháng 3/2025 có mấy ngày doanh thu đạt 10.000.000 đồng trở lên?
cur.execute("""
    SELECT COUNT(*) FROM (
        SELECT [Ngày đặt hàng], SUM(CAST([Tổng tiền] AS REAL)) as daily_rev
        FROM slv_dev_005_orders_all
        WHERE [Ngày đặt hàng] LIKE '2025-03%'
          AND [Trạng thái đơn hàng] IN ('ok', 'Đã giao')
        GROUP BY [Ngày đặt hàng]
        HAVING daily_rev >= 10000000
    )
""")
slv_days_mar25 = cur.fetchone()[0]

# 5. q_a010ef0a217f: Tháng 3/2026 có bao nhiêu bữa doanh thu của tiệm đạt từ 11 củ trở lên?
cur.execute("""
    SELECT COUNT(*) FROM (
        SELECT [Ngày đặt hàng], SUM(CAST([Tổng tiền] AS REAL)) as daily_rev
        FROM slv_dev_005_orders_all
        WHERE [Ngày đặt hàng] LIKE '2026-03%'
          AND [Trạng thái đơn hàng] IN ('ok', 'Đã giao')
        GROUP BY [Ngày đặt hàng]
        HAVING daily_rev >= 11000000
    )
""")
slv_days_mar26 = cur.fetchone()[0]

# 6. q_c8c553b90c18: T3/2026 có mấy đơn tiền hàng từ 42.000 đồng trở lên z?
cur.execute("""
    SELECT COUNT(*) FROM (
        SELECT [Mã đơn hàng], SUM(CAST([Tổng tiền] AS REAL)) as ord_total
        FROM slv_dev_005_orders_all
        WHERE [Ngày đặt hàng] LIKE '2026-03%'
          AND [Trạng thái đơn hàng] IN ('ok', 'Đã giao')
        GROUP BY [Mã đơn hàng]
        HAVING ord_total >= 42000
    )
""")
slv_high_ord_mar26 = cur.fetchone()[0]

print("Silver dev_005 results:")
print(f"  q_6cd986ac9717 (cancelled Feb 2025)       : {slv_cancel_feb25}")
print(f"  q_cc69cb411f24 (cancelled Oct 2025)       : {slv_cancel_oct25}")
print(f"  q_5b50ea8b0bae (Savi Losartan Feb 2025)   : {slv_losartan_feb25}")
print(f"  q_69cc1e2a87ca (days >= 10M Mar 2025)     : {slv_days_mar25}")
print(f"  q_a010ef0a217f (days >= 11M Mar 2026)     : {slv_days_mar26}")
print(f"  q_c8c553b90c18 (orders >= 42k Mar 2026)   : {slv_high_ord_mar26}")
