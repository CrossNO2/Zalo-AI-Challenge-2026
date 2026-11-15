# scripts/run_batch_v1.py - CHI DOC du lieu. Ghi vao reports/batch_v1/. KHONG ghi submissions/.
import os, re, csv, json, datetime, unicodedata, glob, collections, sqlite3

ROOT = r"D:\Github\Zalo AI Challenge"
PT = os.path.join(ROOT, "public_test", "public_test")
DATA = os.path.join(PT, "data")
QS = os.path.join(PT, "questions.jsonl")
INV = os.path.join(ROOT, "reports", "continuous_learning", "PUBLIC_1000_INVENTORY.csv")
BASE = os.path.join(ROOT, "submissions", "BASELINE_PORTAL_071.jsonl")
OUTD = os.path.join(ROOT, "reports", "batch_v1")
EPOCH = datetime.datetime(1899, 12, 30)
CANCEL = {"Đã hủy đơn", "Đã trả hàng"}
SCOPE = {"T01_STORE_REVENUE_TIME_RANGE": "REV", "T02_STORE_ORDER_COUNT_TIME_RANGE": "CNT",
         "T04_CANCELLED_ORDER_COUNT": "CAN", "T09_PEAK_METRIC_DATE": "PEAK"}

BLOCK = re.compile(r"%|phan tram|chiem|so voi|hon hay|kem hon|tang|giam|nhom|nhan vien|\bnv\b|khach|"
                   r"ca sang|ca chieu|tro len|tu \d|\blon\b|\bchai\b|\bcai\b|\bvien\b|\bhop\b|\bkg\b|"
                   r"lien|theo thu tu|trung binh|binh quan|moi don|kenh|thanh toan|tien mat|chuyen khoan|"
                   r"dong gop|ti trong|ti le|mat hang|san pham|hang hoa|thuoc")
COUNT_W = re.compile(r"\bdon\b|\bdh\b|\bbill\b|hoa don")
MONEY_W = re.compile(r"doanh thu|dthu|tong tien|tien ban|bao nhieu tien|bnhiu tien|bnhieu tien|thu ve|tien hang")
PEAK_W = re.compile(r"(ngay nao|hom nao).*(cao nhat|nhieu nhat|nhieu tien nhat|lon nhat)|"
                    r"(cao nhat|nhieu nhat|nhieu tien nhat|lon nhat).*(ngay nao|hom nao)")
CANCEL_W = re.compile(r"\bhuy\b")

def fold(s):
    s = unicodedata.normalize("NFD", (s or "").lower())
    s = "".join(c for c in s if unicodedata.category(c) != "Mn").replace("\u0111", "d")
    return re.sub(r"\s+", " ", s).strip()

def family(f):
    if CANCEL_W.search(f) and COUNT_W.search(f): return "CAN"
    if PEAK_W.search(f): return "PEAK"
    if COUNT_W.search(f) and re.search(r"bao nhieu|bnhiu|bnhieu|\bmay\b|so don|co may", f): return "CNT"
    if MONEY_W.search(f) and not COUNT_W.search(f): return "REV"
    return "OTHER"

def month_end(y, m):
    return datetime.date(y + (m == 12), m % 12 + 1, 1) - datetime.timedelta(days=1)

