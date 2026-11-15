import sys, sqlite3
sys.stdout.reconfigure(encoding="utf-8")

conn = sqlite3.connect("public_test/public_test/data/dev_006/pos.sqlite")
cur = conn.cursor()

# 1. q_715e9ea420ef: Th2/2026 bnhiu ngày dthu từ 8.400.000đ trở lên?
cur.execute("""
    SELECT COUNT(*) FROM (
        SELECT substr(ThoiGianLap, 1, 10) as dt, SUM(TongThanhToan) as rev
        FROM don_hang
        WHERE ThoiGianLap LIKE '2026-02%' AND TinhTrang = 'completed'
        GROUP BY substr(ThoiGianLap, 1, 10)
        HAVING rev >= 8400000
    )
""")
print(f"q_715e9ea420ef (Days >= 8.4M Feb 2026): {cur.fetchone()[0]}")

# 2. q_908d0d681cd8: 6-2026 co may ngay ban duoc tu 9.700.000 dong tro len?
cur.execute("""
    SELECT COUNT(*) FROM (
        SELECT substr(ThoiGianLap, 1, 10) as dt, SUM(TongThanhToan) as rev
        FROM don_hang
        WHERE ThoiGianLap LIKE '2026-06%' AND TinhTrang = 'completed'
        GROUP BY substr(ThoiGianLap, 1, 10)
        HAVING rev >= 9700000
    )
""")
print(f"q_908d0d681cd8 (Days >= 9.7M Jun 2026): {cur.fetchone()[0]}")

# 3. q_f9f2c930f630: 7 ngày gần nhất cửa hàng bán được mấy đơn? (as_of 2026-03-23)
# Rulebook 4.2: 7 ngày gần nhất tính từ (as_of - 6 days) tới as_of: 2026-03-17 to 2026-03-23
cur.execute("""
    SELECT COUNT(*)
    FROM don_hang
    WHERE substr(ThoiGianLap, 1, 10) >= '2026-03-17' AND substr(ThoiGianLap, 1, 10) <= '2026-03-23'
      AND TinhTrang = 'completed'
""")
print(f"q_f9f2c930f630 (7 days completed orders): {cur.fetchone()[0]}")

# 4. Product quantities: check products in san_pham
cur.execute("SELECT MaHangHoa, TenHangHoa FROM san_pham")
prods = cur.fetchall()
for p in prods:
    mhh, thh = p
    for kw in ["panadol", "nature's bounty", "urgo", "costar", "zyrtec", "tiffy"]:
        if kw in thh.lower():
            print(f"Product match [{kw}]: {mhh} -> {thh}")
