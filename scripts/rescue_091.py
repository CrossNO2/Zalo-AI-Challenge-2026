import sys, os, json, re, datetime, calendar, zipfile
import xml.etree.ElementTree as ET

sys.stdout.reconfigure(encoding="utf-8")
rootdir = r"D:\Github\Zalo AI Challenge"

# --- 1. CORE FUNCTIONS ---
def tagname(elem):
    return elem.tag.split("}")[-1] if "}" in elem.tag else elem.tag

def coltoidx(cellref):
    if not cellref: return -1
    m = re.match(r"^([A-Za-z]+)", str(cellref))
    if not m: return -1
    idx = 0
    for ch in m.group(1).upper(): idx = idx * 26 + (ord(ch) - ord("A") + 1)
    return idx - 1

def parse_money(val_str):
    if not val_str: return 0
    if isinstance(val_str, (int, float)): return float(val_str)
    s = str(val_str).replace(",", "").replace(" ", "").replace("đ", "").replace("VND", "").strip()
    try: return float(s)
    except: return 0

def parse_excel_date(date_str):
    if not date_str: return None
    s = str(date_str).strip()
    try:
        if s.replace('.', '').isdigit():
            serial = int(float(s))
            if 30000 < serial < 60000:
                return datetime.date(1899, 12, 30) + datetime.timedelta(days=serial)
    except: pass
    m = re.match(r"(\d{1,2})[-/](\d{1,2})[-/](\d{4})", s)
    if m: return datetime.date(int(m.group(3)), int(m.group(2)), int(m.group(1)))
    m = re.match(r"(\d{4})[-/](\d{1,2})[-/](\d{1,2})", s)
    if m: return datetime.date(int(m.group(1)), int(m.group(2)), int(m.group(3)))
    return None

def resolve_time_window(qtext, as_of_date_str):
    if not as_of_date_str: return None, None
    base = datetime.datetime.strptime(as_of_date_str, "%Y-%m-%d").date()
    q = qtext.lower()
    
    m_day = re.search(r"ngày\s*(\d{1,2})[-/](\d{1,2})(?:[-/](20\d{2}))?", q)
    if m_day:
        d, mth = int(m_day.group(1)), int(m_day.group(2))
        yr = int(m_day.group(3)) if m_day.group(3) else base.year
        try:
            target = datetime.date(yr, mth, d)
            return target, target
        except: pass

    if "từ đầu năm" in q: return base.replace(month=1, day=1), base
    if "từ đầu tháng" in q: return base.replace(day=1), base
    if any(k in q for k in ["hôm nay", "bữa nay", "hnay"]): return base, base
    if any(k in q for k in ["hôm qua", "hqua"]): return base - datetime.timedelta(days=1), base - datetime.timedelta(days=1)
    
    if "tháng này" in q or "tháng hiện tại" in q:
        last = calendar.monthrange(base.year, base.month)[1]
        return base.replace(day=1), base.replace(day=last)
    if "tháng trước" in q:
        prev = base.replace(day=1) - datetime.timedelta(days=1)
        last = calendar.monthrange(prev.year, prev.month)[1]
        return prev.replace(day=1), prev.replace(day=last)
    if "năm nay" in q: return base.replace(month=1, day=1), base.replace(month=12, day=31)
    if "năm ngoái" in q: return base.replace(year=base.year-1, month=1, day=1), base.replace(year=base.year-1, month=12, day=31)
    
    m = re.search(r"tháng\s*(\d{1,2})\s*(?:năm\s*|/|-)\s*(20\d{2})", q)
    if m:
        mth, yr = int(m.group(1)), int(m.group(2))
        return datetime.date(yr, mth, 1), datetime.date(yr, mth, calendar.monthrange(yr, mth)[1])
    m = re.search(r"tháng\s*(\d{1,2})", q)
    if m:
        mth = int(m.group(1))
        yr = base.year
        return datetime.date(yr, mth, 1), datetime.date(yr, mth, calendar.monthrange(yr, mth)[1])
        
    m = re.search(r"quý\s*(\d)", q)
    if m:
        qtr = int(m.group(1))
        yr = base.year
        my = re.search(r"năm\s*(20\d{2})", q)
        if my: yr = int(my.group(1))
        sm = (qtr - 1) * 3 + 1
        em = sm + 2
        return datetime.date(yr, sm, 1), datetime.date(yr, em, calendar.monthrange(yr, em)[1])
        
    return None, base # Default: cumulative

