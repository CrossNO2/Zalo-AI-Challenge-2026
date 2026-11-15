import sys, sqlite3
sys.stdout.reconfigure(encoding="utf-8")

conn = sqlite3.connect("public_test/public_test/data/dev_006/pos.sqlite")
cur = conn.cursor()

cur.execute("SELECT COUNT(*) FROM don_hang WHERE ThoiGianLap LIKE '2025-10%' AND TongTienHang >= 280000 AND TinhTrang = 'completed'")
c_tienhang = cur.fetchone()[0]

cur.execute("SELECT COUNT(*) FROM don_hang WHERE ThoiGianLap LIKE '2025-10%' AND TongThanhToan >= 280000 AND TinhTrang = 'completed'")
c_thanhtoan = cur.fetchone()[0]

print(f"TongTienHang >= 280k: {c_tienhang}")
print(f"TongThanhToan >= 280k: {c_thanhtoan}")
