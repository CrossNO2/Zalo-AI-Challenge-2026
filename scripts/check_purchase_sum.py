import sys, os, collections, datetime
sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, r"D:\Github\Zalo AI Challenge\scripts")
import engine_v1 as E

def load(sid, fname, sheet=None):
    for S in E.merge_sources(E.read_store(os.path.join(E.DATA, sid))):
        if S["file"] == fname and (sheet is None or sheet in S["sheets"]):
            return S
    return None

for sid, fname in [("biz_106", "DanhSachNhapHang.xlsx"), ("biz_128", "DanhSachNhapHang.xlsx")]:
    P = load(sid, fname)
    D = load(sid, "DanhSachChiTietNhapHang.xlsx") or load(sid, "DanhSachChiTietNhapHang.xlsx")
    if P is None or D is None:
        print(f"{sid}: thieu bang"); continue
    pi = {c: i for i, c in enumerate(P["raw"])}
    di = {c: i for i, c in enumerate(D["raw"])}
    st_vals = collections.Counter(r[pi["Trạng thái"]] for r in P["data"] if pi["Trạng thái"] < len(r))
    print(f"\n== {sid} ==")
    print("Trang thai phieu nhap:", dict(st_vals))
    phieu = {}
    for r in P["data"]:
        k = r[pi["Mã nhập hàng"]]; d = E.pdate(r[pi["Thời gian"]])
        v = E.money(r[pi["Cần trả NCC"]])
        if k and d and v is not None: phieu[k] = (d, v, r[pi["Trạng thái"]])
    line = collections.defaultdict(float)
    for r in D["data"]:
        k = r[di["Mã nhập hàng"]]
        q = E.money(r[di["Số lượng"]]); p = E.money(r[di["Đơn giá"]])
        if k and q is not None and p is not None: line[k] += q * p
    both = [k for k in phieu if k in line]
    diff = [abs(phieu[k][1] - line[k]) for k in both]
    ok = sum(1 for x in diff if x <= 1)
    print(f"phieu={len(phieu)} | co chi tiet={len(both)} | khop tong (|Can tra - SL*DonGia| <= 1): {ok}/{len(both)}")
    print("vi du 3 phieu lech:")
    bad = [k for k in both if abs(phieu[k][1] - line[k]) > 1][:3]
    for k in bad:
        print(f"  {k} can_tra={phieu[k][1]} sl*dg={line[k]} trang_thai={phieu[k][2]}")
