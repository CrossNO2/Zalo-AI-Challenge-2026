import os
import sys
import sqlite3

sys.stdout.reconfigure(encoding="utf-8")
os.chdir(r"D:\Github\Zalo AI Challenge")

conn = sqlite3.connect("file:data/v2_1/canonical_v2_1.db?mode=ro", uri=True)
cur = conn.cursor()

print("=== CHECKING DEV_002, DEV_004, DEV_005 ===")
# dev_002
# q_585664a97754: "Hôm qua có mấy đơn rứa?" as_of: 2025-11-02 -> date 2025-11-01
print("dev_002 schema:", [c[1] for c in cur.execute("PRAGMA table_info(slv_dev_002_orders_all)").fetchall()])
r_585 = cur.execute("SELECT COUNT(DISTINCT order_id) FROM slv_dev_002_orders_all WHERE order_date = '2025-11-01' AND order_status IN ('Hoàn thành', 'đã xong')").fetchone()[0]
print(f"q_585664a97754: computed={r_585}, sub=135")

# q_9b5377726889: "Quý 2/2025 quán có mấy đơn rứa?" (4, 5, 6 / 2025)
r_9b5 = cur.execute("SELECT COUNT(DISTINCT order_id) FROM slv_dev_002_orders_all WHERE order_date >= '2025-04-01' AND order_date <= '2025-06-30' AND order_status IN ('Hoàn thành', 'đã xong')").fetchone()[0]
print(f"q_9b5377726889: computed={r_9b5}, sub=9935")

# dev_004
# q_617cccfd98d1: "Hồi T3/2025 bị huỷ mấy đơn vậy?"
print("\ndev_004 schema:", [c[1] for c in cur.execute("PRAGMA table_info(slv_dev_004_sales_order_items)").fetchall()])
r_617 = cur.execute("SELECT COUNT(DISTINCT order_id) FROM slv_dev_004_sales_order_items WHERE order_date LIKE '2025-03%' AND order_status IN ('khách hủy', 'Đã hủy đơn')").fetchone()[0]
print(f"q_617cccfd98d1: computed={r_617}, sub=12")

# dev_005
# q_6cd986ac9717: "Số đơn huỷ th2/2025?"
print("\ndev_005 schema:", [c[1] for c in cur.execute("PRAGMA table_info(slv_dev_005_orders_all)").fetchall()])
r_6cd = cur.execute("SELECT COUNT(DISTINCT order_id) FROM slv_dev_005_orders_all WHERE order_date LIKE '2025-02%' AND order_status IN ('khách hủy', 'Đã hủy đơn')").fetchone()[0]
print(f"q_6cd986ac9717: computed={r_6cd}, sub=20")

# q_cc69cb411f24: "có bao nhiêu đơn huỷ trong th10/2025"
r_cc6 = cur.execute("SELECT COUNT(DISTINCT order_id) FROM slv_dev_005_orders_all WHERE order_date LIKE '2025-10%' AND order_status IN ('khách hủy', 'Đã hủy đơn')").fetchone()[0]
print(f"q_cc69cb411f24: computed={r_cc6}, sub=27")
