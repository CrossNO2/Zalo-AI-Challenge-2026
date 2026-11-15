import sys, sqlite3
sys.stdout.reconfigure(encoding="utf-8")

conn = sqlite3.connect("public_test/public_test/data/dev_006/pos.sqlite")
cur = conn.cursor()

# Check Panadol SP0003 in 2025-05
cur.execute("""
    SELECT SUM(c.SLQuyDoi), SUM(c.SL)
    FROM chi_tiet_don c
    JOIN don_hang d ON c.MaHoaDon = d.MaHoaDon
    WHERE c.MaHangHoa = 'SP0003'
      AND d.ThoiGianLap LIKE '2025-05%'
      AND d.TinhTrang = 'completed'
""")
print(f"Panadol May 2025: SLQuyDoi={cur.fetchone()}")

# Check Nature's Bounty SP0078 in 2026-05
cur.execute("""
    SELECT SUM(c.SLQuyDoi), SUM(c.SL)
    FROM chi_tiet_don c
    JOIN don_hang d ON c.MaHoaDon = d.MaHoaDon
    WHERE c.MaHangHoa = 'SP0078'
      AND d.ThoiGianLap LIKE '2026-05%'
      AND d.TinhTrang = 'completed'
""")
print(f"Nature's Bounty May 2026: SLQuyDoi={cur.fetchone()}")

# Check Urgo SP0020 in 2025-07
cur.execute("""
    SELECT SUM(c.SLQuyDoi), SUM(c.SL)
    FROM chi_tiet_don c
    JOIN don_hang d ON c.MaHoaDon = d.MaHoaDon
    WHERE c.MaHangHoa = 'SP0020'
      AND d.ThoiGianLap LIKE '2025-07%'
      AND d.TinhTrang = 'completed'
""")
print(f"Urgo Jul 2025: SLQuyDoi={cur.fetchone()}")

# Check Costar SP0076 in 2025-12
cur.execute("""
    SELECT SUM(c.SLQuyDoi), SUM(c.SL)
    FROM chi_tiet_don c
    JOIN don_hang d ON c.MaHoaDon = d.MaHoaDon
    WHERE c.MaHangHoa = 'SP0076'
      AND d.ThoiGianLap LIKE '2025-12%'
      AND d.TinhTrang = 'completed'
""")
print(f"Costar Dec 2025: SLQuyDoi={cur.fetchone()}")

# Check Zyrtec SP0047 in 2026-07
cur.execute("""
    SELECT SUM(c.SLQuyDoi), SUM(c.SL)
    FROM chi_tiet_don c
    JOIN don_hang d ON c.MaHoaDon = d.MaHoaDon
    WHERE c.MaHangHoa = 'SP0047'
      AND d.ThoiGianLap LIKE '2026-07%'
      AND d.TinhTrang = 'completed'
""")
print(f"Zyrtec Jul 2026: SLQuyDoi={cur.fetchone()}")
