import sys, sqlite3, openpyxl
sys.stdout.reconfigure(encoding="utf-8")

conn = sqlite3.connect("colab_submission_pack/public_test_inference.db")
cur = conn.cursor()
cur.execute("SELECT [Mã đơn hàng], [Tên hàng hóa], [Số lượng], [Đơn giá], [Thành tiền] FROM dev_001_so_chi_tiet_ban_hang_sheet1 WHERE [Ngày] = '2025-11-01' LIMIT 5")
sql_rows = cur.fetchall()

wb = openpyxl.load_workbook("public_test/public_test/data/dev_001/So_chi_tiet_ban_hang.xlsx", data_only=True, read_only=True)
ws = wb.active
xl_rows = []
for row in ws.iter_rows(values_only=True):
    if len(row) > 1 and row[0] == "01/11/2025":
        xl_rows.append((row[1], row[2], row[4], row[5], row[6]))
        if len(xl_rows) >= 5:
            break

for s, x in zip(sql_rows, xl_rows):
    print("SQL:", s)
    print("XLS:", x)
    print("---")
