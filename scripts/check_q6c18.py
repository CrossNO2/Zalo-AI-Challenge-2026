import sqlite3
c = sqlite3.connect("file:public_test/public_test/data/dev_006/pos.sqlite?mode=ro", uri=True)
print("ngay 2025-06-06, theo TinhTrang:")
for r in c.execute("select TinhTrang, count(distinct MaHoaDon) from don_hang where substr(ThoiGianLap,1,10)='2025-06-06' group by 1"):
    print("  ", r)
print("dinh dang ngay khac:", c.execute("select count(*) from don_hang where NgayLap like '%06/2025%' or NgayLap like '6/6/2025%'").fetchone()[0])
print("khoang du lieu:", c.execute("select min(substr(ThoiGianLap,1,10)), max(substr(ThoiGianLap,1,10)) from don_hang").fetchone())
