# scripts/profile_invariants.py - CHI DOC. Do phan du R = S - H va Invariant B. KHONG dat nguong.
import os, re, csv, json, sqlite3, zipfile, datetime, unicodedata, collections
import xml.etree.ElementTree as ET

ROOT = r"D:\Github\Zalo AI Challenge"
OUT = os.path.join(ROOT, "reports", "invariant_profile")
SKIP = {".venv", ".venv_qwen35", "experiments", "scratch", "submissions", "reports",
        "src", "scripts", "tests", "__pycache__"}
STORE_RE = re.compile(r"^(biz|dev)_\d{3}$")
M = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
RR = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}"
PR = "{http://schemas.openxmlformats.org/package/2006/relationships}"
EPOCH = datetime.datetime(1899, 12, 30)
BILL_W = ["bill", "ma don", "madon", "ma hoa don", "mahoadon", "don so", "so don", "ma hd", "so hd", "order"]
MONEY_W = ["tien", "tong", "gia tri", "amount", "total", "thanh toan", "khach tra", "hang hoa"]
MONEY_X = re.compile(r"\bsl\b|so luong|don gia|dvt|ti le|%|phan tram|so ky|so kho")
SUMMARY_CELL = re.compile(r"tong|cong|tong ngay|cong ngay|tong cong|tong thang|tong ky")
DATE_W = ["ngay", "date", "thg"]
ERRS = []

def fold(s):
    s = unicodedata.normalize("NFD", str(s or "").lower())
    s = "".join(c for c in s if unicodedata.category(c) != "Mn").replace("\u0111", "d")
    return re.sub(r"\s+", " ", s).strip()

def parse_money(v):
    s = str(v or "").strip().lower().replace("vnd", "").replace("\u0111", "").replace("\u0111", "").replace(" ", "")
    if not s: return None
    m = re.fullmatch(r"(-?\d+)(?:[.,](\d+))?tr(\d{1,3})?", s)
    if m:
        w, fr, sub = m.group(1), m.group(2), m.group(3)
        if fr: return float(w + "." + fr) * 1e6
        return float(int(w) * 1000000 + (int(sub) * 1000 if sub else 0))
    m = re.fullmatch(r"(-?\d+(?:[.,]\d+)?)k", s)
    if m: return float(m.group(1).replace(",", ".")) * 1000
    if re.fullmatch(r"-?\d{1,3}(\.\d{3})+", s): return float(s.replace(".", ""))
    if re.fullmatch(r"-?\d{1,3}(,\d{3})+", s): return float(s.replace(",", ""))
    if re.fullmatch(r"-?\d+(\.\d+)?", s): return float(s)
    return None

def parse_date(v):
    s = str(v or "").strip()
    if not s: return None
    if re.fullmatch(r"\d{5}(\.\d+)?", s):
        return (EPOCH + datetime.timedelta(days=int(float(s)))).date()
    m = re.fullmatch(r"(\d{1,2})/(\d{1,2})/(\d{4})", s)
    if m:
        try: return datetime.date(int(m.group(3)), int(m.group(2)), int(m.group(1)))
        except ValueError: return None
    m = re.match(r"(\d{4})-(\d{2})-(\d{2})", s)
    if m:
        try: return datetime.date(int(m.group(1)), int(m.group(2)), int(m.group(3)))
        except ValueError: return None
    m = re.fullmatch(r"(\d{1,2}) thg (\d{1,2}) (\d{4})", fold(s))
    if m:
        try: return datetime.date(int(m.group(3)), int(m.group(2)), int(m.group(1)))
        except ValueError: return None
    return None

def is_bill(h):
    return any(w in h for w in BILL_W)

def read_csv(path):
    for enc in ("utf-8-sig", "utf-8", "cp1258", "latin-1"):
        try:
            with open(path, encoding=enc, newline="") as f:
                return list(csv.reader(f))
        except UnicodeDecodeError:
            continue
    return []

