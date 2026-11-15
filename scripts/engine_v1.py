import os, re, csv, json, sqlite3, zipfile, datetime, unicodedata, collections, sys
import xml.etree.ElementTree as ET
sys.stdout.reconfigure(encoding="utf-8")

ROOT = r"D:\Github\Zalo AI Challenge"
DATA = os.path.join(ROOT, "train", "train", "data")
QS = os.path.join(ROOT, "train", "train", "questions.jsonl")
AS = os.path.join(ROOT, "train", "train", "answers.jsonl")
OUT = os.path.join(ROOT, "reports", "engine_v1")
STORES = ["biz_106", "biz_108", "biz_109", "biz_119", "biz_120", "biz_128"]
M = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
RR = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}"
PR = "{http://schemas.openxmlformats.org/package/2006/relationships}"
EPOCH = datetime.datetime(1899, 12, 30)

BILL_K = ["bill", "madon", "mahoadon", "hoadon", "donso", "sodon", "sohd", "mahd", "order", "sobill", "madh"]
MONEY_K = ["tien", "tong", "giatri", "trigia", "thanhtien", "amount"]
MONEY_BAD = ["sl", "soluong", "dongia", "dvt", "tile", "%", "phantram", "ngay", "gio", "thu", "giam",
             "khuyen", "voucher", "ship", "phi", "thue", "vat", "von", "no", "con", "hoan", "tra", "nop"]
DATE_K = ["ngay", "thg", "date", "thoigian", "thoigiantao", "giobán", "gioban", "giotao"]
STAT_K = ["trangthai", "tinhtrang", "tiendo", "ghichu"]
CANCEL_RE = re.compile(r"\bhuy\b|\bhuy don\b|tra hang|hoan tra|\bda tra\b|tra lai")
ABBR = [(r"\bdc\b", "duoc"), (r"\bhqua\b", "hom qua"), (r"\bhnay\b", "hom nay"), (r"\bbnay\b", "hom nay"),
        (r"\bdthu\b", "doanh thu"), (r"\bbnhiu\b", "bao nhieu"), (r"\bbnhieu\b", "bao nhieu"),
        (r"\bbn\b", "bao nhieu"), (r"\bnhiu\b", "nhieu"), (r"\btrc\b", "truoc"), (r"\bko\b", "khong"),
        (r"\bbans\b", "ban"), (r"\btotal\b", "tong"), (r"\brevenue\b", "doanh thu")]

def fold(s):
    s = unicodedata.normalize("NFD", str(s or "").lower().replace("\u0111", "d"))
    s = "".join(c for c in s if unicodedata.category(c) != "Mn")
    return re.sub(r"\s+", " ", s).strip()

def nq(s):
    f = fold(s)
    for p, r in ABBR:
        f = re.sub(p, r, f)
    return re.sub(r"\s+", " ", f).strip()

def money(s):
    s = str(s or "").strip().lower().replace("vnd", "").replace("\u0111", "").replace(" ", "")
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

def _d(y, mo, d):
    try: return datetime.date(int(y), int(mo), int(d))
    except ValueError: return None

def pdate(s):
    s = str(s or "").strip()
    if not s: return None
    if re.fullmatch(r"\d{5}(\.\d+)?", s):
        return (EPOCH + datetime.timedelta(days=int(float(s)))).date()
    m = re.match(r"(\d{1,2})/(\d{1,2})/(\d{4})$", s)
    if m: return _d(m.group(3), m.group(2), m.group(1))
    m = re.match(r"(\d{4})-(\d{2})-(\d{2})", s)
    if m: return _d(m.group(1), m.group(2), m.group(3))
    m = re.fullmatch(r"(\d{1,2}) thg (\d{1,2}) (\d{4})", fold(s))
    if m: return _d(m.group(3), m.group(2), m.group(1))
    return None

def read_csv(p):
    for enc in ("utf-8-sig", "utf-8", "cp1258", "latin-1"):
        try:
            with open(p, encoding=enc, newline="") as f:
                return list(csv.reader(f))
        except UnicodeDecodeError:
            continue
    return []