def read_xlsx_fast(filepath):
    sheets = {}
    with zipfile.ZipFile(filepath, "r") as zf:
        namelist = set(zf.namelist())
        shared = []
        if "xl/sharedStrings.xml" in namelist:
            for si in ET.fromstring(zf.read("xl/sharedStrings.xml")):
                if tagname(si) == "si":
                    shared.append("".join([n.text for n in si.iter() if tagname(n) == "t" and n.text]))
        relmap = {}
        if "xl/_rels/workbook.xml.rels" in namelist:
            for rel in ET.fromstring(zf.read("xl/_rels/workbook.xml.rels")):
                if tagname(rel) == "Relationship":
                    rid, tgt = rel.attrib.get("Id", ""), rel.attrib.get("Target", "")
                    relmap[rid] = tgt.lstrip("/") if tgt.startswith("/") else tgt if tgt.startswith("xl/") else "xl/" + tgt.lstrip("./")
        shlist = []
        if "xl/workbook.xml" in namelist:
            for elem in ET.fromstring(zf.read("xl/workbook.xml")).iter():
                if tagname(elem) == "sheet":
                    sname = elem.attrib.get("name", "Sheet")
                    rid = next((v for k, v in elem.attrib.items() if k.endswith("}id") or k == "id"), "")
                    zp = relmap.get(rid, "")
                    if zp in namelist: shlist.append((sname, zp))
        for sname, zp in shlist:
            sroot = ET.fromstring(zf.read(zp))
            rawrows = []
            maxcol = 0
            for rowelem in sroot.iter():
                if tagname(rowelem) == "row":
                    rowdict = {}
                    curidx = 0
                    for celem in rowelem:
                        if tagname(celem) == "c":
                            cidx = coltoidx(celem.attrib.get("r", ""))
                            cidx = curidx if cidx < 0 else cidx
                            curidx = cidx + 1
                            ctype = celem.attrib.get("t", "")
                            val = "".join([n.text for n in celem.iter() if tagname(n) == "t" and n.text]) if ctype == "inlineStr" else ""
                            if not val:
                                vnode = next((ch for ch in celem if tagname(ch) == "v"), None)
                                if vnode is not None and vnode.text is not None:
                                    val = shared[int(vnode.text)] if ctype == "s" else vnode.text
                            if val:
                                rowdict[cidx] = val
                                maxcol = max(maxcol, cidx + 1)
                    if rowdict: rawrows.append([rowdict.get(i, "") for i in range(maxcol)])
            if rawrows: sheets[sname] = rawrows
    return sheets

def find_file(root, filename):
    for dirpath, _, filenames in os.walk(root):
        if filename in filenames: return os.path.join(dirpath, filename)
    return None

# --- 2. LOAD DATA ---
baseline_path = os.path.join(rootdir, "submissions", "BASELINE_PORTAL_071.jsonl")
wrong_cand_path = os.path.join(rootdir, "reports", "surgical_strike", "cand_dev011_to_014.jsonl")
out_path = os.path.join(rootdir, "submissions", "BASELINE_PORTAL_091_RESCUE.jsonl")

wrong_qids = {}
if os.path.exists(wrong_cand_path):
    with open(wrong_cand_path, 'r', encoding='utf-8') as f:
        for line in f:
            if line.strip():
                o = json.loads(line)
                wrong_qids[o['id']] = o['answer']

stores_data = {}
for sid in ["dev_011", "dev_012", "dev_013", "dev_014"]:
    dpath = find_file(rootdir, sid)
    dpath = os.path.dirname(dpath) if dpath else os.path.join(rootdir, "public_test", "data", sid)
    stores_data[sid] = {}
    if os.path.exists(dpath):
        for fname in os.listdir(dpath):
            if fname.endswith(".xlsx"):
                stores_data[sid][fname] = read_xlsx_fast(os.path.join(dpath, fname))

# --- 3. RE-CALCULATE ---
fixed_answers = {}
qfilepath = find_file(rootdir, "questions.jsonl")

