import os
import sys
import sqlite3

sys.stdout.reconfigure(encoding="utf-8")
os.chdir(r"D:\Github\Zalo AI Challenge")

conn = sqlite3.connect("file:data/v2_1/canonical_v2_1.db?mode=ro", uri=True)
cur = conn.cursor()

# dev_002
# q_585664a97754: "Hôm qua có mấy đơn rứa?" as_of: 2025-11-02 -> 2025-11-01
r_585 = cur.execute("SELECT COUNT(DISTINCT [Mã đơn hàng]) FROM slv_dev_002_orders_all WHERE [Ngày đặt hàng] = '2025-11-01' AND [Trạng thái đơn hàng] = 'Đã hoàn thành'").fetchone()[0]
print(f"q_585664a97754 (dev_002): computed={r_585}, sub=135")

# q_9b5377726889: "Quý 2/2025 quán có mấy đơn rứa?" (4, 5, 6 / 2025)
r_9b5 = cur.execute("SELECT COUNT(DISTINCT [Mã đơn hàng]) FROM slv_dev_002_orders_all WHERE [Ngày đặt hàng] >= '2025-04-01' AND [Ngày đặt hàng] <= '2025-06-30' AND [Trạng thái đơn hàng] = 'Đã hoàn thành'").fetchone()[0]
print(f"q_9b5377726889 (dev_002): computed={r_9b5}, sub=9935")

# q_b2bbe9c1e9fc: "Tháng 2/2025 bán ra bao nhiêu ly Cà phê sữa (M)?"
r_b2b = cur.execute("SELECT SUM([Số lượng sản phẩm]) FROM slv_dev_002_orders_all WHERE [Ngày đặt hàng] LIKE '2025-02%' AND [Tên sản phẩm] = 'Cà phê sữa (M)' AND [Trạng thái đơn hàng] = 'Đã hoàn thành'").fetchone()[0]
print(f"q_b2bbe9c1e9fc (dev_002): computed={r_b2b}, sub=246")

# q_dec759a2f085: "Tháng 4/2026 bán ra bao nhiêu ly Latte (M)?"
r_dec = cur.execute("SELECT SUM([Số lượng sản phẩm]) FROM slv_dev_002_orders_all WHERE [Ngày đặt hàng] LIKE '2026-04%' AND [Tên sản phẩm] = 'Latte (M)' AND [Trạng thái đơn hàng] = 'Đã hoàn thành'").fetchone()[0]
print(f"q_dec759a2f085 (dev_002): computed={r_dec}, sub=229")

# dev_004
# q_02feb595d6b7: "Tháng 3/2026 bán ra bao nhiêu cây Ống PVC Bình Minh D32 cây 4m?"
r_02f = cur.execute("SELECT SUM(quantity) FROM slv_dev_004_sales_order_items WHERE order_date LIKE '2026-03%' AND product_name LIKE '%Ống PVC Bình Minh D32%' AND order_status IN ('Hoàn thành', 'đã xong')").fetchone()[0]
print(f"q_02feb595d6b7 (dev_004): computed={r_02f}, sub=69")

# q_617cccfd98d1: "Hồi T3/2025 bị huỷ mấy đơn vậy?"
r_617 = cur.execute("SELECT COUNT(DISTINCT order_id) FROM slv_dev_004_sales_order_items WHERE order_date LIKE '2025-03%' AND order_status IN ('Đã hủy', 'khách hủy', 'Đã hủy đơn')").fetchone()[0]
print(f"q_617cccfd98d1 (dev_004): computed={r_617}, sub=12")

# dev_005
# q_6cd986ac9717: "Số đơn huỷ th2/2025?"
r_6cd = cur.execute("SELECT COUNT(DISTINCT [Mã đơn hàng]) FROM slv_dev_005_orders_all WHERE [Ngày đặt hàng] LIKE '2025-02%' AND [Trạng thái đơn hàng] = 'Đã hủy'").fetchone()[0]
print(f"q_6cd986ac9717 (dev_005): computed={r_6cd}, sub=20")

# q_cc69cb411f24: "có bao nhiêu đơn huỷ trong th10/2025"
r_cc6 = cur.execute("SELECT COUNT(DISTINCT [Mã đơn hàng]) FROM slv_dev_005_orders_all WHERE [Ngày đặt hàng] LIKE '2025-10%' AND [Trạng thái đơn hàng] = 'Đã hủy'").fetchone()[0]
print(f"q_cc69cb411f24 (dev_005): computed={r_cc6}, sub=27")
