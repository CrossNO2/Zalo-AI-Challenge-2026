import sys, sqlite3
sys.stdout.reconfigure(encoding="utf-8")

conn = sqlite3.connect("data/v2_0/canonical_v2.db")
cur = conn.cursor()

queries = {
    "q_48469d4fc5d1": "SELECT order_date FROM slv_dev_009_orders WHERE order_date BETWEEN '2025-08-01' AND '2025-08-31' AND order_status NOT IN ('hủy đơn', 'trả hàng') GROUP BY order_date ORDER BY SUM(item_value) DESC, order_date ASC LIMIT 1",
    "q_dfe6c970b819": "SELECT order_date FROM slv_dev_009_orders WHERE order_date BETWEEN '2025-01-01' AND '2025-01-31' AND order_status NOT IN ('hủy đơn', 'trả hàng') GROUP BY order_date ORDER BY SUM(item_value) DESC, order_date ASC LIMIT 1",
    "q_eb7f3881e7e9": "SELECT order_date FROM slv_dev_009_orders WHERE order_date BETWEEN '2025-06-01' AND '2025-06-30' AND order_status NOT IN ('hủy đơn', 'trả hàng') GROUP BY order_date ORDER BY SUM(item_value) DESC, order_date ASC LIMIT 1"
}

for qid, sql in queries.items():
    cur.execute(sql)
    print(qid, ":", cur.fetchone()[0])