def window(f, asof):
    hits = []; g = f
    if re.search(r"\bhom nay\b|\bbua nay\b|\bhnay\b", g): hits.append(("HOM_NAY", asof, asof))
    if re.search(r"\bhom qua\b|\bhqua\b|\bbua qua\b|\bbqua\b", g):
        y = asof - datetime.timedelta(days=1); hits.append(("HOM_QUA", y, y))
    if re.search(r"thang nay", g): hits.append(("THANG_NAY", asof.replace(day=1), asof))
    if re.search(r"\d{1,2}/\d{1,2}/\d{4}", g): return None, "DAY_DATE_UNSUPPORTED"
    if re.search(r"\btuan\b", g): return None, "WEEK_UNSUPPORTED"
    m = re.search(r"(\d{1,2}) ngay gan nhat", g)
    if m:
        n = int(m.group(1))
        hits.append(("N_NGAY", asof - datetime.timedelta(days=n - 1), asof))
        g = g.replace(m.group(0), " ")
    pat = r"(?:thang|th|t)\s*(\d{1,2})\s*nam\s*(\d{4})"
    for m in re.finditer(pat, g):
        mm, yy = int(m.group(1)), int(m.group(2))
        if 1 <= mm <= 12: hits.append(("THANG", datetime.date(yy, mm, 1), month_end(yy, mm)))
    g = re.sub(pat, " ", g)
    pat = r"(?:quy|q)\s*(\d)\s*[/-]?\s*(\d{4})"
    for m in re.finditer(pat, g):
        qq, yy = int(m.group(1)), int(m.group(2))
        if 1 <= qq <= 4: hits.append(("QUY", datetime.date(yy, 3 * (qq - 1) + 1, 1), month_end(yy, 3 * qq)))
    g = re.sub(pat, " ", g)
    pat = r"nam\s*(\d{4})"
    for m in re.finditer(pat, g):
        yy = int(m.group(1)); hits.append(("NAM", datetime.date(yy, 1, 1), datetime.date(yy, 12, 31)))
    g = re.sub(pat, " ", g)
    pat = r"(?:thang|th|t)?\s*(\d{1,2})\s*[/-]\s*(\d{4})"
    for m in re.finditer(pat, g):
        mm, yy = int(m.group(1)), int(m.group(2))
        if 1 <= mm <= 12: hits.append(("THANG", datetime.date(yy, mm, 1), month_end(yy, mm)))
    g = re.sub(pat, " ", g)
    for m in re.finditer(r"(?:thang|th)\s*(\d{1,2})(?![\d/\-])", g):
        mm = int(m.group(1))
        if 1 <= mm <= 12:
            s = datetime.date(asof.year, mm, 1)
            if s > asof: s = datetime.date(asof.year - 1, mm, 1)
            hits.append(("THANG_KHONG_NAM", s, month_end(s.year, mm)))
    if not hits: return None, "NO_WINDOW"
    if len(hits) > 1: return None, "MULTI_WINDOW:" + ",".join(h[0] for h in hits)
    lab, s, e = hits[0]
    if e > asof: e = asof
    if s > e: return None, "EMPTY_WINDOW"
    return (lab, s, e), ""

def money(v):
    s = (v or "").strip().lower().replace("vnd", "").replace("đ", "").replace(" ", "")
    if re.fullmatch(r"\d+\.0+", s): return int(s.split(".")[0])
    m = re.fullmatch(r"(\d+)(?:[.,](\d+))?tr(\d{1,3})?", s)
    if m:
        w, fr, sub = m.group(1), m.group(2), m.group(3)
        if fr: return int(round(float(w + "." + fr) * 1000000))
        return int(w) * 1000000 + (int(sub) * 1000 if sub else 0)
    m = re.fullmatch(r"(\d+(?:[.,]\d+)?)k", s)
    if m: return int(round(float(m.group(1).replace(",", ".")) * 1000))
    d = re.sub(r"\D", "", s)
    return int(d) if d else 0

def d_gio(s):
    try: return datetime.datetime.strptime((s or "").strip()[:10], "%Y-%m-%d").date()
    except Exception: return None

def d_any(s):
    s = (s or "").strip()
    if re.fullmatch(r"\d{5}(\.\d+)?", s):
        return (EPOCH + datetime.timedelta(days=int(float(s)))).date()
    try: return datetime.datetime.strptime(s, "%d/%m/%Y").date()
    except Exception: return None

