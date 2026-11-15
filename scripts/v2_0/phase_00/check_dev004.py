import sys
import sqlite3
from pathlib import Path

sys.stdout.reconfigure(encoding='utf-8')
REPO_ROOT = Path(r"D:\Github\Zalo AI Challenge")
db_path = REPO_ROOT / "colab_submission_pack" / "public_test_inference.db"

conn = sqlite3.connect(db_path)
cur = conn.cursor()

cur.execute("SELECT COUNT(*) FROM [dev_009_danh_sach_hoa_don] WHERE [Đối tác] LIKE 'Tổng ngày%'")
print("dev_009 summary rows in db:", cur.fetchone()[0])

cur.execute("SELECT * FROM [dev_004_sobanhang_t01_2025] WHERE [Khách hàng] LIKE '%Tổng%' OR [Ghi chú] LIKE '%Tổng%' OR [Mã đơn hàng] LIKE '%Tổng%'")
rows = cur.fetchall()
print("dev_004 summary row sample:", rows)
conn.close()
