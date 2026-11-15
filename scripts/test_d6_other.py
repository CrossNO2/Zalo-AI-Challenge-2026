import os
import sys
import json
import sqlite3
import pandas as pd

sys.stdout.reconfigure(encoding="utf-8")

conn6 = sqlite3.connect("public_test/public_test/data/dev_006/pos.sqlite")
cur6 = conn6.cursor()

# Days threshold
for qid, month, threshold, sub in [
    ("q_715e9ea420ef", "2026-02", 8400000, 13),
    ("q_908d0d681cd8", "2026-06", 9700000, 8)
]:
    cur6.execute("SELECT COUNT(*) FROM (SELECT substr(ThoiGianLap, 1, 10), SUM(TongThanhToan) as rev FROM don_hang WHERE ThoiGianLap LIKE ? AND TinhTrang = 'completed' GROUP BY substr(ThoiGianLap, 1, 10) HAVING rev >= ?)", (f"{month}%", threshold))
    cnt_ttt = cur6.fetchone()[0]
    cur6.execute("SELECT COUNT(*) FROM (SELECT substr(ThoiGianLap, 1, 10), SUM(TongTienHang) as rev FROM don_hang WHERE ThoiGianLap LIKE ? AND TinhTrang = 'completed' GROUP BY substr(ThoiGianLap, 1, 10) HAVING rev >= ?)", (f"{month}%", threshold))
    cnt_tth = cur6.fetchone()[0]
    print(f"[{qid}] Month: {month}, Threshold: {threshold} | Sub: {sub} | By TongThanhToan: {cnt_ttt} | By TongTienHang: {cnt_tth}")

# dev_006 7 days
# q_f9f2c930f630 (as_of: 2026-03-23)
# "7 ngày gần nhất cửa hàng bán được mấy đơn?"
# Rulebook Line 29: "N ngày gần nhất: N ngày liền nhau kể cả hôm nay, ngày cuối là hôm nay"
# Today is 2026-03-23. 7 days: 2026-03-17 to 2026-03-23.
# In run_exact_27_dual_track.py: "LAST_7_DAYS", ("2026-03-17", "2026-03-23")
# But does "bán được mấy đơn" include returned orders? Rulebook Line 14: "Số đơn: chỉ tính đơn không huỷ, không trả"
cur6.execute("SELECT COUNT(*) FROM don_hang WHERE substr(ThoiGianLap, 1, 10) >= '2026-03-17' AND substr(ThoiGianLap, 1, 10) <= '2026-03-23' AND TinhTrang = 'completed'")
print("dev_006 7 days completed orders:", cur6.fetchone()[0])
