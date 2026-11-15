import sys, sqlite3
sys.stdout.reconfigure(encoding="utf-8")

conn = sqlite3.connect("data/v2_0/canonical_v2.db")
cur = conn.cursor()
cur.execute("SELECT [Ngày], [Thành tiền], [Tên hàng hóa], [Trạng thái] FROM slv_dev_001_sales WHERE [Ngày] LIKE '2025-11-%' LIMIT 5")
print("SQLite sample:", cur.fetchall())

cur.execute("SELECT SUM([Thành tiền]), COUNT(*) FROM slv_dev_001_sales WHERE [Ngày] LIKE '2025-11-%'")
print("SQLite sum & count:", cur.fetchone())