def read_xlsx(path):
    out = []
    with zipfile.ZipFile(path) as z:
        names = set(z.namelist())
        ss = []
        if "xl/sharedStrings.xml" in names:
            for si in ET.fromstring(z.read("xl/sharedStrings.xml")).iter(M + "si"):
                ss.append("".join(t.text or "" for t in si.iter(M + "t")))
        rels = {}
        if "xl/_rels/workbook.xml.rels" in names:
            for rel in ET.fromstring(z.read("xl/_rels/workbook.xml.rels")).iter(PR + "Relationship"):
                rels[rel.get("Id")] = rel.get("Target").lstrip("/")
        wb = ET.fromstring(z.read("xl/workbook.xml"))
        for sh in wb.iter(M + "sheet"):
            tgt = rels.get(sh.get(RR + "id"), "")
            if not tgt.startswith("xl/"): tgt = "xl/" + tgt
            rows = []
            if tgt in names:
                with z.open(tgt) as fh:
                    for _, row in ET.iterparse(fh, events=("end",)):
                        if row.tag != M + "row": continue
                        vals = {}
                        for c in row.iter(M + "c"):
                            letters = "".join(ch for ch in c.get("r") if ch.isalpha())
                            idx = 0
                            for ch in letters: idx = idx * 26 + ord(ch) - 64
                            t = c.get("t"); v = c.find(M + "v")
                            try:
                                if t == "s" and v is not None: val = ss[int(v.text)]
                                elif t == "inlineStr": val = "".join(x.text or "" for x in c.iter(M + "t"))
                                else: val = v.text if v is not None else ""
                            except (IndexError, ValueError, TypeError):
                                val = ""
                            vals[idx - 1] = val
                        rows.append([vals.get(i, "") for i in range(max(vals) + 1)] if vals else [])
                        row.clear()
            out.append((sh.get("name"), rows))
    return out

def read_sqlite(path):
    con = sqlite3.connect(f"file:{path}?mode=ro", uri=True)
    out = []
    for (t,) in con.execute("select name from sqlite_master where type='table'"):
        cols = [r[1] for r in con.execute(f"pragma table_info('{t}')")]
        rows = [["" if x is None else str(x) for x in r] for r in con.execute(f"select * from [{t}]")]
        out.append((t, [cols] + rows))
    con.close()
    return out

def pick_header(rows):
    cnt = []
    for r in rows[:15]:
        cnt.append(sum(1 for c in r if str(c).strip() and not re.fullmatch(r"[-\d.,\s%]+", str(c).strip())))
    if not cnt: return 0
    mx = max(cnt)
    for i, n in enumerate(cnt):
        if n >= max(2, 0.7 * mx): return i
    return 0

def make_table(store, file, sheet, rows):
    if not rows or len(rows) < 3: return None
    h = pick_header(rows)
    raw = [str(c).strip() for c in rows[h]]
    width = len(raw)
    data = []
    for r in rows[h + 1:]:
        if not any(str(c).strip() for c in r): continue
        data.append([(str(r[i]).strip() if i < len(r) else "") for i in range(width)])
    return {"store": store, "file": file, "sheet": sheet or "", "header_row": h,
            "header_raw": raw, "header": [fold(x) for x in raw], "rows": data}

def money_cols(t):
    out = []
    for i, h in enumerate(t["header"]):
        if not h or is_bill(h) or MONEY_X.search(h): continue
        if not any(w in h for w in MONEY_W): continue
        vals = [r[i] for r in t["rows"] if r[i]]
        if len(vals) < 5: continue
        ok = sum(1 for v in vals if parse_money(v) is not None)
        if ok / len(vals) >= 0.8: out.append(i)
    return out

def date_col(t):
    for i, h in enumerate(t["header"]):
        if not any(w in h for w in DATE_W) or is_bill(h): continue
        vals = [r[i] for r in t["rows"] if r[i]]
        if len(vals) < 5: continue
        if sum(1 for v in vals if parse_date(v)) / len(vals) >= 0.8: return i
    return None

def annotate(t):
    t["bill_cols"] = []
    for i, h in enumerate(t["header"]):
        if not h or not is_bill(h): continue
        vals = [r[i] for r in t["rows"] if r[i]]
        if len(vals) < 3: continue
        t["bill_cols"].append({"idx": i, "name": t["header_raw"][i], "n": len(vals),
                               "unique_ratio": round(len(set(vals)) / len(vals), 4)})
    t["money_cols"] = money_cols(t)
    t["date_col"] = date_col(t)
    return t

def is_summary(r, bcol):
    if bcol is not None and r[bcol]: return False
    return any(c and SUMMARY_CELL.fullmatch(fold(c)) for c in r)

def agg(t, bcol, mcol, dedup):
    sums = collections.defaultdict(float); seen = set()
    for r in t["rows"]:
        b = r[bcol]
        if not b: continue
        if dedup:
            k = tuple(r)
            if k in seen: continue
            seen.add(k)
        v = parse_money(r[mcol])
        if v is None: continue
        sums[b] += v
    return sums

