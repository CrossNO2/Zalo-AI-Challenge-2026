# -*- coding: utf-8 -*-
"""
Deep Schema and Source Audit for dev_006 and dev_010
"""
import sys
import sqlite3
import csv
from pathlib import Path
from collections import Counter

sys.stdout.reconfigure(encoding="utf-8")

REPO_ROOT = Path(r"D:\Github\Zalo AI Challenge")
DATA_DIR = REPO_ROOT / "public_test" / "public_test" / "data"

print("================ dev_006 AUDIT ================")
d06_db = DATA_DIR / "dev_006" / "pos.sqlite"
conn6 = sqlite3.connect(f"file:{d06_db.as_posix()}?mode=ro", uri=True)
cur6 = conn6.cursor()

cur6.execute("SELECT name, sql FROM sqlite_master WHERE type='table'")
tables6 = cur6.fetchall()
print(f"Tables in dev_006 ({len(tables6)}):")
for tname, tsql in tables6:
    cur6.execute(f"SELECT COUNT(*) FROM [{tname}]")
    cnt = cur6.fetchone()[0]
    print(f"\nTable [{tname}] (rows: {cnt}):")
    print(f"  SQL: {tsql}")
    cur6.execute(f"PRAGMA table_info([{tname}])")
    cols = cur6.fetchall()
    for c in cols:
        col_name = c[1]
        cur6.execute(f"SELECT COUNT(*) FROM [{tname}] WHERE [{col_name}] IS NULL")
        null_cnt = cur6.fetchone()[0]
        cur6.execute(f"SELECT COUNT(DISTINCT [{col_name}]) FROM [{tname}]")
        dist_cnt = cur6.fetchone()[0]
        print(f"    - {col_name:<20} {c[2]:<10} nulls={null_cnt:<6} distinct={dist_cnt}")
    cur6.execute(f"SELECT * FROM [{tname}] LIMIT 2")
    samples = cur6.fetchall()
    for s in samples:
        print(f"    sample: {s}")

print("\n================ dev_010 AUDIT ================")
d10_dir = DATA_DIR / "dev_010"
for f in sorted(d10_dir.glob("*.csv")):
    print(f"\nFile [{f.name}]:")
    with open(f, "r", encoding="utf-8-sig") as fp:
        reader = csv.reader(fp)
        header = next(reader, [])
        rows = list(reader)
    row_cnt = len(rows)
    print(f"  Row count: {row_cnt}, Columns ({len(header)}): {header}")
    # Inspect columns
    for idx, col in enumerate(header):
        vals = [r[idx] for r in rows if len(r) > idx]
        null_cnt = sum(1 for v in vals if v == "" or v is None)
        dist_cnt = len(set(vals))
        print(f"    - {col:<25} nulls={null_cnt:<6} distinct={dist_cnt}")
    if rows:
        print(f"  Sample row 1: {rows[0]}")
        if len(rows) > 1:
            print(f"  Sample row 2: {rows[1]}")
