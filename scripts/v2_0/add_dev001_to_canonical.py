import sqlite3
from pathlib import Path

REPO_ROOT = Path(r"D:\Github\Zalo AI Challenge")
src_db = REPO_ROOT / "colab_submission_pack" / "public_test_inference.db"
dst_db = REPO_ROOT / "data" / "v2_0" / "canonical_v2.db"

conn_dst = sqlite3.connect(dst_db)
cur_dst = conn_dst.cursor()

# Attach source db
cur_dst.execute(f"ATTACH DATABASE '{src_db.as_posix()}' AS src")

# Copy table
cur_dst.execute("CREATE TABLE IF NOT EXISTS slv_dev_001_sales AS SELECT * FROM src.dev_001_so_chi_tiet_ban_hang_sheet1")
conn_dst.commit()

cur_dst.execute("SELECT COUNT(*) FROM slv_dev_001_sales")
count = cur_dst.fetchone()[0]
print(f"slv_dev_001_sales created with {count:,} rows in canonical_v2.db")

cur_dst.execute("DETACH DATABASE src")
conn_dst.close()
