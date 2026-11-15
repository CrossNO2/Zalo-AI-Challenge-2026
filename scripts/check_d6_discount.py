import sqlite3
import pandas as pd
import sys

sys.stdout.reconfigure(encoding="utf-8")

conn = sqlite3.connect("public_test/public_test/data/dev_006/pos.sqlite")
cur = conn.cursor()

diff = cur.execute("SELECT COUNT(*) FROM don_hang WHERE TongThanhToan != TongTienHang").fetchone()[0]
print(f"Count of orders where TongThanhToan != TongTienHang: {diff}")

if diff > 0:
    print(pd.read_sql("SELECT MaHoaDon, TongTienHang, TongGiamGia, TongThanhToan FROM don_hang WHERE TongThanhToan != TongTienHang LIMIT 5", conn))
