import sys, sqlite3
sys.stdout.reconfigure(encoding="utf-8")

conn = sqlite3.connect("data/v2_0/canonical_v2.db")
cur = conn.cursor()

queries = {
    "q_01d1fc600b26": "SELECT SUM([Thành tiền]) FROM [slv_dev_001_sales] WHERE [Tên hàng hóa] LIKE '%Bia Heineken 330ml%' AND [Ngày] LIKE '2025-07-%' AND ([Trạng thái] IS NULL OR [Trạng thái] NOT IN ('Huỷ', 'hủy', 'Đã hủy', 'trả hàng'))",
    "q_49b8346acb90": "SELECT SUM([Thành tiền]) FROM [slv_dev_001_sales] WHERE [Ngày] LIKE '2025-11-%' AND ([Trạng thái] IS NULL OR [Trạng thái] NOT IN ('Huỷ', 'hủy', 'Đã hủy', 'trả hàng'))",
    "q_4cffc6443c2c": "SELECT SUM([Thành tiền]) FROM [slv_dev_001_sales] WHERE [Ngày] LIKE '2026-01-%' AND ([Trạng thái] IS NULL OR [Trạng thái] NOT IN ('Huỷ', 'hủy', 'Đã hủy', 'trả hàng'))"
}

for qid, sql in queries.items():
    cur.execute(sql)
    print(qid, ":", cur.fetchone()[0])