def read_xlsx(p):
    out = []
    with zipfile.ZipFile(p) as z:
        names = set(z.namelist()); ss = []
        if "xl/sharedStrings.xml" in names:
            for si in ET.fromstring(z.read("xl/sharedStrings.xml")).iter(M + "si"):
                ss.append("".join(t.text or "" for t in si.iter(M + "t")))
        rels = {}
        if "xl/_rels/workbook.xml.rels" in names:
            for rel in ET.fromstring(z.read("xl/_rels/workbook.xml.rels")).iter(PR + "Relationship"):
                rels[rel.get("Id")] = rel.get("Target").lstrip("/")
        for sh in ET.fromstring(z.read("xl/workbook.xml")).iter(M + "sheet"):
            tgt = rels.get(sh.get(RR + "id"), "")
            if not tgt.startswith("xl/"): tgt = "xl/" + tgt
            rows = []
            if tgt in names:
                with z.open(tgt) as fh:
                    for _, row in ET.iterparse(fh, events=("end",)):
                        if row.tag != M + "row": continue
                        vals = {}
                        for c in row.iter(M + "c"):
                            idx = 0
                            for ch in "".join(x for x in c.get("r") if x.isalpha()):
                                idx = idx * 26 + ord(ch) - 64
                            t = c.get("t"); v = c.find(M + "v")
                            try:
                                if t == "s" and v is not None: val = ss[int(v.text)]
                                elif t == "inlineStr": val = "".join(x.text or "" for x in c.iter(M + "t"))
                                else: val = v.text if v is not None else ""
                            except Exception:
                                val = ""
                            vals[idx - 1] = val
                        rows.append([vals.get(i, "") for i in range(max(vals) + 1)] if vals else [])
                        row.clear()
            out.append((sh.get("name"), rows))
    return out

def read_sqlite(p):
    uri = "file:" + p.replace("\\", "/") + "?mode=ro"
    con = sqlite3.connect(uri, uri=True); out = []
    for (t,) in con.execute("select name from sqlite_master where type='table'"):
        cols = [r[1] for r in con.execute(f"pragma table_info('{t}')")]
        rows = [["" if x is None else str(x) for x in r] for r in con.execute(f"select * from [{t}]")]
        out.append((t, [cols] + rows))
    con.close()
    return out

def pick_header(rows):
    cnt = [sum(1 for c in r if str(c).strip() and not re.fullmatch(r"[-\d.,\s%]+", str(c).strip())) for r in rows[:15]]
    if not cnt: return 0
    mx = max(cnt)
    for i, n in enumerate(cnt):
        if n >= max(2, 0.7 * mx): return i
    return 0

def make_table(file, sheet, rows):
    if not rows or len(rows) < 3: return None
    h = pick_header(rows)
    raw = [str(c).strip() for c in rows[h]]
    w = len(raw)
    data = [[(str(r[i]).strip() if i < len(r) else "") for i in range(w)]
            for r in rows[h + 1:] if any(str(c).strip() for c in r)]
    hf = [fold(x) for x in raw]
    hk = [re.sub(r"\s", "", x) for x in hf]
    return {"file": file, "sheet": sheet or "", "raw": raw, "hf": hf, "hk": hk, "data": data}

def read_store(dp):
    tables = []
    for f in sorted(os.listdir(dp)):
        p = os.path.join(dp, f)
        if not os.path.isfile(p): continue
        ext = f.lower().rsplit(".", 1)[-1]
        try:
            if ext == "csv":
                T = make_table(f, "", read_csv(p))
                if T: tables.append(T)
            elif ext == "xlsx":
                for sn, rows in read_xlsx(p):
                    T = make_table(f, sn, rows)
                    if T: tables.append(T)
            elif ext in ("sqlite", "db"):
                for tn, rows in read_sqlite(p):
                    T = make_table(f, tn, rows)
                    if T: tables.append(T)
        except Exception as e:
            print(f"  LOI doc {f}: {type(e).__name__}: {e}")
    return tables

