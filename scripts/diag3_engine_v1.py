import sys, os
sys.argv = ["x"]
sys.path.insert(0, r"D:\Github\Zalo AI Challenge\scripts")
import engine_v1 as E
sys.stdout.reconfigure(encoding="utf-8")
dp = os.path.join(E.DATA, "biz_106")
srcs = [S for S in E.merge_sources(E.read_store(dp)) if S["bills"] and S["monies"]]
print("nguon co bills+monies:", [S["file"] for S in srcs])
H_list = [S for S in srcs if S["dates"]]
print("nguon co dates (ung vien H):", [S["file"] for S in H_list])
for D in srcs:
    for H in H_list:
        if H is D: continue
        di = H["dates"][0]
        for bd in D["bills"]:
            for md in D["monies"]:
                for bh in H["bills"]:
                    for mh in H["monies"]:
                        h = E.bill_first(H, bh, mh, di)
                        for dedup in (False, True):
                            s = E.bill_sums(D, bd, md, dedup)
                            common = [b for b in s if b in h]
                            if not common: continue
                            ok = sum(1 for b in common if abs(s[b] - h[b][0]) <= 1)
                            print(f"D={D['file']} H={H['file']} [{H['raw'][mh]}] dedup={dedup} n={len(common)} exact={ok/len(common):.3f}")