print("=== SO SÁNH TRƯỚC VÀ SAU KHI LỌC NGÀY THÁNG ===")
with open(qfilepath, 'r', encoding='utf-8') as f:
    for line in f:
        if not line.strip(): continue
        q = json.loads(line)
        qid = q.get("id")
        if qid not in wrong_qids: continue
        
        sid = q.get("business_id") or q.get("store_id") or q.get("db_id")
        qtext = q.get("question", "").lower()
        as_of_date = q.get("as_of_date")
        
        s_date, e_date = resolve_time_window(qtext, as_of_date)
        ans = None
        
        if sid in ["dev_011", "dev_014"] and "SoBanHang.xlsx" in stores_data[sid]:
            sh = next(iter(stores_data[sid]["SoBanHang.xlsx"].values()))
            headers = [str(x).strip() for x in sh[0]]
            if "Thành tiền" in headers and "Ngày" in headers:
                tt_idx, date_idx = headers.index("Thành tiền"), headers.index("Ngày")
                valid_rows = []
                for r in sh[1:]:
                    if len(r) > max(tt_idx, date_idx):
                        r_date = parse_excel_date(r[date_idx])
                        if r_date:
                            if s_date and not (s_date <= r_date <= e_date): continue
                            if not s_date and r_date > e_date: continue
                            valid_rows.append(r)
                
                if "doanh thu" in qtext or "bán được" in qtext:
                    ans = sum(parse_money(r[tt_idx]) for r in valid_rows)
                elif "đơn" in qtext:
                    ans = len(valid_rows)

        if sid == "dev_014" and "SoNo.xlsx" in stores_data[sid]:
            for sname, sdata in stores_data[sid]["SoNo.xlsx"].items():
                headers = [str(x).strip() for x in sdata[0]]
                if "Nợ" in headers and "Đã trả" in headers and "Ngày" in headers:
                    no_idx, tra_idx, d_idx = headers.index("Nợ"), headers.index("Đã trả"), headers.index("Ngày")
                    if "còn nợ" in qtext or "khách nợ" in qtext:
                        tong_no, tong_tra = 0, 0
                        for r in sdata[1:]:
                            if len(r) > max(no_idx, tra_idx, d_idx):
                                r_date = parse_excel_date(r[d_idx])
                                if r_date and r_date <= e_date: # Cumulative nợ
                                    tong_no += parse_money(r[no_idx])
                                    tong_tra += parse_money(r[tra_idx])
                        ans = tong_no - tong_tra

        if sid == "dev_013":
            tong_tien = 0
            tong_don = set()
            for fname, sheets in stores_data[sid].items():
                if fname.startswith("BanHang_"):
                    sh = next(iter(sheets.values()))
                    headers = [str(x).strip() for x in sh[0]]
                    if "TT" in headers and "HĐ" in headers and "Ngày" in headers:
                        tt_idx, hd_idx, d_idx = headers.index("TT"), headers.index("HĐ"), headers.index("Ngày")
                        for r in sh[1:]:
                            if len(r) > max(tt_idx, hd_idx, d_idx):
                                r_date = parse_excel_date(r[d_idx])
                                if r_date:
                                    if s_date and not (s_date <= r_date <= e_date): continue
                                    if not s_date and r_date > e_date: continue
                                    m = parse_money(r[tt_idx])
                                    if m:
                                        tong_tien += m
                                        tong_don.add(str(r[hd_idx]).strip())
            if "doanh thu" in qtext or "bán được" in qtext: ans = tong_tien
            elif "đơn" in qtext: ans = len(tong_don)

        if sid == "dev_012" and "SoSuaXe.xlsx" in stores_data[sid] and "DanhSachTho.xlsx" in stores_data[sid]:
            tho_sh = next(iter(stores_data[sid]["DanhSachTho.xlsx"].values()))
            tho_hd = [str(x).strip() for x in tho_sh[0]]
            ht_idx, hh_idx = tho_hd.index("Họ tên"), tho_hd.index("Hoa hồng (%)")
            hoa_hong = {}
            for r in tho_sh[1:]:
                if len(r) > max(ht_idx, hh_idx):
                    hh_val = str(r[hh_idx]).replace("%", "").strip()
                    hoa_hong[str(r[ht_idx]).strip().lower()] = parse_money(hh_val) / 100 if hh_val else 0

            suaxe_sh = next(iter(stores_data[sid]["SoSuaXe.xlsx"].values()))
            sx_hd = [str(x).strip() for x in suaxe_sh[0]]
            t_idx, tien_idx, d_idx = sx_hd.index("Thợ"), sx_hd.index("Tiền"), sx_hd.index("Ngày")
            
            # Extract specific staff name if present
            target_staff = next((t for t in hoa_hong.keys() if t in qtext), None)
            
            if "hoa hồng" in qtext or "huê hồng" in qtext or "tiền công" in qtext:
                tong_hh = 0
                for r in suaxe_sh[1:]:
                    if len(r) > max(t_idx, tien_idx, d_idx):
                        r_date = parse_excel_date(r[d_idx])
                        if r_date:
                            if s_date and not (s_date <= r_date <= e_date): continue
                            if not s_date and r_date > e_date: continue
                            tho = str(r[t_idx]).strip().lower()
                            if target_staff and tho != target_staff: continue
                            tien = parse_money(r[tien_idx])
                            if tho in hoa_hong: tong_hh += tien * hoa_hong[tho]
                ans = tong_hh

        if ans is not None:
            if isinstance(ans, float) and ans.is_integer(): ans = int(ans)
            fixed_answers[qid] = ans
            print(f"- ID {qid} [{s_date} to {e_date}]:")
            print(f"  Cũ (Sai) : {wrong_qids[qid]}")
            print(f"  Mới (Fix): {ans}")

# --- 4. GỘP FILE ---
baseline_ans, baseline_abstain = {}, {}
with open(baseline_path, 'r', encoding='utf-8') as f:
    for line in f:
        if line.strip():
            o = json.loads(line)
            if o.get('type') != 'abstain': baseline_ans[o['id']] = o
            else: baseline_abstain[o['id']] = o

final_submission = []
for qid, ans in baseline_ans.items(): final_submission.append(ans)
for qid, ans_val in fixed_answers.items():
    final_submission.append({"id": qid, "type": "number", "answer": ans_val})

for qid in set(baseline_ans.keys()).union(set(baseline_abstain.keys())):
    if qid not in baseline_ans and qid not in fixed_answers:
        final_submission.append({"id": qid, "type": "abstain"})

with open(out_path, 'w', encoding='utf-8') as f:
    for ans in final_submission:
        f.write(json.dumps(ans, ensure_ascii=False) + "\n")
print(f"\n=> Đã ghi đè lỗi thành công! Đã tạo file: {out_path}")
print("HÃY LẤY FILE RESCUE NÀY NỘP LÊN PORTAL NGAY LẬP TỨC!")
