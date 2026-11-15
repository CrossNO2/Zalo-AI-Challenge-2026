import os
import sys
import sqlite3

sys.stdout.reconfigure(encoding="utf-8")
os.chdir(r"D:\Github\Zalo AI Challenge")

conn = sqlite3.connect("file:data/v2_1/canonical_v2_1.db?mode=ro", uri=True)
cur = conn.cursor()
tables = [r[0] for r in cur.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall()]
print(f"Total tables: {len(tables)}")
print("Tables:", tables)

# Inspect dev_001 table
for t in tables:
    if '001' in t:
        print(f"\nSchema of {t}:")
        for col in cur.execute(f"PRAGMA table_info({t})").fetchall():
            print(" ", col)
        cnt = cur.execute(f"SELECT COUNT(*) FROM {t}").fetchone()[0]
        print(f" Row count in {t}: {cnt}")
