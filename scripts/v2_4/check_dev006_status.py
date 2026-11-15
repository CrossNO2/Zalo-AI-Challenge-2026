# -*- coding: utf-8 -*-
import sys
import sqlite3

sys.stdout.reconfigure(encoding="utf-8")

conn6 = sqlite3.connect("file:public_test/public_test/data/dev_006/pos.sqlite?mode=ro", uri=True)
cur6 = conn6.cursor()

print("--- dev_006 don_hang TinhTrang ---")
cur6.execute("SELECT TinhTrang, COUNT(*) FROM don_hang GROUP BY TinhTrang")
for r in cur6.fetchall():
    print(f"  {r[0]}: {r[1]}")

print("\n--- dev_006 don_hang MaHoaDon PK check ---")
cur6.execute("SELECT COUNT(*), COUNT(DISTINCT MaHoaDon) FROM don_hang")
tot, dist = cur6.fetchone()
print(f"  Total: {tot}, Distinct MaHoaDon: {dist}")

print("\n--- dev_006 chi_tiet_don MaHoaDon FK check ---")
cur6.execute("SELECT COUNT(DISTINCT MaHoaDon) FROM chi_tiet_don")
dt_dist = cur6.fetchone()[0]
cur6.execute("SELECT COUNT(DISTINCT c.MaHoaDon) FROM chi_tiet_don c LEFT JOIN don_hang d ON c.MaHoaDon = d.MaHoaDon WHERE d.MaHoaDon IS NULL")
unmatched = cur6.fetchone()[0]
print(f"  Distinct MaHoaDon in chi_tiet_don: {dt_dist}, Unmatched in don_hang: {unmatched}")
