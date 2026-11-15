# -*- coding: utf-8 -*-
import sys
import sqlite3

sys.stdout.reconfigure(encoding="utf-8")

conn6 = sqlite3.connect("file:public_test/public_test/data/dev_006/pos.sqlite?mode=ro", uri=True)
cur6 = conn6.cursor()

cur6.execute("SELECT MaHoaDon, NgayLap, ThoiGianLap, TinhTrang, TongThanhToan FROM don_hang LIMIT 10")
for r in cur6.fetchall():
    print(r)

cur6.execute("SELECT MIN(NgayLap), MAX(NgayLap) FROM don_hang")
print("NgayLap min/max:", cur6.fetchone())

cur6.execute("SELECT MIN(ThoiGianLap), MAX(ThoiGianLap) FROM don_hang")
print("ThoiGianLap min/max:", cur6.fetchone())
