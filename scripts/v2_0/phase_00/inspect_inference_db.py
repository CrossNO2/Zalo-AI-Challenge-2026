import sys
import sqlite3
import json
from pathlib import Path

sys.stdout.reconfigure(encoding='utf-8')
REPO_ROOT = Path(r"D:\Github\Zalo AI Challenge")
db_path = REPO_ROOT / "colab_submission_pack" / "public_test_inference.db"

conn = sqlite3.connect(db_path)
cur = conn.cursor()
cur.execute("SELECT name FROM sqlite_master WHERE type='table'")
tables = [r[0] for r in cur.fetchall()]

store_tables = {}
for t in tables:
    parts = t.split("_")
    if len(parts) >= 2 and parts[0] in ["dev", "biz"]:
        prefix = f"{parts[0]}_{parts[1]}"
    else:
        prefix = "other"
    store_tables.setdefault(prefix, []).append(t)

print("Stores in public_test_inference.db:")
for s, tbls in sorted(store_tables.items()):
    total_store_rows = 0
    for t in tbls:
        cur.execute(f"SELECT COUNT(*) FROM [{t}]")
        total_store_rows += cur.fetchone()[0]
    print(f"  {s}: {len(tbls)} tables, {total_store_rows} total rows")

conn.close()