def annotate(S):
    hk = S["hk"]; rows = S["data"]; n = max(1, len(rows))
    def vals(i): return [r[i] for r in rows if i < len(r) and r[i] != ""]
    bills = []
    for i, k in enumerate(hk):
        if "gia" in k: continue
        if any(b in k for b in BILL_K) and len(vals(i)) >= 0.5 * n:
            bills.append(i)
    monies = []
    for i, k in enumerate(hk):
        if any(b in k for b in MONEY_BAD) or not any(m in k for m in MONEY_K): continue
        v = vals(i)
        if len(v) >= 5 and sum(1 for x in v if money(x) is not None) / len(v) >= 0.8:
            monies.append(i)
    dates = []
    for i, k in enumerate(hk):
        if not any(x in k for x in DATE_K): continue
        v = vals(i)
        if len(v) >= 5 and sum(1 for x in v if pdate(x)) / len(v) >= 0.8:
            dates.append((0 if ("ngay" in k or "date" in k) else 1, i))
    S["bills"] = bills
    S["monies"] = monies
    S["dates"] = [i for _, i in sorted(dates)]
    S["stat"] = [i for i, k in enumerate(hk) if any(x in k for x in STAT_K)]
    return S

def merge_sources(tables):
    g = collections.OrderedDict()
    for T in tables:
        g.setdefault((T["file"], tuple(T["hk"])), []).append(T)
    out = []
    for (f, hk), Ts in g.items():
        S = {"file": f, "sheets": [t["sheet"] for t in Ts], "raw": Ts[0]["raw"], "hk": list(hk),
             "data": [r for t in Ts for r in t["data"]]}
        out.append(annotate(S))
    return out

def is_summary(b):
    return bool(re.search(r"\btong\b|\bcong\b", fold(b)))

def bill_sums(S, bi, mi, dedup):
    s = collections.defaultdict(float); seen = set()
    for r in S["data"]:
        b = r[bi] if bi < len(r) else ""
        if not b or is_summary(b): continue
        if dedup:
            k = tuple(r)
            if k in seen: continue
            seen.add(k)
        v = money(r[mi]) if mi < len(r) else None
        if v is not None: s[b] += v
    return dict(s)

def bill_first(S, bi, mi, di):
    m = {}
    for r in S["data"]:
        b = r[bi] if bi < len(r) else ""
        if not b or is_summary(b) or b in m: continue
        v = money(r[mi]) if mi < len(r) else None
        d = pdate(r[di]) if di < len(r) else None
        if v is None or d is None: continue
        m[b] = (v, d)
    return m

def row_cancel(S, r):
    for i in S["stat"]:
        if i < len(r) and CANCEL_RE.search(fold(r[i])): return True
    return False

def build_store(sid):
    dp = os.path.join(DATA, sid)
    srcs = [S for S in merge_sources(read_store(dp)) if S["bills"] and S["monies"]]
    best = None; cs = {}; ch = {}
    for D in srcs:
        for bd in D["bills"]:
            for md in D["monies"]:
                for H in srcs:
                    if H is D or not H["dates"]: continue
                    di = H["dates"][0]
                    for bh in H["bills"]:
                        for mh in H["monies"]:
                            for dedup in (False, True):
                                ks = (id(D), bd, md, dedup)
                                if ks not in cs: cs[ks] = bill_sums(D, bd, md, dedup)
                                kh = (id(H), bh, mh, di)
                                if kh not in ch: ch[kh] = bill_first(H, bh, mh, di)
                                s = cs[ks]; h = ch[kh]
                                common = [b for b in s if b in h]
                                if len(common) < 20: continue
                                ok = sum(1 for b in common if abs(s[b] - h[b][0]) <= 1)
                                ex = ok / len(common)
                                if ex >= 0.98 and (best is None or (ex, len(common)) > (best["exact"], best["n"])):
                                    best = {"D": D, "bd": bd, "md": md, "H": H, "bh": bh, "mh": mh, "di": di,
                                            "dedup": dedup, "exact": round(ex, 4), "n": len(common), "s": s}
    if best is None: return None
    H = best["H"]; bh = best["bh"]; di = best["di"]
    hdr_date = {}
    for r in H["data"]:
        b = r[bh] if bh < len(r) else ""
        if not b or is_summary(b) or b in hdr_date: continue
        d = pdate(r[di]) if di < len(r) else None
        if d: hdr_date[b] = d
    cancelled = set()
    for S, bi in [(best["D"], best["bd"]), (H, bh)]:
        for r in S["data"]:
            b = r[bi] if bi < len(r) else ""
            if b and row_cancel(S, r): cancelled.add(b)
    best["hdr_date"] = hdr_date
    best["cancelled"] = cancelled
    return best

def month_end(y, m):
    return datetime.date(y + (m == 12), m % 12 + 1, 1) - datetime.timedelta(days=1)

