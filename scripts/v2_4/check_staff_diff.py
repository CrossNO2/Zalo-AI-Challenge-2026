import sys, sqlite3
sys.stdout.reconfigure(encoding="utf-8")

conn = sqlite3.connect("public_test/public_test/data/dev_006/pos.sqlite")
cur = conn.cursor()

# Check staff queries
cur.execute("SELECT SUM(TongTienHang), SUM(TongThanhToan) FROM don_hang d JOIN nhan_vien n ON d.MaNhanVien = n.MaNhanVien WHERE n.TenGoi = 'Từ Hùng Hằng' AND d.ThoiGianLap LIKE '2025-04%' AND d.TinhTrang = 'completed'")
r = cur.fetchone()
print(f"Từ Hùng Hằng Apr 2025: TongTienHang={r[0]}, TongThanhToan={r[1]}")
