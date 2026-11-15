import sys, sqlite3
sys.stdout.reconfigure(encoding="utf-8")

conn = sqlite3.connect("colab_submission_pack/public_test_inference.db")
cur = conn.cursor()
cur.execute("SELECT DISTINCT substr([Ngày], 1, 7) FROM dev_001_so_chi_tiet_ban_hang_sheet1")
print("SQLite months:", cur.fetchall())
