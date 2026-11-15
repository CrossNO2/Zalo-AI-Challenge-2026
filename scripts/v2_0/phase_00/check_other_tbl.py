import sys
import sqlite3
from pathlib import Path

sys.stdout.reconfigure(encoding='utf-8')
REPO_ROOT = Path(r"D:\Github\Zalo AI Challenge")
db_path = REPO_ROOT / "colab_submission_pack" / "public_test_inference.db"

conn = sqlite3.connect(db_path)
cur = conn.cursor()
cur.execute("SELECT name FROM sqlite_master WHERE type='table'")
tables = [r[0] for r in cur.fetchall()]
for t in tables:
    if not t.startswith("dev_") and not t.startswith("biz_"):
        print("Non-dev/biz table:", t)
        cur.execute(f"SELECT COUNT(*) FROM [{t}]")
        print("  Count:", cur.fetchone()[0])
        cur.execute(f"PRAGMA table_info([{t}])")
        print("  Cols:", [r[1] for r in cur.fetchall()])
conn.close()
