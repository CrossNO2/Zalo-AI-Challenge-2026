import sys
import sqlite3
from pathlib import Path

sys.stdout.reconfigure(encoding='utf-8')
REPO_ROOT = Path(r"D:\Github\Zalo AI Challenge")
db_path = REPO_ROOT / "colab_submission_pack" / "public_test_inference.db"

conn = sqlite3.connect(db_path)
cur = conn.cursor()
cur.execute("PRAGMA table_info([dev_004_sobanhang_t01_2025])")
cols = [r[1] for r in cur.fetchall()]
print("Cols in dev_004_sobanhang_t01_2025:", cols)

cur.execute("SELECT * FROM [dev_004_sobanhang_t01_2025] LIMIT 3")
print("First 3 rows:", cur.fetchall())

cur.execute("SELECT * FROM [dev_004_sobanhang_t01_2025] WHERE " + " OR ".join([f"[{c}] LIKE '%tổng%'" for c in cols]))
print("Found summary rows in dev_004:", cur.fetchall())
conn.close()
