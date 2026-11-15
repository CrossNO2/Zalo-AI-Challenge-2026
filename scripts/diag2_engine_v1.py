import sys, os
sys.argv = ["x"]
sys.path.insert(0, r"D:\Github\Zalo AI Challenge\scripts")
import engine_v1 as E
sys.stdout.reconfigure(encoding="utf-8")
dp = os.path.join(E.DATA, "biz_106")
srcs = [S for S in E.merge_sources(E.read_store(dp)) if S["bills"] and S["monies"]]
H = next(S for S in srcs if S["file"] == "DanhSachHoaDon.xlsx")
bh, mh, di = H["bills"][0], H["monies"][0], H["dates"][0]
hdr = E.bill_first(H, bh, mh, di)
print(f"header: {len(hdr)} hoa don")
allb = {}
for S in srcs:
    if S["file"] == "DanhSachHoaDon.xlsx": continue
    for bd in S["bills"]:
        for md in S["monies"]:
            for dedup in (False, True):
                s = E.bill_sums(S, bd, md, dedup)
                common = [b for b in s if b in hdr]
                ok = sum(1 for b in common if abs(s[b] - hdr[b][0]) <= 1)
                print(f"{S['file']} dedup={dedup}: hoa_don_khop={len(common)} exact={ok/max(1,len(common)):.3f}")
    for r in S["data"]:
        pass
for S in srcs:
    if S["file"] == "DanhSachHoaDon.xlsx": continue
    s = E.bill_sums(S, S["bills"][0], S["monies"][0], False)
    for b in s: allb.setdefault(b, set()).add(S["file"])
both = [b for b, f in allb.items() if len(f) > 1]
print(f"hoa don co dong o nhieu file chi tiet: {len(both)} / {len(allb)}")
