import sys, sqlite3, openpyxl
sys.stdout.reconfigure(encoding="utf-8")

conn = sqlite3.connect("colab_submission_pack/public_test_inference.db")
cur = conn.cursor()
cur.execute("SELECT [Mã đơn hàng] FROM dev_001_so_chi_tiet_ban_hang_sheet1 WHERE [Ngày] = '2025-11-01'")
orders_sql = [r[0] for r in cur.fetchall()]
print(f"Total order items in SQL for 2025-11-01: {len(orders_sql)}")
print(f"Distinct orders: {len(set(orders_sql))}")
print(f"Sample order IDs in SQL: {orders_sql[:5]} ... {orders_sql[-5:]}")
