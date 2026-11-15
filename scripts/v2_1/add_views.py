import sqlite3

conn = sqlite3.connect("data/v2_1/canonical_v2_1.db")
cur = conn.cursor()

# Create view with exact Vietnamese column names mapping to clean transactions
cur.execute("""
CREATE VIEW IF NOT EXISTS v_slv_dev_001_sales_vi AS
SELECT 
    order_date AS [Ngày],
    order_id AS [Mã đơn hàng],
    product_name AS [Tên hàng hóa],
    unit AS [Đơn vị tính],
    quantity AS [Số lượng],
    unit_price AS [Đơn giá],
    line_total AS [Thành tiền],
    order_status AS [Trạng thái],
    converted_quantity AS [Số lượng quy đổi],
    customer_name AS [Khách hàng]
FROM slv_dev_001_sales
""")

# Also support table alias dev_001_so_chi_tiet_ban_hang_sheet1
cur.execute("""
CREATE VIEW IF NOT EXISTS dev_001_so_chi_tiet_ban_hang_sheet1 AS
SELECT * FROM v_slv_dev_001_sales_vi
""")

conn.commit()

# Test queries
cur.execute("SELECT SUM([Thành tiền]) FROM v_slv_dev_001_sales_vi WHERE [Ngày] LIKE '2025-11-%' AND ([Trạng thái] IS NULL OR [Trạng thái] NOT IN ('Huỷ', 'hủy', 'Đã hủy', 'trả hàng'))")
print("Nov 2025 via view:", cur.fetchone()[0])

cur.execute("SELECT SUM([Thành tiền]) FROM v_slv_dev_001_sales_vi WHERE [Ngày] LIKE '2026-01-%' AND ([Trạng thái] IS NULL OR [Trạng thái] NOT IN ('Huỷ', 'hủy', 'Đã hủy', 'trả hàng'))")
print("Jan 2026 via view:", cur.fetchone()[0])

cur.execute("SELECT SUM([Thành tiền]) FROM v_slv_dev_001_sales_vi WHERE [Tên hàng hóa] LIKE '%Bia Heineken 330ml%' AND [Ngày] LIKE '2025-07-%' AND ([Trạng thái] IS NULL OR [Trạng thái] NOT IN ('Huỷ', 'hủy', 'Đã hủy', 'trả hàng'))")
print("Heineken via view:", cur.fetchone()[0])

conn.close()
