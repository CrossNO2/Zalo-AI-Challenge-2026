import sys, os, re, csv, json, datetime, collections
sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, r"D:\Github\Zalo AI Challenge\scripts")
import engine_v1 as E

OUT = os.path.join(E.ROOT, "reports", "engine_v2")
SIZE = {"s", "m", "l", "xl", "xxl"}
EXC = re.compile(r"%|phan tram|so voi|hon hay|kem hon|tang|giam|chenh|trung binh|binh quan|moi don|"
                 r"cao nhat|nhieu nhat|lon nhat|ngay nao|hom nao|thang nao|\btop\b|lien|theo thu tu|"
                 r"tung thang|\bai\b|nhan vien|kenh|tra bang|thanh toan|huy|tra hang|ca sang|ca chieu|"
                 r"chiem|ti trong|ton kho|\bno\b|cong no|loi nhuan|gia von|don gia|gia ban|tien mat|"
                 r"zalo|tai quay|\bgia\b|\bly\b|\bchai\b|\blon\b|\bcai\b|\bphan\b|\bhop\b|\bgoi\b|"
                 r"\bvien\b|\btuyp\b|\bcay\b|\bkg\b|\bthung\b|\bdia\b|\bbich\b|\bcuon\b|tro len|tro xuong|tu \d")
CNT = re.compile(r"\bbao nhieu don\b|\bmay don\b|\bso don\b|\bso bill\b|\bbao nhieu bill\b|\bdem don\b|\bdon hang\b")
REV = re.compile(r"doanh thu|\btien\b|tong cong|tong tien|ban duoc")
ASK = re.compile(r"bao nhieu|nhieu|tong|duoc")
HINT = re.compile(r"\bnhom\b|hoat chat|\bthuoc\b|mat hang|san pham|\bmon\b|\bly\b|ca phe|\bbia\b")

def idx(hk, keys):
    for i, k in enumerate(hk):
        if any(x in k for x in keys):
            return i
    return None

def dedup(rows, use):
    if not use: return rows
    seen = set(); out = []
    for r in rows:
        k = tuple(r)
        if k in seen: continue
        seen.add(k); out.append(r)
    return out

def hdr_map(rows, bh, mh, di):
    m = {}
    for r in rows:
        b = r[bh] if bh < len(r) else ""
        if not b or E.is_summary(b) or b in m: continue
        v = E.money(r[mh]) if mh < len(r) else None
        d = E.pdate(r[di]) if di < len(r) else None
        if v is None or d is None: continue
        m[b] = (v, d)
    return m

def lines_of(rows, bd, md, ci):
    out = []
    for r in rows:
        b = r[bd] if bd < len(r) else ""
        if not b or E.is_summary(b): continue
        v = E.money(r[md]) if md < len(r) else None
        if v is None: continue
        c = r[ci] if (ci is not None and ci < len(r)) else ""
        out.append((b, c, v))
    return out

def ctx_for(sid):
    best = E.build_store(sid)
    if best is None: return None, "NO_PAIR"
    D, H = best["D"], best["H"]
    bd, md, bh, mh, di = best["bd"], best["md"], best["bh"], best["mh"], best["di"]
    srcs = E.merge_sources(E.read_store(os.path.join(E.DATA, sid)))
    det = [S for S in srcs if S["hk"] == D["hk"] and S["bills"] and S["monies"]]
    hdr = [S for S in srcs if S["hk"] == H["hk"] and S["dates"] and S["bills"] and S["monies"]]
    raw_lines = [r for S in det for r in S["data"]]
    raw_hdr = [r for S in hdr for r in S["data"]]
    ci = idx(D["hk"], ["mahang"])
    H_map = hdr_map(raw_hdr, bh, mh, di)
    chosen = None
    for use in (False, True):
        rows = dedup(raw_lines, use)
        L = lines_of(rows, bd, md, ci)
        s = collections.defaultdict(float)
        for b, c, v in L: s[b] += v
        common = [b for b in s if b in H_map]
        if len(common) < 20: continue
        ok = sum(1 for b in common if abs(s[b] - H_map[b][0]) <= 1)
        ex = ok / len(common)
        if chosen is None or ex > chosen["ex"]:
            chosen = {"use": use, "ex": ex, "n": len(common), "L": L, "rows": rows}
    if chosen is None: return None, "NO_PAIR_20"
    if chosen["ex"] < 0.98: return None, f"EXACT_LOW_{chosen['ex']:.3f}"
    canc = set()
    for r in raw_hdr:
        b = r[bh] if bh < len(r) else ""
        if b and E.row_cancel(H, r): canc.add(b)
    for r in chosen["rows"]:
        b = r[bd] if bd < len(r) else ""
        if b and E.row_cancel(D, r): canc.add(b)
    names = {}
    ni = idx(D["hk"], ["tenhang"])
    if ni is not None and ci is not None:
        for r in chosen["rows"]:
            c = r[ci] if ci < len(r) else ""
            n = r[ni] if ni < len(r) else ""
            if c and n: names.setdefault(c, n)
    grp, ing = {}, {}
    for S in srcs:
        gi = idx(S["hk"], ["nhomhang"]); ii = idx(S["hk"], ["hoatchat"]); mi = idx(S["hk"], ["mahang"])
        if mi is None or (gi is None and ii is None): continue
        for r in S["data"]:
            c = r[mi] if mi < len(r) else ""
            if not c: continue
            if gi is not None and gi < len(r) and r[gi]: grp.setdefault(c, r[gi])
            if ii is not None and ii < len(r) and r[ii]: ing.setdefault(c, r[ii])
    return {"sid": sid, "ex": round(chosen["ex"], 4), "n": chosen["n"], "use": chosen["use"],
            "hdr": H_map, "canc": canc, "lines": chosen["L"], "names": names,
            "grp": grp, "ing": ing}, ""

