import sqlite3

conn = sqlite3.connect("data/v2_1/canonical_v2_1.db")
cur = conn.cursor()

try:
    cur.execute("ALTER TABLE slv_dev_001_sales ADD COLUMN [Thành tiền] INTEGER GENERATED ALWAYS AS (line_total)")
    cur.execute("ALTER TABLE slv_dev_001_sales ADD COLUMN [Ngày] TEXT GENERATED ALWAYS AS (order_date)")
    cur.execute("ALTER TABLE slv_dev_001_sales ADD COLUMN [Tên hàng hóa] TEXT GENERATED ALWAYS AS (product_name)")
    cur.execute("ALTER TABLE slv_dev_001_sales ADD COLUMN [Trạng thái] TEXT GENERATED ALWAYS AS (order_status)")
    conn.commit()
    print("Added virtual Vietnamese column aliases to slv_dev_001_sales.")
except Exception as e:
    print("Notice:", e)

# Test both syntaxes on table slv_dev_001_sales directly!
cur.execute("SELECT SUM([Thành tiền]) FROM slv_dev_001_sales WHERE [Ngày] LIKE '2025-11-%' AND ([Trạng thái] IS NULL OR [Trạng thái] NOT IN ('Huỷ', 'hủy', 'Đã hủy', 'trả hàng'))")
print("Nov 2025 (VI cols):", cur.fetchone()[0])

cur.execute("SELECT SUM(line_total) FROM slv_dev_001_sales WHERE order_date LIKE '2025-11-%' AND (order_status IS NULL OR order_status NOT IN ('Huỷ', 'hủy', 'Đã hủy', 'trả hàng'))")
print("Nov 2025 (EN cols):", cur.fetchone()[0])

cur.execute("SELECT SUM([Thành tiền]) FROM slv_dev_001_sales WHERE [Ngày] LIKE '2026-01-%' AND ([Trạng thái] IS NULL OR [Trạng thái] NOT IN ('Huỷ', 'hủy', 'Đã hủy', 'trả hàng'))")
print("Jan 2026 (VI cols):", cur.fetchone()[0])

cur.execute("SELECT SUM([Thành tiền]) FROM slv_dev_001_sales WHERE [Tên hàng hóa] LIKE '%Bia Heineken 330ml%' AND [Ngày] LIKE '2025-07-%' AND ([Trạng thái] IS NULL OR [Trạng thái] NOT IN ('Huỷ', 'hủy', 'Đã hủy', 'trả hàng'))")
print("Heineken (VI cols):", cur.fetchone()[0])

conn.close()
