import sys, sqlite3
sys.stdout.reconfigure(encoding="utf-8")

conn = sqlite3.connect("colab_submission_pack/public_test_inference.db")
cur = conn.cursor()
cur.execute("SELECT [Mã đơn hàng], [Tên hàng hóa], [Số lượng], COUNT(*) FROM dev_001_so_chi_tiet_ban_hang_sheet1 GROUP BY [Mã đơn hàng], [Tên hàng hóa], [Số lượng] HAVING COUNT(*) > 1 LIMIT 5")
print("Duplicates in dev_001 SQLite:", cur.fetchall())
