import sys, os
sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, r"D:\Github\Zalo AI Challenge\scripts")
import engine_v1 as E
for sid in E.STORES:
    print(f"\n== {sid} ==")
    for S in E.merge_sources(E.read_store(os.path.join(E.DATA, sid))):
        cols = [c for c in S["raw"] if any(k in E.fold(c) for k in ["nhap", "ncc", "phieu", "nha cung", "don gia", "so luong", "ma hang", "thanh tien", "can tra"])]
        if not cols and "nhap" not in E.fold(S["file"]): continue
        print(f"  {S['file']} {S['sheets'][:1]} dong={len(S['data'])}")
        print(f"     cot: {S['raw']}")
