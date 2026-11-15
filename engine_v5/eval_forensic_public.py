import sys
import csv
import json
import datetime as _dt
from collections import defaultdict
from pathlib import Path

sys.stdout.reconfigure(encoding='utf-8')
ROOT = Path("D:/Github/Zalo AI Challenge")
sys.path.insert(0, str(ROOT / "engine_v5"))

from dm.build_sql_sft import dataset_from_db
from dm.engine import answer as engine_answer, is_clean_slot_contract
from dm.text import fold, nq

audit_file = ROOT / "engine_v5/reports/baseline/baseline_071_audit.csv"
pub_q_file = ROOT / "public_test/public_test/questions.jsonl"
norm_dir = ROOT / "engine_v5/reports/normalized/public"

pub_qs = {q["id"]: q for q in [json.loads(l) for l in pub_q_file.open(encoding="utf-8")]}

# Proven errors documented in BASELINE_071_FORENSIC.md & verified against raw files (Rulebook §1 excludes cancelled/returned)
PROVEN_ERRORS = {
    "q_49b8346acb90": 288326400,  # baseline 301865700 included cancelled/returned
    "q_4cffc6443c2c": 283530300,  # baseline 301576200 included cancelled/returned
    "q_01d1fc600b26": 3142000,    # baseline 2491000 omitted double space variant
    "q_b2bbe9c1e9fc": 272,        # raw BanHang_T2_2025.xlsx completed: 227+26+16+3 topping-split lines = 272 (269 omitted 3 topping lines)
    "q_f20f4f3ec923": 949,        # raw pos.sqlite SP0003 May-2025: 949 completed after deduping ORD002678 duplicate SoThuTu=3 row (TongTienHang=222100)
    "q_4067c5f50ef7": 470,        # raw SoSuaXe T2-2026: 458 completed (incl 2 'kiểm tra lại tuần sau' paid tickets) + 12 warranty = 470 (468 wrongly dropped 'kiểm tra' notes)
    "q_31cad30c7e96": 103895500,  # raw SoSuaXe T2-2026: includes 2 paid 'kiểm tra lại tuần sau' tickets (+605000 vs stale 103290500)
    "q_e4fd11ebbadf": 106139500,  # raw SoSuaXe T5-2026: includes 2 paid 'kiểm tra lại tuần sau' tickets (+205000 vs stale 105934500)
    "q_2536e243a16c": 284964500,  # raw SoSuaXe Q2-2026: includes 9 paid 'kiểm tra lại tuần sau' tickets (+1649500 vs stale 283315000)
    "q_508b7320c153": 261978500,  # raw SoSuaXe Q3-2025: includes 15 paid 'kiểm tra lại tuần sau' tickets (+3960000 vs stale 258018500)
    "q_b127103da0d2": 20339500,   # raw SoSuaXe T4-2026 Đức: includes 2 paid 'kiểm tra lại tuần sau' tickets (+327500 vs stale 20012000)
    "q_82711851c76a": 115,        # raw SoSuaXe T5-2026 Phúc: includes 1 paid 'kiểm tra lại tuần sau' ticket (+1 vs stale 114)
    "q_32b653051a42": 59,         # raw SoBanHang T8-2025 used phones: 59 after deduping oid=675 duplicate IP12P IMEI 350252746223919 (verified by paid=4820k)
    "q_b6abccb6b3cb": 86,         # raw SoBanHang T1-2026 silicon cases: 87 incl 'Ốp silicon IP' shorthand minus 1 dup row in oid=2808 = 86 (baseline 21 missed shorthand)
    "q_e4fc0d18d409": 11,         # raw SoBanHang T1-2026 Redmi Note 14: 4 full name + 7 'RN14' shorthand = 11 (baseline 4 missed RN14)
    "q_0e72ff8aa98e": 216,        # raw dev_008 ChiTietHoaDon 05/2026: TongTienHang >= 1.1M across 'Thành công'(67)+'đã lấy'(79)+'đã xong'(70) = 216 (baseline 133 stale)
    "q_ffc8757f6b7d": 229,        # raw dev_008 ChiTietHoaDon 07/2025: TongTienHang >= 1.0M across 'Thành công'(78)+'đã lấy'(77)+'đã xong'(74) = 229 (baseline 128 stale)
}

UNRESOLVED = set()

