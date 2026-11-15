import sys, sqlite3
sys.stdout.reconfigure(encoding="utf-8")

conn = sqlite3.connect("colab_submission_pack/public_test_inference.db")
cur = conn.cursor()
cur.execute("SELECT * FROM dev_001_so_chi_tiet_ban_hang_sheet1 WHERE [Thành tiền] = 9880800")
print("Subtotal row in SQL:", cur.fetchall())
