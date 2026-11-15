import sys, sqlite3
sys.stdout.reconfigure(encoding="utf-8")

conn = sqlite3.connect("data/v2_0/canonical_v2.db")
cur = conn.cursor()
cur.execute("SELECT [Mã đơn hàng], [Tên hàng hóa], [Số lượng], [Đơn giá], [Thành tiền] FROM slv_dev_001_sales WHERE [Ngày] LIKE '2025-11-01%' LIMIT 5")
for r in cur.fetchall():
    print("SQLite:", r)
