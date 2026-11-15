import sys
import os
import json
import re
import datetime
import zipfile
import xml.etree.ElementTree as ET

sys.stdout.reconfigure(encoding="utf-8")
rootdir = r"D:\Github\Zalo AI Challenge"

# --- 1. HÀM ĐỌC XLSX ---
def tagname(elem):
    return elem.tag.split("}")[-1] if "}" in elem.tag else elem.tag

def coltoidx(cellref):
    if not cellref:
        return -1
    m = re.match(r"^([A-Za-z]+)", str(cellref))
    if not m:
        return -1
    letters = m.group(1).upper()
    idx = 0
    for ch in letters:
        idx = idx * 26 + (ord(ch) - ord("A") + 1)
    return idx - 1

def parse_date(date_str):
    if not date_str: return None
    date_str = str(date_str).strip()
    
    # Excel serial date
    try:
        if date_str.replace('.', '').isdigit():
            serial = int(float(date_str))
            if 30000 < serial < 60000:
                dt = datetime.date(1899, 12, 30) + datetime.timedelta(days=serial)
                return dt.strftime('%Y-%m-%d')
    except:
        pass
        
    m = re.match(r"(\d{1,2})[-/](\d{1,2})[-/](\d{4})", date_str)
    if m:
        return f"{m.group(3)}-{int(m.group(2)):02d}-{int(m.group(1)):02d}"
    m = re.match(r"(\d{4})[-/](\d{1,2})[-/](\d{1,2})", date_str)
    if m:
        return f"{m.group(1)}-{int(m.group(2)):02d}-{int(m.group(3)):02d}"
    return None

def parse_money(val_str):
    if not val_str: return 0
    if isinstance(val_str, (int, float)): return float(val_str)
    s = str(val_str).replace(",", "").replace(" ", "").replace("đ", "").replace("VND", "").strip()
    try:
        return float(s)
    except:
        return 0

def read_xlsx_fast(filepath):
    sheets = {}
    with zipfile.ZipFile(filepath, "r") as zf:
        namelist = set(zf.namelist())
        shared = []
        if "xl/sharedStrings.xml" in namelist:
            ssroot = ET.fromstring(zf.read("xl/sharedStrings.xml"))
            for si in ssroot:
                if tagname(si) == "si":
                    chunks = [node.text for node in si.iter() if tagname(node) == "t" and node.text]
                    shared.append("".join(chunks))
        
        relmap = {}
        if "xl/_rels/workbook.xml.rels" in namelist:
            relroot = ET.fromstring(zf.read("xl/_rels/workbook.xml.rels"))
            for rel in relroot:
                if tagname(rel) == "Relationship":
                    rid = rel.attrib.get("Id", "")
                    tgt = rel.attrib.get("Target", "")
                    if tgt.startswith("/"): zp = tgt.lstrip("/")
                    elif tgt.startswith("xl/"): zp = tgt
                    else: zp = "xl/" + tgt.lstrip("./")
                    relmap[rid] = zp
                    
        shlist = []
        if "xl/workbook.xml" in namelist:
            wbroot = ET.fromstring(zf.read("xl/workbook.xml"))
            for elem in wbroot.iter():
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
                            if cidx < 0: cidx = curidx
                            curidx = cidx + 1
                            ctype = celem.attrib.get("t", "")
                            
                            val = ""
                            if ctype == "inlineStr":
                                val = "".join([n.text for n in celem.iter() if tagname(n) == "t" and n.text])
                            else:
                                vnode = next((ch for ch in celem if tagname(ch) == "v"), None)
                                if vnode is not None and vnode.text is not None:
                                    rawv = vnode.text
                                    if ctype == "s":
                                        try: val = shared[int(rawv)]
                                        except: val = rawv
                                    else: val = rawv
                            if val:
                                rowdict[cidx] = val
                                maxcol = max(maxcol, cidx + 1)
                    if rowdict:
                        rawrows.append([rowdict.get(i, "") for i in range(maxcol)])
            if rawrows:
                sheets[sname] = rawrows
    return sheets

# --- 2. TÌM FILE CÂU HỎI ---
def find_file(root, filename):
    for dirpath, _, filenames in os.walk(root):
        if filename in filenames: return os.path.join(dirpath, filename)
    return None

qfilepath = find_file(rootdir, "questions.jsonl")
if not qfilepath:
    print("Lỗi: Không tìm thấy questions.jsonl")
    sys.exit(1)

outdir = os.path.join(rootdir, "reports", "surgical_strike")
os.makedirs(outdir, exist_ok=True)
outpath = os.path.join(outdir, "cand_dev011_to_014.jsonl")

# --- 3. ĐỌC DỮ LIỆU ---
stores_data = {}
for sid in ["dev_011", "dev_012", "dev_013", "dev_014"]:
    dpath = find_file(rootdir, sid)
    if dpath: dpath = os.path.dirname(dpath)
    else: dpath = os.path.join(rootdir, "public_test", "data", sid) # Fallback
    
    stores_data[sid] = {}
    if os.path.exists(dpath):
        for fname in os.listdir(dpath):
            if fname.endswith(".xlsx"):
                stores_data[sid][fname] = read_xlsx_fast(os.path.join(dpath, fname))

