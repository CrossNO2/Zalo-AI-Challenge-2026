# -*- coding: utf-8 -*-
import sys
import sqlite3

sys.stdout.reconfigure(encoding="utf-8")

conn = sqlite3.connect("file:public_test/public_test/data/dev_006/pos.sqlite?mode=ro", uri=True)
cur = conn.cursor()
cur.execute("SELECT name FROM sqlite_master WHERE type='table'")
tables = [r[0] for r in cur.fetchall()]
print(f"dev_006 tables ({len(tables)}):")
for t in tables:
    cur.execute(f"SELECT COUNT(*) FROM [{t}]")
    print(f"  {t:<25}: {cur.fetchone()[0]} rows")
