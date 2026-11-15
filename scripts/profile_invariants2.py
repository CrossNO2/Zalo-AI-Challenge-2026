import os, re, csv, sqlite3, zipfile, collections
import xml.etree.ElementTree as ET
ROOT = r"D:\Github\Zalo AI Challenge"
CANON = {"train": (os.path.join(ROOT,"train","train","data"), r"^biz_\d{3}$"),
         "public": (os.path.join(ROOT,"public_test","public_test","data"), r"^dev_\d{3}$")}
OUT = os.path.join(ROOT, "reports", "invariant_profile2")
M = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
RR = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}"
PR = "{http://schemas.openxmlformats.org/package/2006/relationships}"
BILL_W = ["bill","ma don","madon","ma hoa don","mahoadon","so don","so hd","ma hd","order","bill"]
MONEY_W = ["tien","tong","gia tri","amount","thanh tien","tri gia","tong tien"]
MONEY_X = ["sl","so luong","don gia","dvt","ti le","%","phan tram","ngay","gio","thu"]

def fold(s):
    s = str(s or "").lower().replace("\u0111","d").replace("đ","d")
    import unicodedata
    s = unicodedata.normalize("NFD", s)
    return "".join(c for c in s if unicodedata.category(c) != "Mn").strip()

def money(s):
    s = (s or "").strip().lower().replace("vnd","").replace("\u0111","").replace("đ","").replace(" ","")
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

def read_csv(p):
    for enc in ("utf-8-sig","utf-8","cp1258","latin-1"):
        try:
            with open(p, encoding=enc, newline="") as f: return list(csv.reader(f)), enc
        except UnicodeDecodeError: continue
    return [], None

def read_xlsx(p):
    out = []
    with zipfile.ZipFile(p) as z:
        names = set(z.namelist()); ss = []
        if "xl/sharedStrings.xml" in names:
            for si in ET.fromstring(z.read("xl/sharedStrings.xml")).iter(M+"si"):
                ss.append("".join(t.text or "" for t in si.iter(M+"t")))
        rels = {}
        if "xl/_rels/workbook.xml.rels" in names:
            for rel in ET.fromstring(z.read("xl/_rels/workbook.xml.rels")).iter(PR+"Relationship"):
                rels[rel.get("Id")] = rel.get("Target").lstrip("/")
        for sh in ET.fromstring(z.read("xl/workbook.xml")).iter(M+"sheet"):
            tgt = rels.get(sh.get(RR+"id"), "")
            if not tgt.startswith("xl/"): tgt = "xl/" + tgt
            rows = []
            if tgt in names:
                with z.open(tgt) as fh:
                    for _, row in ET.iterparse(fh, events=("end",)):
                        if row.tag != M+"row": continue
                        vals = {}
                        for c in row.iter(M+"c"):
                            idx = 0
                            for ch in "".join(x for x in c.get("r") if x.isalpha()): idx = idx*26 + ord(ch)-64
                            t = c.get("t"); v = c.find(M+"v")
                            try:
                                if t == "s" and v is not None: val = ss[int(v.text)]
                                elif t == "inlineStr": val = "".join(x.text or "" for x in c.iter(M+"t"))
                                else: val = v.text if v is not None else ""
                            except Exception: val = ""
                            vals[idx-1] = val
                        rows.append([vals.get(i,"") for i in range(max(vals)+1)] if vals else [])
                        row.clear()
            out.append((sh.get("name"), rows))
    return out

def read_sqlite(p):
    con = sqlite3.connect("file:" + p + "?mode=ro", uri=True); out = []
    for (t,) in con.execute("select name from sqlite_master where type='table'"):
        cols = [r[1] for r in con.execute(f"pragma table_info('{t}')")]
        rows = [["" if x is None else str(x) for x in r] for r in con.execute(f"select * from [{t}]")]
        out.append((t, [cols] + rows))
    con.close(); return out

def pick_header(rows):
    cnt = [sum(1 for c in r if str(c).strip() and not re.fullmatch(r"[-\d.,\s%]+", str(c).strip())) for r in rows[:15]]
    if not cnt: return 0
    mx = max(cnt)
    for i, n in enumerate(cnt):
        if n >= max(2, 0.7*mx): return i
    return 0