# --- 4. ENGINE XỬ LÝ ---
answers = []
with open(qfilepath, 'r', encoding='utf-8') as f:
    for line in f:
        if not line.strip(): continue
        q = json.loads(line)
        sid = q.get("business_id") or q.get("store_id") or q.get("db_id")
        if sid not in ["dev_011", "dev_012", "dev_013", "dev_014"]: continue
        
        qtext = q.get("question", "").lower()
        qid = q.get("id")
        
        ans = None
        
        # --- DEV_011 & DEV_014 (Điện thoại) ---
        if sid in ["dev_011", "dev_014"]:
            if "SoBanHang.xlsx" in stores_data[sid]:
                sheets = stores_data[sid]["SoBanHang.xlsx"]
                sh = next(iter(sheets.values())) # Lấy sheet đầu tiên
                headers = [str(x).strip() for x in sh[0]]
                if "Thành tiền" in headers:
                    tt_idx = headers.index("Thành tiền")
                    
                    if "doanh thu" in qtext or "bán được bao nhiêu tiền" in qtext:
                        ans = sum(parse_money(r[tt_idx]) for r in sh[1:] if len(r) > tt_idx and str(r[tt_idx]).strip())
                    elif "bao nhiêu đơn" in qtext or "số đơn" in qtext:
                        ans = len([r for r in sh[1:] if len(r) > tt_idx and str(r[tt_idx]).strip()])
        
        # Công nợ dev_014
        if sid == "dev_014" and "SoNo.xlsx" in stores_data[sid]:
            for sname, sdata in stores_data[sid]["SoNo.xlsx"].items():
                headers = [str(x).strip() for x in sdata[0]]
                if "Nợ" in headers and "Đã trả" in headers:
                    no_idx, tra_idx = headers.index("Nợ"), headers.index("Đã trả")
                    if "còn nợ" in qtext or "khách nợ" in qtext:
                        tong_no = sum(parse_money(r[no_idx]) for r in sdata[1:] if len(r) > no_idx)
                        tong_tra = sum(parse_money(r[tra_idx]) for r in sdata[1:] if len(r) > tra_idx)
                        ans = tong_no - tong_tra

        # --- DEV_013 (Mẹ & Bé) ---
        if sid == "dev_013":
            tong_tien = 0
            tong_don = set()
            for fname, sheets in stores_data[sid].items():
                if fname.startswith("BanHang_"):
                    sh = next(iter(sheets.values()))
                    headers = [str(x).strip() for x in sh[0]]
                    if "TT" in headers and "HĐ" in headers:
                        tt_idx, hd_idx = headers.index("TT"), headers.index("HĐ")
                        for r in sh[1:]:
                            if len(r) > max(tt_idx, hd_idx):
                                m = parse_money(r[tt_idx])
                                if m:
                                    tong_tien += m
                                    tong_don.add(str(r[hd_idx]).strip())
            
            if "doanh thu" in qtext or "bán được bao nhiêu tiền" in qtext:
                ans = tong_tien
            elif "bao nhiêu đơn" in qtext or "số đơn" in qtext:
                ans = len(tong_don)

        # --- DEV_012 (Sửa xe) ---
        if sid == "dev_012" and "SoSuaXe.xlsx" in stores_data[sid] and "DanhSachTho.xlsx" in stores_data[sid]:
            tho_sh = next(iter(stores_data[sid]["DanhSachTho.xlsx"].values()))
            tho_hd = [str(x).strip() for x in tho_sh[0]]
            
            if "Họ tên" in tho_hd and "Hoa hồng (%)" in tho_hd:
                ht_idx, hh_idx = tho_hd.index("Họ tên"), tho_hd.index("Hoa hồng (%)")
                hoa_hong = {}
                for r in tho_sh[1:]:
                    if len(r) > max(ht_idx, hh_idx):
                        hh_val = str(r[hh_idx]).replace("%", "").strip()
                        hoa_hong[str(r[ht_idx]).strip()] = parse_money(hh_val) / 100 if hh_val else 0

                suaxe_sh = next(iter(stores_data[sid]["SoSuaXe.xlsx"].values()))
                sx_hd = [str(x).strip() for x in suaxe_sh[0]]
                if "Thợ" in sx_hd and "Tiền" in sx_hd:
                    t_idx, tien_idx = sx_hd.index("Thợ"), sx_hd.index("Tiền")
                    
                    if "hoa hồng" in qtext or "huê hồng" in qtext or "tiền công" in qtext:
                        tong_hh = 0
                        for r in suaxe_sh[1:]:
                            if len(r) > max(t_idx, tien_idx):
                                tho = str(r[t_idx]).strip()
                                tien = parse_money(r[tien_idx])
                                if tho in hoa_hong:
                                    tong_hh += tien * hoa_hong[tho]
                        ans = tong_hh

        if ans is not None:
            if isinstance(ans, float) and ans.is_integer():
                ans = int(ans)
            answers.append({"id": qid, "type": "number", "answer": ans})

print(f"Đã xử lý xong. Tìm được đáp án cho {len(answers)} câu.")
with open(outpath, 'w', encoding='utf-8') as f:
    for a in answers:
        f.write(json.dumps(a, ensure_ascii=False) + "\n")
print(f"Đã ghi kết quả ra: {outpath}")