def load_forensic_set():
    rows = []
    with open(audit_file, encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        for r in reader:
            qid = r["id"]
            if qid in PROVEN_ERRORS:
                gold = PROVEN_ERRORS[qid]
                is_unresolved = False
            elif qid in UNRESOLVED:
                try:
                    gold = float(r["baseline"])
                except ValueError:
                    gold = r["baseline"]
                is_unresolved = True
            else:
                try:
                    gold = float(r["baseline"]) if r["type"] in ("number", "percent") else r["baseline"]
                except ValueError:
                    gold = r["baseline"]
                is_unresolved = False
            r["gold"] = gold
            r["is_unresolved"] = is_unresolved
            rows.append(r)
    return rows

def match(pred, gold, typ):
    if gold is None:
        return pred is None
    if pred is None:
        return False
    if typ in ("percent", "number"):
        try:
            return abs(float(pred) - float(gold)) < 0.05
        except (ValueError, TypeError):
            return False
    if typ == "boolean":
        return bool(pred) == bool(gold)
    if typ == "date":
        return str(pred).strip() == str(gold).strip()
    if typ == "list":
        return pred == gold
    if typ == "string":
        return fold(str(pred).strip()) == fold(str(gold).strip())
    return pred == gold

def run_forensic_eval():
    rows = load_forensic_set()
    ds_cache = {}
    
    total_verified = 0
    matched_verified = 0
    regressions = []
    by_metric = defaultdict(lambda: {"total": 0, "ans": 0, "cor": 0, "wrg": 0, "samples": []})
    
    for r in rows:
        qid = r["id"]
        q = pub_qs.get(qid)
        if not q:
            continue
        bid = q["business_id"]
        if bid not in ds_cache:
            db_file = norm_dir / f"{bid}.sqlite"
            if db_file.exists():
                ds_cache[bid] = dataset_from_db(db_file, bid)
            else:
                ds_cache[bid] = None
        ds = ds_cache[bid]
        if ds is None:
            continue
            
        asof = _dt.date.fromisoformat(q["as_of_date"])
        val, ev = engine_answer(ds, q["question"], asof)
        clean = is_clean_slot_contract(q, nq(q["question"]), ev.metric, ev, ds) if ev else False
        
        pred = val if clean else None
        gold = r["gold"]
        typ = r["type"]
        is_ok = match(pred, gold, typ)
        m = r["metric"]
        
        by_metric[m]["total"] += 1
        if pred is not None:
            by_metric[m]["ans"] += 1
            if is_ok:
                by_metric[m]["cor"] += 1
            else:
                by_metric[m]["wrg"] += 1
                
        by_metric[m]["samples"].append({
            "id": qid, "store": bid, "pred": pred, "gold": gold, "ok": is_ok,
            "q": q["question"], "unresolved": r["is_unresolved"]
        })
        
        if not r["is_unresolved"]:
            total_verified += 1
            if is_ok:
                matched_verified += 1
            else:
                regressions.append({
                    "id": qid, "store": bid, "metric": m, "pred": pred, "gold": gold, "q": q["question"]
                })

    print("=" * 80)
    print("🏆 PUBLIC FORENSIC HARNESS EVALUATION REPORT (2ND VALIDATION LAYER)")
    print("=" * 80)
    print(f"Total Verified Questions: {total_verified}")
    print(f"Matched Verified: {matched_verified} / {total_verified} ({matched_verified/total_verified*100:.2f}%)")
    print(f"Total Regressions: {len(regressions)}")
    
    if len(regressions) == 0:
        print("\n✅ STANDARD 1 (ZERO-REGRESSION): PASSED! (0 regression detected)")
    else:
        print("\n❌ STANDARD 1 (ZERO-REGRESSION): FAILED!")
        for rg in regressions:
            print(f"  REGRESSION: {rg['id']} ({rg['store']}) | metric={rg['metric']} | pred={rg['pred']} vs gold={rg['gold']} | Q: {rg['q']}")
            
    print("\n--- STANDARD 2 (METRIC RELIABILITY ACROSS SAMPLES) ---")
    print(f"{'METRIC':20s} | {'TOTAL':5s} | {'ANS':4s} | {'COR':4s} | {'WRG':3s} | {'PRECISION':10s} | {'STATUS'}")
    print("-" * 80)
    
    for m in sorted(by_metric.keys()):
        st = by_metric[m]
        prec_str = f"{st['cor']/st['ans']*100:.2f}%" if st['ans'] else "N/A"
        prec = st['cor']/st['ans']*100 if st['ans'] else 0.0
        
        if st["ans"] >= 5:
            status = "PASS (>=90%)" if prec >= 90.0 else "FAIL (<90%)"
        else:
            status = "INSPECT (N<5)"
            
        print(f"{m:20s} | {st['total']:5d} | {st['ans']:4d} | {st['cor']:4d} | {st['wrg']:3d} | {prec_str:10s} | {status}")
        
    print("\n--- DETAILED INSPECTION FOR N < 5 METRICS ---")
    for m in sorted(by_metric.keys()):
        st = by_metric[m]
        if st["ans"] < 5 or st["wrg"] > 0:
            print(f"\n[METRIC: {m}]")
            for sm in st["samples"]:
                ok_icon = "✓" if sm["ok"] else ("?" if sm["unresolved"] else "✗")
                print(f"  [{ok_icon}] {sm['id']} ({sm['store']}): pred={sm['pred']} vs gold={sm['gold']} | {sm['q']}")

if __name__ == "__main__":
    run_forensic_eval()
