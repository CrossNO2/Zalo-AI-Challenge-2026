# -*- coding: utf-8 -*-
import sys
import sqlite3

sys.stdout.reconfigure(encoding="utf-8")

conn = sqlite3.connect("file:public_test/public_test/data/dev_006/pos.sqlite?mode=ro", uri=True)
cur = conn.cursor()
cur.execute("SELECT MaHangHoa, TenGoi FROM san_pham WHERE TenGoi LIKE '%Lactacyd%'")
print(cur.fetchall())