def header_map(t, bcol, mcol):
    m = {}; dups = 0
    for r in t["rows"]:
        b = r[bcol]
        if not b: continue
        v = parse_money(r[mcol])
        if v is None: continue
        if b in m: dups += 1
        else: m[b] = v
    return m, dups

def q(sorted_abs, p):
    return sorted_abs[min(len(sorted_abs) - 1, int(p * (len(sorted_abs) - 1)))]

def compare(D, bd, md, H, bh, mh, dedup):
    s = agg(D, bd, md, dedup)
    h, dups = header_map(H, bh, mh)
    common = set(s) & set(h)
    if len(common) < 5: return None
    res = [(s[b] - h[b], h[b]) for b in common]
    ab = sorted(abs(x) for x, _ in res); n = len(res)
    return {"n_matched": n,
            "exact_rate": round(sum(1 for x, _ in res if abs(x) <= 1) / n, 4),
            "within_1pct_rate": round(sum(1 for x, hv in res if abs(x) <= 0.01 * max(1.0, abs(hv))) / n, 4),
            "p50_abs": round(q(ab, 0.5), 2), "p90_abs": round(q(ab, 0.9), 2), "p99_abs": round(q(ab, 0.99), 2),
            "pos_rate": round(sum(1 for x, _ in res if x > 1) / n, 4),
            "neg_rate": round(sum(1 for x, _ in res if x < -1) / n, 4),
            "detail_bills": len(s), "header_bills": len(h), "header_dup_keys": dups,
            "unmatched_detail": len(set(s) - set(h)), "unmatched_header": len(set(h) - set(s)),
            "dedup": dedup}

def inv_b(T, mc, bcol, dedup):
    dc = T["date_col"]
    if dc is None: return None
    summ = [r for r in T["rows"] if is_summary(r, bcol)]
    if not summ: return {"n_summary": 0}
    day = collections.defaultdict(float); seen = set()
    for r in T["rows"]:
        if is_summary(r, bcol): continue
        d = parse_date(r[dc]); v = parse_money(r[mc])
        if d is None or v is None: continue
        if dedup and bcol is not None:
            k = tuple(r)
            if k in seen: continue
            seen.add(k)
        day[d] += v
    res = []
    for r in summ:
        d = parse_date(r[dc]); v = parse_money(r[mc])
        if d is None or v is None: continue
        res.append(v - day.get(d, 0.0))
    if not res: return {"n_summary": len(summ), "n_resid": 0}
    ab = sorted(abs(x) for x in res); n = len(res)
    return {"n_summary": len(summ), "n_resid": n,
            "exact_rate": round(sum(1 for x in res if abs(x) <= 1) / n, 4),
            "p50_abs": round(q(ab, 0.5), 2), "p90_abs": round(q(ab, 0.9), 2),
            "pos_rate": round(sum(1 for x in res if x > 1) / n, 4),
            "neg_rate": round(sum(1 for x in res if x < -1) / n, 4), "dedup": dedup}

import sys as _sys
_sys.path.insert(0, r"D:\Github\Zalo AI Challenge\scripts")
from canonical_stores import canonical_stores as _cs
def discover():
    return {sid: [dp] for sid, (split, dp) in _cs().items()}
def discover_OLD():
    found = {}
    for dp, dn, fn in os.walk(ROOT):
        dn[:] = [d for d in dn if d not in SKIP and not d.startswith(".")]
        base = os.path.basename(dp)
        if STORE_RE.match(base) and fn:
            found.setdefault(base, []).append(dp)
    return found

def load_store(dp):
    tables = []
    for f in sorted(os.listdir(dp)):
        p = os.path.join(dp, f)
        if os.path.isdir(p): continue
        ext = f.lower().rsplit(".", 1)[-1]
        try:
            if ext == "csv":
                tables.append(make_table(os.path.basename(dp), f, "", read_csv(p)))
            elif ext == "xlsx":
                for sname, rows in read_xlsx(p):
                    tables.append(make_table(os.path.basename(dp), f, sname, rows))
            elif ext in ("sqlite", "db"):
                for t, rows in read_sqlite(p):
                    tables.append(make_table(os.path.basename(dp), f, t, rows))
        except Exception as e:
            ERRS.append(f"{os.path.basename(dp)}/{f}: {type(e).__name__}: {e}")
    return [annotate(t) for t in tables if t]

