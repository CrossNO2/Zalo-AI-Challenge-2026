import sys, sqlite3
sys.stdout.reconfigure(encoding="utf-8")

conn = sqlite3.connect("colab_submission_pack/public_test_inference.db")
cur = conn.cursor()
cur.execute("SELECT [Mã đơn hàng], [Thành tiền] FROM dev_001_so_chi_tiet_ban_hang_sheet1 WHERE [Ngày] = '2025-11-01'")
rows = cur.fetchall()
vals = [r[1] for r in rows]
print("SQL 2025-11-01 items:", len(vals))
print("SQL sum:", sum(vals))
print("First 10 vals:", vals[:10])
print("Max val:", max(vals))
