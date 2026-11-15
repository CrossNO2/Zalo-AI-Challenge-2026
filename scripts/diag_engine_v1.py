import sys, re, os
sys.argv = ["x"]
sys.path.insert(0, r"D:\Github\Zalo AI Challenge\scripts")
import engine_v1 as E
sys.stdout.reconfigure(encoding="utf-8")
sid = "biz_106"
dp = os.path.join(E.DATA, sid)
tables = E.read_store(dp)
print(f"== {sid}: so bang doc duoc = {len(tables)} ==")
for T in tables:
    print(f"\n-- {T['file']} | sheet '{T['sheet']}' | {len(T['data'])} dong | header({len(T['raw'])}): {T['raw'][:12]}")
srcs = E.merge_sources(tables)
print(f"\n== sau merge: {len(srcs)} nguon ==")
for S in srcs:
    print(f"-- {S['file']} sheets={S['sheets'][:3]} rows={len(S['data'])}")
    print(f"   bills idx={S['bills']} -> {[S['raw'][i] for i in S['bills']]}")
    print(f"   monies idx={S['monies']} -> {[S['raw'][i] for i in S['monies']]}")
    print(f"   dates idx={S['dates']} -> {[S['raw'][i] for i in S['dates']]}")
