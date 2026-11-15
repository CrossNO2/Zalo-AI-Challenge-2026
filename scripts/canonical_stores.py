import os, re
ROOT = r"D:\Github\Zalo AI Challenge"
CANON = {
    "train": (os.path.join(ROOT, "train", "train", "data"), r"^biz_\d{3}$"),
    "public": (os.path.join(ROOT, "public_test", "public_test", "data"), r"^dev_\d{3}$"),
}
def canonical_stores():
    out = {}
    for split, (base, pat) in CANON.items():
        if not os.path.isdir(base):
            raise SystemExit(f"KHONG CO thu muc {split}: {base}")
        ids = sorted(d for d in os.listdir(base) if re.match(pat, d) and os.path.isdir(os.path.join(base, d)))
        for sid in ids:
            out[sid] = (split, os.path.join(base, sid))
    return out
if __name__ == "__main__":
    s = canonical_stores()
    tr = [k for k, v in s.items() if v[0] == "train"]
    pu = [k for k, v in s.items() if v[0] == "public"]
    print(f"train: {len(tr)} | public: {len(pu)} | tong: {len(s)}")
    for sid in sorted(s):
        split, dp = s[sid]
        n = len([f for f in os.listdir(dp) if os.path.isfile(os.path.join(dp, f))])
        print(f"  {sid} [{split}] {n} file  {dp}")
