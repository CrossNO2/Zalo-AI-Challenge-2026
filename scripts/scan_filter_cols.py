import sys, os, re
sys.argv = ["x"]
sys.path.insert(0, r"D:\Github\Zalo AI Challenge\scripts")
import engine_v1 as E
sys.stdout.reconfigure(encoding="utf-8")

KEYS = {
    "NHOM_HANG": ["nhom", "category", "loai hang"],
    "HOAT_CHAT": ["hoat chat", "hoatchat", "thanh phan"],
    "TEN_HANG": ["ten hang", "tenhang", "hang hoa", "mon", "san pham", "ten san pham"],
    "MA_HANG": ["ma hang", "mahang", "ma sp", "ma san pham", "sku", "ma barcode", "mabarcode"],
    "NHOM_KHACH": ["loai khach", "nhom khach", "doi tuong", "kieu khach", "khach"],
}

def match_keys(hk):
    out = []
    for name, ks in KEYS.items():
        if any(k in hk for k in ks):
            out.append(name)
    return out

for sid in E.STORES:
    dp = os.path.join(E.DATA, sid)
    tables = E.read_store(dp)
    print(f"\n== {sid} ({len(tables)} bang) ==")
    seen = set()
    for T in tables:
        hits = {}
        for i, hk in enumerate(T["hk"]):
            for cat in match_keys(hk):
                hits.setdefault(cat, []).append(T["raw"][i])
        if not hits:
            continue
        key = (T["file"], T["sheet"])
        if key in seen: continue
        seen.add(key)
        nrows = len(T["data"])
        print(f"  {T['file']} [{T['sheet']}] {nrows} dong")
        for cat, cols in hits.items():
            print(f"     {cat}: {cols}")
    if not seen:
        print("  KHONG tim thay cot loc nao")
