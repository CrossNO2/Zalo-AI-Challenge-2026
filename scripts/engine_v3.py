import sys, os, re, json, csv, datetime, collections
sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, r"D:\Github\Zalo AI Challenge\scripts")
import engine_v1 as E
import engine_v2 as V

OUT = os.path.join(E.ROOT, "reports", "engine_v3")
PUR = re.compile(r"nhap hang|nhap vao|nhap hang het|bo ra.*nhap|tien nhap|tong tien hang nhap|nhap het|nhap bao nhieu|nhap hang hết")

def parse_period_v3(f, asof):
    if re.search(r"tu dau nam", f):
        end = asof
        if re.search(r"hom nay|bua nay|hnay|het ngay|den het", f) or True:
            return (datetime.date(asof.year, 1, 1), end, "YTD")
    return E.parse_period(f, asof)

def purchase_table(sid):
    dp = os.path.join(E.DATA, sid)
    srcs = E.merge_sources(E.read_store(dp))
    best = None
    for S in srcs:
        di = next((i for i, k in enumerate(S["hk"]) if any(x in k for x in ["ngay", "thoigian", "thoigiannhap", "ngaynhap"])), None)
        mi = next((i for i, k in enumerate(S["hk"]) if any(x in k for x in ["thanhtien", "tiennhap", "trigia", "tongtien", "tongnhap", "canhtra", "tien"])), None)
        ci = next((i for i, k in enumerate(S["hk"]) if "mahang" in k or "mahh" in k), None)
        if di is None or mi is None: continue
        dates = sum(1 for r in S["data"] if di < len(r) and E.pdate(r[di]))
        if dates < 0.8 * max(1, len(S["data"])): continue
        if best is None or len(S["data"]) > len(best["S"]["data"]):
            best = {"S": S, "di": di, "mi": mi, "ci": ci}
    return best

def sum_purchase(P, s, e, codes=None):
    S, di, mi, ci = P["S"], P["di"], P["mi"], P["ci"]
    tot = 0.0; seen = set()
    for r in S["data"]:
        d = E.pdate(r[di]) if di < len(r) else None
        if not d or not (s <= d <= e): continue
        if codes is not None and ci is not None and (r[ci] if ci < len(r) else "") not in codes: continue
        v = E.money(r[mi]) if mi < len(r) else None
        if v is None: continue
        tot += v
    return round(tot)

def main():
    os.makedirs(OUT, exist_ok=True)
    qs = [json.loads(l) for l in open(E.QS, encoding="utf-8") if l.strip()]
    gold = {}
    for l in open(E.AS, encoding="utf-8"):
        if l.strip():
            a = json.loads(l); gold[a["id"]] = a
    ctxs = {}; tabs = {}; pur = {}
    print("== BANG NHAP HANG (tu du lieu) ==")
    for sid in E.STORES:
        ctx, err = V.ctx_for(sid)
        ctxs[sid] = ctx
        if ctx is not None: tabs[sid] = V.build_tables(ctx)
        P = purchase_table(sid)
        pur[sid] = P
        if P:
            print(f"{sid}: {P['S']['file']} [{P['S']['sheets'][:1]}] ngay=[{P['S']['raw'][P['di']]}] "
                  f"tien=[{P['S']['raw'][P['mi']]}] ma=[{P['S']['raw'][P['ci']] if P['ci'] is not None else '-'}] "
                  f"dong={len(P['S']['data'])}")
        else:
            print(f"{sid}: KHONG CO BANG NHAP HANG HOP LE")
    rows = []
    for q in qs:
        sid = q["business_id"]
        if sid not in E.STORES: continue
        f = E.nq(q["question"])
        is_pur = bool(PUR.search(f))
        intent = "PURCHASE" if is_pur else V.classify(f)
        if intent is None: continue
        g = gold.get(q["id"], {})
        rec = {"id": q["id"], "store": sid, "intent": intent, "filter": "NONE", "period": "",
               "engine": "", "gold": g.get("answer"), "gtype": g.get("type"),
               "status": "", "reason": "", "q": q["question"]}
        asof = datetime.date.fromisoformat(q["as_of_date"])
        per = parse_period_v3(f, asof)
        if per is None:
            rec.update(status="ABSTAIN", reason="PERIOD"); rows.append(rec); continue
        rec["period"] = f"{per[2]} {per[0]}..{per[1]}"
        if intent == "PURCHASE":
            P = pur.get(sid)
            if P is None:
                rec.update(status="ABSTAIN", reason="NO_PURCHASE_TABLE"); rows.append(rec); continue
            filt, err = V.resolve_filter(tabs.get(sid, {}), f) if sid in tabs else (None, "NO_CTX")
            codes = None
            if filt and P["ci"] is not None:
                codes = set(filt[1]); rec["filter"] = filt[0]
            elif filt and P["ci"] is None:
                rec.update(status="ABSTAIN", reason="PURCHASE_NO_CODE"); rows.append(rec); continue
            if not filt and err not in ("NO_FILTER",):
                rec.update(status="ABSTAIN", reason=err); rows.append(rec); continue
            val = sum_purchase(P, per[0], per[1], codes)
            rec["engine"] = val
        else:
            ctx = ctxs.get(sid)
            if ctx is None:
                rec.update(status="ABSTAIN", reason="NO_CTX"); rows.append(rec); continue
            filt, err = V.resolve_filter(tabs[sid], f)
            if filt is None and err != "NO_FILTER":
                rec.update(status="ABSTAIN", reason=err); rows.append(rec); continue
            if filt is None and V.HINT.search(f):
                rec.update(status="ABSTAIN", reason="HINT_UNRESOLVED"); rows.append(rec); continue
            if filt: rec["filter"] = filt[0]
            val = V.answer(ctx, intent, filt, per)
            rec["engine"] = val
        if g.get("type") != "number":
            rec.update(status="GOLD_NOT_NUMBER", reason=str(g.get("type")))
        else:
            rec["status"] = "CORRECT" if abs(float(rec["engine"]) - float(g["answer"])) < 0.5 else "WRONG"
        rows.append(rec)

    def stat(sub):
        c = collections.Counter(r["status"] for r in sub)
        att = c["CORRECT"] + c["WRONG"]
        prec = f"{c['CORRECT']/att*100:6.1f}%" if att else "    n/a"
        return f"{len(sub):5d} {att:5d} {c['CORRECT']:5d} {c['WRONG']:5d} {c['ABSTAIN']:5d} {c['GOLD_NOT_NUMBER']:5d}  {prec}"
    print("\n== KET QUA: intent x filter ==")
    print("intent       filter      scope tried right wrong abst goldX   prec")
    for k in sorted(set((r["intent"], r["filter"]) for r in rows)):
        sub = [r for r in rows if (r["intent"], r["filter"]) == k]
        print(f"{k[0]:12s} {k[1]:10s} {stat(sub)}")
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

if __name__ == "__main__":
    main()