def load_dev006():
    p = os.path.join(DATA, "dev_006", "pos.sqlite")
    con = sqlite3.connect(f"file:{p}?mode=ro", uri=True)
    MAP = {"completed": "Xong", "cancelled": "Đã hủy đơn", "returned": "Đã trả hàng", "shipping": "Đang xử lý"}
    rows = []
    for mhd, ngay, tg, st, tth in con.execute(
            "select MaHoaDon, NgayLap, ThoiGianLap, TinhTrang, TongTienHang from don_hang"):
        rows.append({"bill": str(mhd).strip(), "date": d_gio(tg) or d_any(ngay),
                     "status": MAP.get((st or "").strip(), "?"), "amount": money(str(tth))})
    con.close()
    return rows

def load_dev007():
    p = os.path.join(DATA, "dev_007", "chi_tiet_hoa_don.csv")
    with open(p, encoding="utf-8-sig", newline="") as f:
        rd = csv.reader(f); h = next(rd); raw = [dict(zip(h, r)) for r in rd]
    seen = set(); rows = []
    for r in raw:
        k = tuple(r.values())
        if k in seen: continue
        seen.add(k)
        bill = r["Mã bill"].strip()
        if not bill: continue
        rows.append({"bill": bill, "date": d_gio(r["Giờ bán"]) or d_any(r["Ngày giao dịch"]),
                     "status": r["Tiến độ"].strip(), "amount": money(r["Thành tiền"])})
    return rows

STORE = {
    "dev_006": {"load": load_dev006, "ok": {"REV", "CNT", "CAN"}, "cnt": "COMPLETED"},
    "dev_007": {"load": load_dev007, "ok": {"CNT", "CAN", "PEAK"}, "cnt": "LIVE"},
}

def compute(rows, fam, a, e, cfg):
    inwin = [r for r in rows if r["date"] and a <= r["date"] <= e]
    if fam == "REV":
        return sum(r["amount"] for r in inwin if r["status"] == "Xong"), ""
    if fam == "CNT":
        if cfg["cnt"] == "COMPLETED":
            return len({r["bill"] for r in inwin if r["status"] == "Xong"}), ""
        sts = collections.defaultdict(set)
        for r in inwin: sts[r["bill"]].add(r["status"])
        return sum(1 for s in sts.values() if not (s & CANCEL)), ""
    if fam == "CAN":
        sts = collections.defaultdict(set)
        for r in inwin: sts[r["bill"]].add(r["status"])
        return sum(1 for s in sts.values() if "Đã hủy đơn" in s), ""
    if fam == "PEAK":
        excl = {r["bill"] for r in rows if r["status"] in CANCEL}
        daily = collections.Counter()
        for r in rows:
            if r["bill"] in excl or not r["date"] or not (a <= r["date"] <= e): continue
            daily[r["date"]] += r["amount"]
        if not daily: return None, "NO_ROWS"
        top = daily.most_common(2)
        if len(top) > 1 and top[0][1] == top[1][1]: return None, "TIE"
        return top[0][0].isoformat(), ""
    return None, "NO_COMPUTE"

