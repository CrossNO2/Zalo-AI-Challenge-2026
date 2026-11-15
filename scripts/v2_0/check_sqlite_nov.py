import sys, sqlite3
sys.stdout.reconfigure(encoding="utf-8")

conn = sqlite3.connect("colab_submission_pack/public_test_inference.db")
cur = conn.cursor()
cur.execute("SELECT [Ngày], COUNT(*), SUM([Thành tiền]) FROM dev_001_so_chi_tiet_ban_hang_sheet1 WHERE [Ngày] LIKE '%2025-11%' OR [Ngày] LIKE '%11-2025%' GROUP BY [Ngày] LIMIT 10")
for r in cur.fetchall():
    print(r)