def table(sid, file, sheet, rows):
    if not rows or len(rows) < 3: return None
    h = pick_header(rows)
    raw = [str(c).strip() for c in rows[h]]
    data = [[(str(r[i]).strip() if i < len(r) else "") for i in range(len(raw))]
            for r in rows[h+1:] if any(str(c).strip() for c in r)]
    hdr = [fold(x) for x in raw]
    bills = [i for i,x in enumerate(hdr) if x and any(w in x for w in BILL_W)]
    moneys = []
    for i,x in enumerate(hdr):
        if not x or i in bills or any(w in x for w in MONEY_X): continue
        if not any(w in x for w in MONEY_W): continue
        vals = [r[i] for r in data if r[i]]
        if len(vals) >= 5 and sum(1 for v in vals if money(v) is not None)/len(vals) >= 0.8: moneys.append(i)
    return {"sid": sid, "file": file, "sheet": sheet or "", "raw": raw, "data": data, "bills": bills, "moneys": moneys}

def load(sid, dp):
    out = []
    for f in sorted(os.listdir(dp)):
        p = os.path.join(dp, f)
        if not os.path.isfile(p): continue
        ext = f.lower().rsplit(".",1)[-1]
        try:
            if ext == "csv":
                rows, _ = read_csv(p); t = table(sid, f, "", rows)
                if t: out.append(t)
            elif ext == "xlsx":
                for sn, rows in read_xlsx(p):
                    t = table(sid, f, sn, rows)
                    if t: out.append(t)
            elif ext in ("sqlite","db"):
                for tn, rows in read_sqlite(p):
                    t = table(sid, f, tn, rows)
                    if t: out.append(t)
        except Exception as e:
            print(f"  LOI {sid}/{f}: {type(e).__name__}: {e}")
    return out

def agg_detail(T, bi, mi, dedup):
    s = collections.defaultdict(float); seen = set()
    for r in T["data"]:
        b = r[bi]
        if not b: continue
        if dedup:
            k = tuple(r)
            if k in seen: continue
            seen.add(k)
        v = money(r[mi])
        if v is not None: s[b] += v
    return s

def hdr_map(T, bi, mi):
    m = {}
    for r in T["data"]:
        b = r[bi]; v = money(r[mi])
        if b and v is not None and b not in m: m[b] = v
    return m

def pairs_for(tables):
    res = []
    for D in tables:
        for bi in D["bills"]:
            for mi in D["moneys"]:
                for H in tables:
                    if H is D: continue
                    for bh in H["bills"]:
                        for mh in H["moneys"]:
                            h = hdr_map(H, bh, mh)
                            if len(h) < 5: continue
                            for dedup in (False, True):
                                s = agg_detail(D, bi, mi, dedup)
                                common = [b for b in s if b in h]
                                if len(common) < 5: continue
                                ok = sum(1 for b in common if abs(s[b]-h[b]) <= 1)
                                res.append({"detail": f"{D['file']}|{D['sheet']}|{D['raw'][mi]}",
                                            "header": f"{H['file']}|{H['sheet']}|{H['raw'][mh]}",
                                            "dedup": dedup, "n": len(common),
                                            "exact": round(ok/len(common),4)})
    return res

def main():
    os.makedirs(OUT, exist_ok=True)
    summary = []
    for split, (base, pat) in CANON.items():
        for sid in sorted(d for d in os.listdir(base) if re.match(pat, d)):
            dp = os.path.join(base, sid)
            tables = load(sid, dp)
            pr = pairs_for(tables)
            best = max(pr, key=lambda r: (r["n"] >= 20, r["exact"], r["n"]), default=None)
            if best:
                print(f"{sid} [{split}] pairs={len(pr)} best exact={best['exact']} n={best['n']} dedup={best['dedup']} | {best['detail'][:55]} -> {best['header'][:55]}")
            else:
                print(f"{sid} [{split}] pairs=0")
            summary.append({"sid": sid, "split": split, "pairs": len(pr), "best": best})
    import json
    json.dump(summary, open(os.path.join(OUT, "summary.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"\nDa ghi: {os.path.join(OUT, 'summary.json')}")
    print("CHI DO. Chua dat nguong. Nguong dat sau khi xem phan bo tren TRAIN.")

if __name__ == "__main__":
    main()
