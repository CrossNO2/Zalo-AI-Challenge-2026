import json
import sqlite3
from pathlib import Path

REPO_ROOT = Path(r"D:\Github\Zalo AI Challenge")
with open(REPO_ROOT / "reports" / "v2_0" / "phase_00" / "repo_categories.json", "r", encoding="utf-8") as f:
    cats = json.load(f)

print("=== SQLITE DATABASES ===")
for db in cats["sqlite_databases"]:
    p = REPO_ROOT / db["rel_path"]
    print(f"\nDB: {db['rel_path']} ({db['size_bytes']} bytes, SHA256: {db.get('sha256')})")
    try:
        conn = sqlite3.connect(p)
        cur = conn.cursor()
        cur.execute("SELECT name FROM sqlite_master WHERE type='table'")
        tables = [r[0] for r in cur.fetchall()]
        print(f"  Tables ({len(tables)}): {tables[:10]}...")
        # Get total row count
        total_rows = 0
        table_counts = {}
        for t in tables:
            cur.execute(f"SELECT COUNT(*) FROM [{t}]")
            cnt = cur.fetchone()[0]
            table_counts[t] = cnt
            total_rows += cnt
        print(f"  Total rows across tables: {total_rows}")
        conn.close()
    except Exception as e:
        print(f"  Error reading DB: {e}")

print("\n=== SUBMISSIONS ===")
for sub in cats["submissions"]:
    print(f"  {sub['rel_path']} ({sub['size_bytes']} bytes, SHA256: {sub.get('sha256')})")

print("\n=== QUESTIONS & LABELS ===")
for ql in cats["questions_and_labels"]:
    print(f"  {ql['rel_path']} ({ql['size_bytes']} bytes, SHA256: {ql.get('sha256')})")