def build_tables(ctx):
    mon = collections.defaultdict(set)
    for c, n in ctx["names"].items():
        k = E.nq(n)
        if not k: continue
        mon[(k, False)].add(c)
        toks = k.split()
        if len(toks) >= 2 and toks[-1] in SIZE:
            mon[(" ".join(toks[:-1]), True)].add(c)
    ing = collections.defaultdict(set)
    for c, v in ctx["ing"].items():
        k = E.nq(v)
        if k: ing[(k, False)].add(c)
    grp = collections.defaultdict(set)
    for c, v in ctx["grp"].items():
        for part in re.split(r"[>/|;,]", v):
            k = E.nq(part)
            if len(k) >= 4: grp[(k, False)].add(c)
    return {"MON": mon, "HOAT_CHAT": ing, "NHOM_HANG": grp}

def whole(k, f):
    return re.search(r"(?<!\w)" + re.escape(k) + r"(?!\w)", f) is not None

def pick(table, f):
    hits = [key for key in table if len(key[0]) >= 4 and whole(key[0], f)]
    keep = [h for h in hits if not any(h[0] != g[0] and h[0] in g[0] for g in hits)]
    if not keep: return None, "NONE"
    if len(keep) > 1: return None, "AMBIG"
    key = keep[0]
    codes = table[key]
    if key[1] and len(codes) > 1: return None, "AMBIG_BASE"
    return codes, "OK"

def resolve_filter(tables, f):
    res = []
    for kind, tbl in tables.items():
        codes, st = pick(tbl, f)
        if st != "NONE": res.append((kind, codes, st))
    if not res: return None, "NO_FILTER"
    if len(res) > 1: return None, "FILTER_MULTI"
    kind, codes, st = res[0]
    if st != "OK": return None, "FILTER_" + st
    return (kind, codes), ""

def classify(f):
    if EXC.search(f): return None
    if CNT.search(f): return "ORDER_COUNT"
    if REV.search(f) and ASK.search(f): return "REVENUE"
    return None

def answer(ctx, intent, filt, per):
    s, e, lab = per
    allowed = {b for b, (v, d) in ctx["hdr"].items() if s <= d <= e and b not in ctx["canc"]}
    codes = filt[1] if filt else None
    if intent == "ORDER_COUNT":
        if codes is None: return len(allowed)
        return len({b for b, c, v in ctx["lines"] if b in allowed and c in codes})
    tot = 0.0
    for b, c, v in ctx["lines"]:
        if b in allowed and (codes is None or c in codes):
            tot += v
    return round(tot)