def parse_period(f, asof):
    def clip(s, e, lab):
        if s > asof: return None
        return (s, min(e, asof), lab)
    m = re.search(r"(\d+)\s*ngay gan nhat", f)
    if m:
        n = int(m.group(1)); return clip(asof - datetime.timedelta(days=n - 1), asof, "LAST_N")
    m = re.search(r"(?<![\d/])(\d{1,2})/(\d{1,2})/(\d{4})(?![\d/])", f)
    if m:
        dd = _d(m.group(3), m.group(2), m.group(1))
        return clip(dd, dd, "DAY") if dd else None
    m = re.search(r"quy\s*([1-4])\s*(?:/|nam)?\s*(\d{4})", f)
    if m:
        q, y = int(m.group(1)), int(m.group(2))
        return clip(datetime.date(y, 3 * (q - 1) + 1, 1), month_end(y, 3 * q), "QUARTER")
    m = re.search(r"(?:thang|th|t)\s*(\d{1,2})\s*(?:/|nam)\s*(\d{4})", f) or \
        re.search(r"(?<![\d/])(\d{1,2})/(\d{4})(?![\d/])", f)
    if m:
        mo, y = int(m.group(1)), int(m.group(2))
        if not 1 <= mo <= 12: return None
        return clip(datetime.date(y, mo, 1), month_end(y, mo), "MONTH")
    if re.search(r"thang nay|thang hien tai", f):
        return (asof.replace(day=1), asof, "THIS_MONTH")
    m = re.search(r"(?:thang|th)\s*(\d{1,2})(?![\d/])", f)
    if m:
        mo = int(m.group(1))
        if not 1 <= mo <= 12: return None
        s = datetime.date(asof.year, mo, 1)
        if s > asof: s = datetime.date(asof.year - 1, mo, 1)
        return clip(s, month_end(s.year, mo), "MONTH_NOYEAR")
    m = re.search(r"\bnam\s*(\d{4})\b", f)
    if m:
        y = int(m.group(1))
        return clip(datetime.date(y, 1, 1), datetime.date(y, 12, 31), "YEAR")
    if re.search(r"\bhom nay\b|\bbua nay\b", f): return (asof, asof, "TODAY")
    if re.search(r"\bhom qua\b|\bbua qua\b", f):
        d = asof - datetime.timedelta(days=1); return (d, d, "YESTERDAY")
    return None

EXCL = re.compile(r"%|phan tram|trung binh|binh quan|moi don|cao nhat|nhieu nhat|lon nhat|ngay nao|hom nao|"
                  r"thang nao|lien|tung thang|moi thang|\btop\b|san pham|mat hang|\bmon\b|khach|nhan vien|\bnv\b|"
                  r"kenh|tra bang|thanh toan|so voi|hon hay|kem hon|tang|giam|chenh|huy|tra hang|\bly\b|\bchai\b|"
                  r"\blon\b|\bcai\b|\bphan\b|\bhop\b|\bgoi\b|\bvien\b|\btuyp\b|\bcay\b|\bkg\b|\bthung\b|\bdia\b|"
                  r"ca sang|ca chieu|\bai\b|co phai|tien mat|zalo|tai quay|don gia|\bgia\b|\bno\b|cong no|"
                  r"\bton\b|\bkho\b|\bnhap\b|\blai\b|loi nhuan|gia von|\bdung\b|\bkhong\b|\bsai\b")
OC = re.compile(r"(bao nhieu|may|so|dem so|dem)\s*(don|bill|hoa don|don hang)\b|\bso don\b|\bso bill\b")
MW = re.compile(r"doanh thu|dthu|\btien\b|tong cong|tong tien|tong gia tri")
AM = re.compile(r"bao nhieu|nhieu tien")

def classify(f):
    if EXCL.search(f): return None
    if OC.search(f): return "ORDER_COUNT"
    if MW.search(f) and AM.search(f): return "REVENUE_SHORT"
    return None

def period_bills(best, s, e):
    return [b for b, d in best["hdr_date"].items() if s <= d <= e and b not in best["cancelled"]]

