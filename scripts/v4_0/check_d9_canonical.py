import sys
import sqlite3
sys.stdout.reconfigure(encoding="utf-8")

conn = sqlite3.connect("file:data/v2_1/canonical_v2_1.db?mode=ro", uri=True)
cur = conn.cursor()
print("dev_009 schema in canonical_v2_1.db:", [c[1] for c in cur.execute("PRAGMA table_info(slv_dev_009_orders)").fetchall()])
res = cur.execute("SELECT SUM(total_amount) FROM slv_dev_009_orders WHERE order_date LIKE '2025-02%'").fetchone()[0]
print("canonical_v2_1.db Feb 2025 rev:", res)
res_comp = cur.execute("SELECT SUM(total_amount) FROM slv_dev_009_orders WHERE order_date LIKE '2025-02%' AND order_status NOT IN ('hủy đơn', 'trả hàng')").fetchone()[0]
print("canonical_v2_1.db Feb 2025 rev (not cancelled):", res_comp)