def main():
    os.makedirs(OUT, exist_ok=True)
    qs = [json.loads(l) for l in open(E.QS, encoding="utf-8") if l.strip()]
    gold = {}
    for l in open(E.AS, encoding="utf-8"):
        if l.strip():
            a = json.loads(l); gold[a["id"]] = a
    ctxs = {}; tabs = {}
    print("== STORE CONTEXT (tu du lieu, khong dung dap an) ==")
    for sid in E.STORES:
        ctx, err = ctx_for(sid)
        ctxs[sid] = ctx
        if ctx is None:
            print(f"{sid}: ABSTAIN TOAN BO ({err})"); continue
        tabs[sid] = build_tables(ctx)
        print(f"{sid}: exact={ctx['ex']} n={ctx['n']} dedup={ctx['use']} hoa_don={len(ctx['hdr'])} "
              f"dong={len(ctx['lines'])} huy={len(ctx['canc'])} | mon={len(ctx['names'])} "
              f"nhom={len(ctx['grp'])} hoatchat={len(ctx['ing'])}")
    rows = []
    for q in qs:
        sid = q["business_id"]
        if sid not in E.STORES: continue
        f = E.nq(q["question"])
        intent = classify(f)
        if intent is None: continue
        g = gold.get(q["id"], {})
        rec = {"id": q["id"], "store": sid, "intent": intent, "filter": "NONE", "period": "",
               "engine": "", "gold": g.get("answer"), "gtype": g.get("type"),
               "status": "", "reason": "", "q": q["question"]}
        ctx = ctxs.get(sid)
        if ctx is None:
            rec.update(status="ABSTAIN", reason="NO_CTX")
        else:
            asof = datetime.date.fromisoformat(q["as_of_date"])
            per = E.parse_period(f, asof)
            if per is None:
                rec.update(status="ABSTAIN", reason="PERIOD")
            else:
                rec["period"] = f"{per[2]} {per[0]}..{per[1]}"
                filt, err = resolve_filter(tabs[sid], f)
                if filt is None and err != "NO_FILTER":
                    rec.update(status="ABSTAIN", reason=err)
                elif filt is None and HINT.search(f):
                    rec.update(status="ABSTAIN", reason="HINT_UNRESOLVED")
                else:
                    if filt: rec["filter"] = filt[0]
                    val = answer(ctx, intent, filt, per)
                    rec["engine"] = val
                    if g.get("type") != "number":
                        rec.update(status="GOLD_NOT_NUMBER", reason=str(g.get("type")))
                    else:
                        rec["status"] = "CORRECT" if abs(float(val) - float(g["answer"])) < 0.5 else "WRONG"
        rows.append(rec)

    def stat(sub):
        c = collections.Counter(r["status"] for r in sub)
        att = c["CORRECT"] + c["WRONG"]
        prec = f"{c['CORRECT']/att*100:6.1f}%" if att else "    n/a"
        return f"{len(sub):5d} {att:5d} {c['CORRECT']:5d} {c['WRONG']:5d} {c['ABSTAIN']:5d} {c['GOLD_NOT_NUMBER']:5d}  {prec}"
    print("\n== KET QUA: store x intent x filter ==")
    print("store    intent       filter      scope tried right wrong abst goldX   prec")
    for k in sorted(set((r["store"], r["intent"], r["filter"]) for r in rows)):
        sub = [r for r in rows if (r["store"], r["intent"], r["filter"]) == k]
        print(f"{k[0]:8s} {k[1]:12s} {k[2]:10s} {stat(sub)}")
    print("\n== TONG ==")
    for it in ["ORDER_COUNT", "REVENUE"]:
        for fk in ["NONE", "MON", "HOAT_CHAT", "NHOM_HANG"]:
            sub = [r for r in rows if r["intent"] == it and r["filter"] == fk]
            if sub: print(f"{it:12s} {fk:10s} {stat(sub)}")
    print(f"{'ALL':23s} {stat(rows)}")
    print("\n== LY DO ABSTAIN ==")
    for k, n in collections.Counter(r["reason"] for r in rows if r["status"] == "ABSTAIN").most_common():
        print(f"  {n:5d}  {k}")
    wrong = [r for r in rows if r["status"] == "WRONG"]
    print(f"\n== {min(20, len(wrong))} CAU SAI DAU TIEN ==")
    for r in wrong[:20]:
        print(f"  {r['id']} {r['store']} {r['intent']} {r['filter']} {r['period']} engine={r['engine']} gold={r['gold']}")
        print(f"     Q: {r['q'][:120]}")
    if rows:
        with open(os.path.join(OUT, "results.csv"), "w", encoding="utf-8-sig", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)
    print(f"\nDa ghi: {os.path.join(OUT, 'results.csv')}")
    print("Gold chi dung de CHAM o cuoi; khong dung de chon cot, cap, hay luat.")

if __name__ == "__main__":
    main()
