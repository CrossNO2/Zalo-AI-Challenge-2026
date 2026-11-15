# -*- coding: utf-8 -*-
"""
Inspect Silver tables for dev_001, dev_002, dev_004, dev_005 in canonical_v2_1.db
"""
import sys
import sqlite3

sys.stdout.reconfigure(encoding="utf-8")

db_path = "data/v2_1/canonical_v2_1.db"
conn = sqlite3.connect(f"file:{db_path}?mode=ro", uri=True)
cur = conn.cursor()

cur.execute("SELECT name FROM sqlite_master WHERE type='table' AND name LIKE 'slv_%'")
silver_tables = [r[0] for r in cur.fetchall()]
print(f"Silver tables in canonical_v2_1.db ({len(silver_tables)}):")
for t in silver_tables:
    cur.execute(f"SELECT COUNT(*) FROM [{t}]")
    cnt = cur.fetchone()[0]
    print(f"  {t:<35}: {cnt} rows")

print("\n--- SCHEMA DETAILS FOR TARGET STORES ---")
for t in silver_tables:
    if any(s in t for s in ["dev_001", "dev_002", "dev_004", "dev_005"]):
        print(f"\nTable: {t}")
        cur.execute(f"PRAGMA table_info([{t}])")
        cols = cur.fetchall()
        for c in cols:
            print(f"    {c[1]:<25} {c[2]}")
        cur.execute(f"SELECT * FROM [{t}] LIMIT 2")
        rows = cur.fetchall()
        print(f"  Sample row 1: {rows[0] if rows else 'None'}")