def tname(T, idx):
    return f"{T['file']}|{T['sheet']}|{T['header_raw'][idx]}"

def main():
    os.makedirs(OUT, exist_ok=True)
    stores = discover()
    train_found = sorted(s for s, dps in stores.items() if "train" in dps[0].lower())
    public_found = sorted(s for s, dps in stores.items() if "public" in dps[0].lower())
    print(f"Store tim thay tren dia: {len(stores)} | train: {len(train_found)} {train_found[:3]}... | public: {len(public_found)}")
    if not train_found:
        print("CANH BAO: khong tim thay du lieu store TRAIN (biz_*) tren dia. Kiem tra thu muc train.")
    pairs_all = []; b_all = []; per_store = {}
    for sid in sorted(stores):
        dp = stores[sid][0]
        split = "train" if "train" in dp.lower() else ("public" if "public" in dp.lower() else "unknown")
        tables = load_store(dp)
        dtabs = [T for T in tables if T["money_cols"] and any(b["unique_ratio"] < 0.9 for b in T["bill_cols"])]
        htabs = [T for T in tables if T["money_cols"] and any(b["unique_ratio"] >= 0.9 for b in T["bill_cols"])]
        sp = []
        for D in dtabs:
            for bd in [b for b in D["bill_cols"] if b["unique_ratio"] < 0.9]:
                for H in htabs:
                    if H is D: continue
                    for bh in [b for b in H["bill_cols"] if b["unique_ratio"] >= 0.9]:
                        for md in D["money_cols"]:
                            for mh in H["money_cols"]:
                                for dedup in (False, True):
                                    st = compare(D, bd["idx"], md, H, bh["idx"], mh, dedup)
                                    if st:
                                        rec = {"split": split, "store": sid,
                                               "detail": tname(D, md), "detail_bill": bd["name"],
                                               "header": tname(H, mh), "header_bill": bh["name"], **st}
                                        sp.append(rec)
        bres = []
        for T in tables:
            if T["date_col"] is None or not T["money_cols"]: continue
            bc = next((b["idx"] for b in T["bill_cols"]), None)
            for mc in T["money_cols"]:
                for dedup in (False, True):
                    rr = inv_b(T, mc, bc, dedup)
                    if rr and rr.get("n_resid"):
                        bres.append({"split": split, "store": sid, "table": tname(T, mc),
                                     "date_col": T["header_raw"][T["date_col"]], **rr})
        pairs_all += sp; b_all += bres
        best = max(sp, key=lambda r: (r["n_matched"] >= 20, r["exact_rate"]), default=None)
        per_store[sid] = {"split": split, "tables": len(tables), "pairs": len(sp), "b_checks": len(bres),
                          "best_pair": best}
        if best:
            print(f"{sid:8s} [{split}] tables={len(tables):2d} pairs={len(sp):3d} | "
                  f"best exact={best['exact_rate']:.3f} n={best['n_matched']} dedup={best['dedup']} "
                  f"p90={best['p90_abs']} | {best['detail'][:40]} -> {best['header'][:40]}")
        else:
            print(f"{sid:8s} [{split}] tables={len(tables):2d} pairs=0 (khong co cap chi tiet-header khop 5+ hoa don)")

    with open(os.path.join(OUT, "measurements.json"), "w", encoding="utf-8") as f:
        json.dump({"pairs": pairs_all, "invariant_b": b_all, "per_store": per_store, "errors": ERRS},
                  f, ensure_ascii=False, indent=1, default=str)
    if pairs_all:
        with open(os.path.join(OUT, "pairs.csv"), "w", encoding="utf-8-sig", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(pairs_all[0].keys())); w.writeheader(); w.writerows(pairs_all)
    if b_all:
        with open(os.path.join(OUT, "invariant_b.csv"), "w", encoding="utf-8-sig", newline="") as f:
            keys = sorted({k for r in b_all for k in r}); w = csv.DictWriter(f, fieldnames=keys)
            w.writeheader(); w.writerows(b_all)
    print(f"\nLoi doc: {len(ERRS)} (xem measurements.json)")
    print("KHONG co nguong pass/fail. Day chi la so do. Nguong dat sau khi xem phan bo tren TRAIN.")
    print(f"Da ghi vao {OUT}")

if __name__ == "__main__":
    main()

