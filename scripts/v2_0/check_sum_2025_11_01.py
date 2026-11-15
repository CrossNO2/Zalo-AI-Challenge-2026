import sys, sqlite3
sys.stdout.reconfigure(encoding="utf-8")

conn = sqlite3.connect("colab_submission_pack/public_test_inference.db")
cur = conn.cursor()
cur.execute("SELECT SUM([Thành tiền]) FROM dev_001_so_chi_tiet_ban_hang_sheet1 WHERE [Ngày] = '2025-11-01'")
print("SQL sum for 2025-11-01:", cur.fetchone()[0])
