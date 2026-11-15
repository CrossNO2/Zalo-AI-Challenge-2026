import sys, sqlite3
sys.stdout.reconfigure(encoding="utf-8")

conn = sqlite3.connect("public_test/public_test/data/dev_006/pos.sqlite")
cur = conn.cursor()

cur.execute("""
    SELECT MaHoaDon, COUNT(*) as cnt, SUM(CAST(SoTienThu AS INTEGER)) as pay_sum
    FROM thanh_toan
    GROUP BY MaHoaDon
    HAVING cnt > 1
""")
multi_pays = cur.fetchall()
print(f"dev_006 orders with multiple payments in thanh_toan: {len(multi_pays)}")

cur.execute("""
    SELECT COUNT(*)
    FROM (
        SELECT d.MaHoaDon, d.TongThanhToan, SUM(CAST(t.SoTienThu AS INTEGER)) as pay_sum
        FROM don_hang d
        JOIN thanh_toan t ON d.MaHoaDon = t.MaHoaDon
        WHERE d.TinhTrang = 'completed'
        GROUP BY d.MaHoaDon
        HAVING abs(d.TongThanhToan - pay_sum) > 0.01
    )
""")
diff_pay = cur.fetchone()[0]
print(f"dev_006 completed orders where TongThanhToan != sum(thanh_toan.SoTienThu): {diff_pay}")
