# scripts/recon_q3d519482d665.py - CHI DOC. Thu cac cach dem don cho 10/04/2026 va so voi baseline 58.
import csv, datetime, collections

P = r"D:\Github\Zalo AI Challenge\public_test\public_test\data\dev_007\chi_tiet_hoa_don.csv"
TARGET = datetime.date(2026, 4, 10)
BASELINE = 58

with open(P, encoding="utf-8-sig", newline="") as f:
    rows = list(csv.DictReader(f))
print("So dong:", len(rows))

def d_ngay(s):
    try:
        return datetime.datetime.strptime(s.strip(), "%d/%m/%Y").date()
    except Exception:
        return None

def d_gio(s):
    try:
        return datetime.datetime.strptime(s.strip()[:10], "%Y-%m-%d").date()
    except Exception:
        return None

SETS = {
    "Xong":                        {"Xong"},
    "Xong+DangXuLy":               {"Xong", "Đang xử lý"},
    "Xong+DaTraHang":              {"Xong", "Đã trả hàng"},
    "Xong+DangXuLy+DaTraHang":     {"Xong", "Đang xử lý", "Đã trả hàng"},
}

results = []
for dsrc, dfunc in [("NgayGiaoDich", lambda r: d_ngay(r["Ngày giao dịch"])),
                    ("GioBan",        lambda r: d_gio(r["Giờ bán"]))]:
    day_rows = [r for r in rows if dfunc(r) == TARGET]
    print(f"\n== Nguon ngay: {dsrc} | dong co ngay 10/04/2026: {len(day_rows)} ==")
    st = collections.Counter(r["Tiến độ"] for r in day_rows)
    print("  Tien do trong ngay:", dict(st))
    for name, S in SETS.items():
        sub = [r for r in day_rows if r["Tiến độ"] in S]
        bills = {r["Mã bill"] for r in sub if r["Mã bill"].strip()}
        results.append((dsrc, name, len(sub), len(bills)))
        mark = "  <== KHOP BASELINE" if len(bills) == BASELINE else ""
        print(f"  {name:26s} dong={len(sub):5d}  bill_duy_nhat={len(bills):5d}{mark}")

print("\nTom tat (bill_duy_nhat):")
for dsrc, name, nrow, nbill in results:
    if nbill == BASELINE:
        print(f"  KHOP: nguon={dsrc}, tap={name}")
print("Neu khong dong nao khop, baseline 58 co the dung cach dem khac; gui toan bo output.")