def main():
    os.makedirs(OUTD, exist_ok=True)
    qs = [json.loads(l) for l in open(QS, encoding="utf-8") if l.strip()]
    inv = {r["question_id"]: r for r in csv.DictReader(open(INV, encoding="utf-8-sig", newline=""))}
    base = {}
    for l in open(BASE, encoding="utf-8"):
        if l.strip():
            r = json.loads(l); base[r["id"]] = r
    res = []; adds = {}; cache = {}
    for q in qs:
        qid = q["id"]; st = q["business_id"]; text = q["question"]
        tpl = (inv.get(qid) or {}).get("template_id", "")
        b = base.get(qid, {}); bt = b.get("type", "abstain")
        has_base = bt not in ("abstain", "", None)
        row = {"id": qid, "store": st, "template": tpl, "family": "", "status": "", "reason": "",
               "window": "", "value": "", "baseline": str(b.get("answer")) if has_base else "", "note": ""}
        def done(status, reason=""):
            row["status"] = status; row["reason"] = reason; res.append(dict(row))
        if tpl not in SCOPE:
            done("OUT_OF_SCOPE", tpl); continue
        f = fold(text); fam = family(f); row["family"] = fam; want = SCOPE[tpl]
        if st not in STORE:
            done("NO_ADAPTER", "chua co bo doc da kiem cho " + st); continue
        m = BLOCK.search(f)
        if m:
            done("BLOCKED", "tu khoa: " + m.group(0)); continue
        if fam != want:
            done("FAMILY_MISMATCH", f"classifier={fam} template={want}"); continue
        try:
            asof = datetime.date.fromisoformat(q["as_of_date"])
        except Exception:
            done("PARSE_FAIL", "as_of_date loi"); continue
        w, err = window(f, asof)
        if err:
            done("PARSE_FAIL", err); continue
        lab, a, e = w; row["window"] = f"{lab} {a}..{e}"
        cfg = STORE[st]
        if fam not in cfg["ok"]:
            done("UNVERIFIED_FOR_STORE", f"{st} chua xac minh {fam}"); continue
        if st not in cache: cache[st] = cfg["load"]()
        try:
            val, why = compute(cache[st], fam, a, e, cfg)
        except Exception as ex:
            val, why = None, f"EXC {type(ex).__name__}: {ex}"
        if val is None:
            done("NO_DATA", why); continue
        row["value"] = val
        if not has_base:
            row["note"] = "NEW"
            adds[qid] = {"type": "date" if fam == "PEAK" else "number", "answer": val}
        else:
            row["note"] = "AGREE" if str(b.get("answer")) == str(val) else "DISAGREE"
        done("OK")

    fields = ["id", "store", "template", "family", "status", "reason", "window", "value", "baseline", "note"]
    with open(os.path.join(OUTD, "results.csv"), "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields); w.writeheader(); w.writerows(res)

    lines = []
    for l in open(BASE, encoding="utf-8"):
        if not l.strip(): continue
        r = json.loads(l)
        if r["id"] in adds and r.get("type") == "abstain":
            r = {"id": r["id"], "type": adds[r["id"]]["type"], "answer": adds[r["id"]]["answer"]}
        lines.append(json.dumps(r, ensure_ascii=False))
    with open(os.path.join(OUTD, "CANDIDATE_batch_v1.jsonl"), "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(lines) + "\n")

    scoped = [r for r in res if r["status"] != "OUT_OF_SCOPE"]
    print(f"Trong pham vi (template T01/T02/T04/T09): {len(scoped)} cau\n")
    print("== Trang thai theo store ==")
    cnt = collections.Counter((r["store"], r["status"]) for r in scoped)
    for (s, stt), n in sorted(cnt.items()):
        print(f"  {s:8s} {stt:22s} {n}")
    print("\n== Ly do chinh ==")
    for (stt, rs), n in collections.Counter((r["status"], r["reason"][:60]) for r in scoped if r["status"] != "OK").most_common(15):
        print(f"  {n:4d}  {stt:20s} {rs}")
    print("\n== OK: so khop voi baseline ==")
    ok = [r for r in scoped if r["status"] == "OK"]
    print("  AGREE:", sum(r["note"] == "AGREE" for r in ok), "| DISAGREE:", sum(r["note"] == "DISAGREE" for r in ok),
          "| NEW:", sum(r["note"] == "NEW" for r in ok))
    for r in ok:
        if r["note"] in ("DISAGREE", "NEW"):
            print(f"  {r['note']:8s} {r['id']} {r['store']} {r['family']} {r['window']} -> {r['value']} (baseline {r['baseline']})")
    print("\n== Store chua co bo doc: file can xem ==")
    for st in sorted({r["store"] for r in scoped if r["status"] == "NO_ADAPTER"}):
        files = sorted(os.path.basename(p) for p in glob.glob(os.path.join(DATA, st, "*")))
        print(f"  {st}: {files}")
    print(f"\nDa ghi: {os.path.join(OUTD, 'results.csv')}")
    print(f"Da ghi: {os.path.join(OUTD, 'CANDIDATE_batch_v1.jsonl')} (chua nop)")

if __name__ == "__main__":
    main()