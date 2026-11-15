import sys, csv
sys.stdout.reconfigure(encoding="utf-8")

ords = ["ORD000008", "ORD000009", "ORD000012", "ORD000017", "ORD000054"]

with open("public_test/public_test/data/dev_010/don_hang.csv", encoding="utf-8-sig") as f:
    for r in csv.DictReader(f):
        if r.get("Số CT") in ords:
            print("don_hang:", r["Số CT"], "Thành tiền:", r["Thành tiền"], "Khách trả:", r["Khách trả"], "Tiền giảm:", r["Tiền giảm"])

with open("public_test/public_test/data/dev_010/chi_tiet_don.csv", encoding="utf-8-sig") as f:
    for r in csv.DictReader(f):
        if r.get("Mã bill") in ords:
            print("chi_tiet:", r["Mã bill"], "Mã H.hóa:", r["Mã H.hóa"], "SL:", r["Số lượng"], "Đơn giá:", r["Đơn giá"], "Cộng:", r["Cộng"])