def main():
    os.makedirs(OUT, exist_ok=True)
    qs = [json.loads(l) for l in open(QS, encoding="utf-8") if l.strip()]
    gold = {}
    for l in open(AS, encoding="utf-8"):
        if l.strip():
            a = json.loads(l); gold[a["id"]] = a
    built = {}
    print("== CAU HINH STORE (tu do, khong dung dap an) ==")
    for sid in STORES:
        best = build_store(sid)
        built[sid] = best
        if best:
            print(f"{sid}: CHI TIET={best['D']['file']}{best['D']['sheets'][:2]} [{best['D']['raw'][best['md']]}] "
                  f"| HOA DON={best['H']['file']}{best['H']['sheets'][:2]} [{best['H']['raw'][best['mh']]}] "
                  f"ngay=[{best['H']['raw'][best['di']]}] | dedup={best['dedup']} exact={best['exact']} n={best['n']} "
                  f"| hoa_don={len(best['hdr_date'])} huy={len(best['cancelled'])}")
        else:
            print(f"{sid}: KHONG CO CAP (exact>=0.98, n>=20) -> abstain toan bo")
    rows = []
    for q in qs:
        sid = q["business_id"]
        if sid not in STORES: continue
        f = nq(q["question"])
        intent = classify(f)
        if intent is None: continue
        g = gold.get(q["id"], {})
        asof = datetime.date.fromisoformat(q["as_of_date"])
        rec = {"id": q["id"], "store": sid, "intent": intent, "period": "", "engine": "",
               "gold": g.get("answer"), "gold_type": g.get("type"), "status": "", "reason": "",
               "question": q["question"]}
        best = built.get(sid)
        per = parse_period(f, asof)
        if best is None:
            rec.update(status="ABSTAIN", reason="NO_PAIR")
        elif per is None:
            rec.update(status="ABSTAIN", reason="PERIOD_NOT_PARSED")
        else:
            s, e, lab = per
            rec["period"] = f"{lab} {s}..{e}"
            bl = period_bills(best, s, e)
            val = len(bl) if intent == "ORDER_COUNT" else round(sum(best["s"].get(b, 0.0) for b in bl))
            rec["engine"] = val
            if g.get("type") != "number":
                rec.update(status="GOLD_NOT_NUMBER", reason=str(g.get("type")))
            else:
                rec["status"] = "CORRECT" if abs(float(val) - float(g["answer"])) < 0.5 else "WRONG"
        rows.append(rec)

    def line(sub):
        c = collections.Counter(r["status"] for r in sub)
        att = c["CORRECT"] + c["WRONG"]
        prec = f"{c['CORRECT']/att*100:6.1f}%" if att else "    n/a"
        return f"{len(sub):5d} {att:5d} {c['CORRECT']:5d} {c['WRONG']:5d} {c['ABSTAIN']:5d} {c['GOLD_NOT_NUMBER']:5d}  {prec}"
    print("\n== KET QUA THEO STORE x INTENT ==")
    print("store    intent          scope  tried  right wrong abst goldX   prec")
    for k in sorted(set((r["store"], r["intent"]) for r in rows)):
        sub = [r for r in rows if (r["store"], r["intent"]) == k]
        print(f"{k[0]:8s} {k[1]:14s} {line(sub)}")
    print("\n== TONG THEO INTENT ==")
    for it in ["ORDER_COUNT", "REVENUE_SHORT"]:
        sub = [r for r in rows if r["intent"] == it]
        print(f"{it:14s}         {line(sub)}")
    print(f"{'TONG':22s}{line(rows)}")
    print("\n== LY DO ABSTAIN ==")
    for k, n in collections.Counter(r["reason"] for r in rows if r["status"] == "ABSTAIN").most_common():
        print(f"  {n:5d}  {k}")
    wrong = [r for r in rows if r["status"] == "WRONG"]
    print(f"\n== {min(20, len(wrong))} CAU SAI DAU TIEN (de tim nguyen nhan) ==")
    for r in wrong[:20]:
        print(f"  {r['id']} {r['store']} {r['intent']} {r['period']} engine={r['engine']} gold={r['gold']}")
        print(f"     Q: {r['question'][:120]}")
    with open(os.path.join(OUT, "results.csv"), "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()) if rows else ["id"])
        w.writeheader(); w.writerows(rows)
    print(f"\nDa ghi: {os.path.join(OUT, 'results.csv')}")
    print("Luu y: gold chi dung de CHAM o cuoi; khong dung de chon cot, cap, hay luat.")

if __name__ == "__main__":
    main()

