import sqlite3
import sys

sys.stdout.reconfigure(encoding="utf-8")

conn = sqlite3.connect("public_test/public_test/data/dev_006/pos.sqlite")
cur = conn.cursor()
for row in cur.execute("PRAGMA table_info(san_pham)"):
    print(row)
print()
for row in cur.execute("PRAGMA table_info(don_vi_sp)"):
    print(row)
