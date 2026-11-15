import sys
import os
import csv
import sqlite3
import zipfile
import xml.etree.ElementTree as ET
import json
import re
import collections
import unicodedata
import datetime

sys.stdout.reconfigure(encoding="utf-8")

rootdir = r"D:\Github\Zalo AI Challenge"
traindatadir = os.path.join(rootdir, "train", "train", "data")
if not os.path.exists(traindatadir):
    traindatadir = os.path.join(rootdir, "train", "data")

qfilepath = os.path.join(rootdir, "train", "train", "questions.jsonl")
if not os.path.exists(qfilepath):
    qfilepath = os.path.join(rootdir, "train", "questions.jsonl")

afilepath = os.path.join(rootdir, "train", "train", "answers.jsonl")
if not os.path.exists(afilepath):
    afilepath = os.path.join(rootdir, "train", "answers.jsonl")

outdir = os.path.join(rootdir, "reports", "archetype")
os.makedirs(outdir, exist_ok=True)

outjson = os.path.join(outdir, "store_structure.json")
outqcsv = os.path.join(outdir, "question_classes.csv")
outmapcsv = os.path.join(outdir, "store_intent_map.csv")

errlist = []

def logerr(scope, item, msg):
    errlist.append({"scope": str(scope), "item": str(item), "error": str(msg)})

def normtxt(s):
    if s is None:
        return ""
    t = unicodedata.normalize("NFC", str(s)).strip().lower()
    t = re.sub(r"\s+", " ", t)
    return t

def stripacc(s):
    t = normtxt(s).replace("đ", "d")
    t = "".join(c for c in unicodedata.normalize("NFD", t) if unicodedata.category(c) != "Mn")
    return t

def cleanid(s):
    return re.sub(r"[^a-z0-9]+", "", stripacc(s))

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

def parsenum(val):
    if val is None:
        return None
    if isinstance(val, (int, float)):
        return float(val)
    s = str(val).strip()
    if not s:
        return None
    s = re.sub(r"(?i)(vnđ|vnd|đồng|đ|d|\s)", "", s)
    if not s or s in ("-", ".", ","):
        return None
    if re.match(r"^-?\d{1,3}(\.\d{3})+(,\d+)?$", s):
        s = s.replace(".", "").replace(",", ".")
    elif re.match(r"^-?\d{1,3}(,\d{3})+(\.\d+)?$", s):
        s = s.replace(",", "")
    elif s.count(",") == 1 and s.count(".") == 0:
        parts = s.split(",")
        if len(parts[1]) == 3 and len(parts[0]) <= 3 and parts[0] not in ("0", "-0"):
            s = s.replace(",", "")
        else:
            s = s.replace(",", ".")
    try:
        return float(s)
    except Exception:
        return None

def parsedateval(val):
    if val is None:
        return (None, None)
    s = str(val).strip()
    if not s:
        return (None, None)
    num = parsenum(s)
    if num is not None and re.match(r"^\d+(\.0+)?$", s):
        iv = int(round(num))
        if 40000 <= iv <= 50000:
            dt = datetime.date(1899, 12, 30) + datetime.timedelta(days=iv)
            return (dt.isoformat(), "serial")
    m1 = re.match(r"^(\d{4})[-/](\d{1,2})[-/](\d{1,2})", s)
    if m1:
        try:
            dt = datetime.date(int(m1.group(1)), int(m1.group(2)), int(m1.group(3)))
            return (dt.isoformat(), "iso")
        except Exception:
            pass
    m2 = re.match(r"^(\d{1,2})[-/](\d{1,2})[-/](\d{4})", s)
    if m2:
        d1, d2, y = int(m2.group(1)), int(m2.group(2)), int(m2.group(3))
        try:
            dt = datetime.date(y, d1, d2)
            return (dt.isoformat(), "dmy")
        except Exception:
            try:
                dt = datetime.date(y, d2, d1)
                return (dt.isoformat(), "mdy")
            except Exception:
                pass
    return (None, None)

def readxlsx(filepath):
    sheets = []
    with zipfile.ZipFile(filepath, "r") as zf:
        namelist = set(zf.namelist())
        shared = []
        if "xl/sharedStrings.xml" in namelist:
            ssroot = ET.fromstring(zf.read("xl/sharedStrings.xml"))
            for si in ssroot:
                if tagname(si) == "si":
                    chunks = []
                    for node in si.iter():
                        if tagname(node) == "t" and node.text:
                            chunks.append(node.text)
                    shared.append("".join(chunks))
        relmap = {}
        relpath = "xl/_rels/workbook.xml.rels"
        if relpath in namelist:
            relroot = ET.fromstring(zf.read(relpath))
            for rel in relroot:
                if tagname(rel) == "Relationship":
                    rid = rel.attrib.get("Id", "")
                    tgt = rel.attrib.get("Target", "")
                    if rid and tgt:
                        if tgt.startswith("/"):
                            zp = tgt.lstrip("/")
                        elif tgt.startswith("xl/"):
                            zp = tgt
                        else:
                            zp = "xl/" + tgt.lstrip("./")
                        relmap[rid] = zp
        wbpath = "xl/workbook.xml"
        shlist = []
        if wbpath in namelist:
            wbroot = ET.fromstring(zf.read(wbpath))
            for elem in wbroot.iter():
                if tagname(elem) == "sheet":
                    sname = elem.attrib.get("name", "Sheet")
                    rid = ""
                    for k, v in elem.attrib.items():
                        if k.endswith("}id") or k == "r:id" or k == "id":
                            if v in relmap:
                                rid = v
                                break
                    zp = relmap.get(rid, "")
                    if zp and zp in namelist:
                        shlist.append((sname, zp))
        if not shlist:
            for name in sorted(namelist):
                if name.startswith("xl/worksheets/") and name.endswith(".xml"):
                    shlist.append((os.path.basename(name), name))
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
                            cref = celem.attrib.get("r", "")
                            cidx = coltoidx(cref)
                            if cidx < 0:
                                cidx = curidx
                            curidx = cidx + 1
                            ctype = celem.attrib.get("t", "")
                            val = ""
                            if ctype == "inlineStr":
                                parts = [n.text for n in celem.iter() if tagname(n) == "t" and n.text]
                                val = "".join(parts)
                            else:
                                vnode = None
                                for ch in celem:
                                    if tagname(ch) == "v":
                                        vnode = ch
                                        break
                                if vnode is not None and vnode.text is not None:
                                    rawv = vnode.text
                                    if ctype == "s":
                                        try:
                                            sidx = int(rawv)
                                            val = shared[sidx] if 0 <= sidx < len(shared) else rawv
                                        except Exception:
                                            val = rawv
                                    else:
                                        val = rawv
                            if val != "":
                                rowdict[cidx] = val
                                if cidx + 1 > maxcol:
                                    maxcol = cidx + 1
                    if rowdict:
                        rowarr = [rowdict.get(i, "") for i in range(maxcol)]
                        rawrows.append(rowarr)
            if maxcol > 0:
                normrows = [r + [""] * (maxcol - len(r)) for r in rawrows]
            else:
                normrows = []
            sheets.append((sname, normrows))
    return sheets

def readcsv(filepath):
    for enc in ("utf-8-sig", "utf-8", "cp1258", "latin-1"):
        try:
            with open(filepath, "r", encoding=enc, newline="") as f:
                sample = f.read(4096)
                f.seek(0)
                delim = ","
                if sample.count(";") > sample.count(",") and sample.count(";") > sample.count("\t"):
                    delim = ";"
                elif sample.count("\t") > sample.count(","):
                    delim = "\t"
                reader = csv.reader(f, delimiter=delim)
                rows = [r for r in reader if any(str(x).strip() for x in r)]
                return [("csv", rows)]
        except Exception:
            continue
    raise ValueError("Cannot decode CSV file")

def readsqlite(filepath):
    tables = []
    uri = "file:" + filepath.replace("\\", "/") + "?mode=ro"
    conn = sqlite3.connect(uri, uri=True)
    try:
        cur = conn.cursor()
        cur.execute("SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%'")
        tnames = [r[0] for r in cur.fetchall()]
        for tname in tnames:
            cur.execute(f'PRAGMA table_info("{tname}")')
            cols = [r[1] for r in cur.fetchall()]
            cur.execute(f'SELECT * FROM "{tname}"')
            fetched = cur.fetchall()
            rows = [cols] + [["" if v is None else str(v) for v in r] for r in fetched]
            tables.append((tname, rows))
    finally:
        conn.close()
    return tables

def detectheader(rows):
    if not rows:
        return (0, [], [])
    bestidx = 0
    bestscore = -1
    limit = min(10, len(rows))
    for i in range(limit):
        r = rows[i]
        nonempty = [str(x).strip() for x in r if str(x).strip() != ""]
        if len(nonempty) < 2:
            continue
        strcnt = sum(1 for x in nonempty if parsenum(x) is None and parsedateval(x)[0] is None)
        score = len(nonempty) * 2 + strcnt * 3
        if score > bestscore:
            bestscore = score
            bestidx = i
    hdr = [str(x).strip() for x in rows[bestidx]]
    datarows = rows[bestidx + 1:]
    return (bestidx, hdr, datarows)

def classifycols(headers):
    roles = {
        "datecols": [],
        "moneycols": [],
        "qtycols": [],
        "idcols": [],
        "statuscols": [],
        "entitycols": []
    }
    for idx, h in enumerate(headers):
        nh = normtxt(h)
        sh = stripacc(h)
        if not nh:
            continue
        if any(w in sh for w in ("ngay", "thoi gian", "date", "time", "gio", "han dung", "ky")):
            roles["datecols"].append(h)
        if any(w in sh for w in ("tien", "doanh thu", "gia", "thanh toan", "cong", "tri gia", "chiet khau", "giam", "phi", "vat", "thue", "no", "thu", "chi", "von", "lai", "luong", "hue hong")):
            roles["moneycols"].append(h)
        if any(w in sh for w in ("so luong", "sl", "ton", "luot", "so dot", "so phieu", "so don")):
            roles["qtycols"].append(h)
        if any(w in sh for w in ("ma", "id", "so hd", "so phieu", "bill", "code", "sku", "bien so")):
            roles["idcols"].append(h)
        if any(w in sh for w in ("trang thai", "tinh trang", "tien do", "status", "loai", "hinh thuc", "kenh")):
            roles["statuscols"].append(h)
        if any(w in sh for w in ("ten", "khach", "hang", "san pham", "mon", "nhan vien", "tho", "nha cung cap", "ncc", "hoat chat", "nhom", "viec", "lam gi", "topping")):
            roles["entitycols"].append(h)
    return roles

def isrowsum(row):
    joined = " | ".join(normtxt(x) for x in row if str(x).strip())
    if any(k in joined for k in ("tổng ngày", "cộng ngày", "tổng cộng", "tổng kết", "subtotal", "grand total")):
        return True
    firstnonempty = next((normtxt(x) for x in row if str(x).strip()), "")
    if firstnonempty in ("tổng", "cộng", "total"):
        return True
    return False

def analyzeatable(fname, tname, rows):
    hidx, hdr, drows = detectheader(rows)
    roles = classifycols(hdr)
    totalrows = len(drows)
    sumrows = 0
    cleanrows = []
    seen = set()
    duprows = 0
    for r in drows:
        if isrowsum(r):
            sumrows += 1
            continue
        sig = tuple(str(x).strip() for x in r)
        if sig in seen:
            duprows += 1
        else:
            seen.add(sig)
        cleanrows.append(r)
    mindate = None
    maxdate = None
    dateformats = collections.Counter()
    for dc in roles["datecols"]:
        if dc in hdr:
            cidx = hdr.index(dc)
            for r in cleanrows:
                if cidx < len(r):
                    dtstr, dtfmt = parsedateval(r[cidx])
                    if dtstr:
                        dateformats[dtfmt] += 1
                        if mindate is None or dtstr < mindate:
                            mindate = dtstr
                        if maxdate is None or dtstr > maxdate:
                            maxdate = dtstr
    statusvals = {}
    for sc in roles["statuscols"]:
        if sc in hdr:
            cidx = hdr.index(sc)
            vcnt = collections.Counter()
            for r in cleanrows:
                if cidx < len(r):
                    v = str(r[cidx]).strip()
                    if v:
                        vcnt[v] += 1
            if len(vcnt) <= 25:
                statusvals[sc] = dict(vcnt.most_common(15))
    return {
        "file": fname,
        "table": tname,
        "headerrowindex": hidx,
        "columns": hdr,
        "roles": roles,
        "rawdatarows": totalrows,
        "summaryrows": sumrows,
        "exactduplicaterows": duprows,
        "cleandatarows": len(cleanrows) - duprows,
        "mindate": mindate,
        "maxdate": maxdate,
        "dateformats": dict(dateformats),
        "statusvalues": statusvals,
        "cleanrowsdata": cleanrows,
        "seenrows": list(seen)
    }

def checkstoreinvariant(tablesinfo):
    hdrtbl = None
    dtltbl = None
    for t in tablesinfo:
        tn = stripacc(t["file"] + " " + t["table"])
        cols = [stripacc(c) for c in t["columns"]]
        hasorderid = any(w in c for c in cols for w in ("mahoadon", "madon", "maphieu", "mabill", "sohd", "orderid", "billid", "mahd"))
        hasprod = any(w in c for c in cols for w in ("masp", "mahang", "masanpham", "tenhang", "tensanpham", "tenmon", "mathuoc"))
        if hasorderid and not hasprod and ("hoa don" in tn or "don hang" in tn or "order" in tn or hdrtbl is None):
            hdrtbl = t
        elif hasorderid and hasprod and ("chi tiet" in tn or "detail" in tn or dtltbl is None):
            dtltbl = t
    if not hdrtbl or not dtltbl or hdrtbl is dtltbl:
        return {"applicable": False}
    hcols = hdrtbl["columns"]
    dcols = dtltbl["columns"]
    hidcol = next((c for c in hdrtbl["roles"]["idcols"] if any(k in stripacc(c) for k in ("hoadon", "don", "phieu", "bill", "hd"))), None)
    didcol = next((c for c in dtltbl["roles"]["idcols"] if any(k in stripacc(c) for k in ("hoadon", "don", "phieu", "bill", "hd"))), None)
    if not hidcol or not didcol:
        return {"applicable": False}
    hidx = hcols.index(hidcol)
    didx = dcols.index(didcol)
    dmoneycols = dtltbl["roles"]["moneycols"]
    hmoneycols = hdrtbl["roles"]["moneycols"]
    if not dmoneycols or not hmoneycols:
        return {"applicable": False}
    bestpair = None
    bestrate = -1.0
    for dmc in dmoneycols:
        dmcidx = dcols.index(dmc)
        dsums = collections.defaultdict(float)
        for r in dtltbl["seenrows"]:
            if didx < len(r) and dmcidx < len(r):
                oid = str(r[didx]).strip()
                val = parsenum(r[dmcidx])
                if oid and val is not None:
                    dsums[oid] += val
        if not dsums:
            continue
        for hmc in hmoneycols:
            hmcidx = hcols.index(hmc)
            diffs = []
            relerrs = []
            exact = 0
            total = 0
            for r in hdrtbl["seenrows"]:
                if hidx < len(r) and hmcidx < len(r):
                    oid = str(r[hidx]).strip()
                    hval = parsenum(r[hmcidx])
                    if oid in dsums and hval is not None:
                        dval = dsums[oid]
                        diff = abs(dval - hval)
                        diffs.append(diff)
                        rel = diff / max(abs(hval), 1.0)
                        relerrs.append(rel)
                        total += 1
                        if diff <= 1.0:
                            exact += 1
            if total > 0:
                rate = exact / total
                if rate > bestrate:
                    bestrate = rate
                    diffs.sort()
                    relerrs.sort()
                    p50 = diffs[len(diffs) // 2]
                    p90 = diffs[int(len(diffs) * 0.9)]
                    p95rel = relerrs[int(len(relerrs) * 0.95)]
                    bestpair = {
                        "applicable": True,
                        "headertable": hdrtbl["file"] + ":" + hdrtbl["table"],
                        "detailtable": dtltbl["file"] + ":" + dtltbl["table"],
                        "joinid": f"{hidcol} == {didcol}",
                        "headercol": hmc,
                        "detailcol": dmc,
                        "matchedorders": total,
                        "exactmatchrate": round(rate, 4),
                        "p50absdiff": round(p50, 2),
                        "p90absdiff": round(p90, 2),
                        "p95relerr": round(p95rel, 4)
                    }
    return bestpair if bestpair else {"applicable": False}

def detectdomain(readmetxt, tablesinfo):
    blob = stripacc(readmetxt + " " + " ".join(t["file"] + " " + t["table"] + " " + " ".join(t["columns"]) for t in tablesinfo))
    if any(k in blob for k in ("bien so", "sua xe", "phu tung", "cong tho", "phi dich vu", "luot xe", "bao hanh")):
        return "VEHICLE_REPAIR"
    if any(k in blob for k in ("hoat chat", "ke don", "nha thuoc", "duoc", "lieu dung", "so lo")):
        return "PHARMACY"
    if any(k in blob for k in ("thu may cu", "tra gop", "imei", "dung luong", "iphone", "samsung", "dien thoai")):
        return "PHONE_ELECTRONICS"
    if any(k in blob for k in ("topping", "size m", "size l", "ca sang", "ca chieu", "quan an", "ca phe", "tra sua", "phi phuc vu")):
        return "FNB_CAFE_RESTAURANT"
    if any(k in blob for k in ("vlxd", "vat lieu", "xi mang", "gach", "cat", "thep", "ong pvc", "dot giao")):
        return "CONSTRUCTION_MATERIALS"
    if any(k in blob for k in ("me va be", "bim", "ta", "sua bot", "diem thanh vien")):
        return "MOTHER_AND_BABY"
    return "GENERAL_RETAIL"

def detectstructgroup(filetypes, tablesinfo, invinfo):
    if "sqlite" in filetypes:
        return "SQLITE_POS_DB"
    if invinfo.get("applicable"):
        return "HEADER_DETAIL_SPLIT"
    if len(tablesinfo) == 1:
        return "SINGLE_FLAT_TABLE"
    if "xlsx" in filetypes and len(tablesinfo) > 1:
        return "MULTI_SHEET_XLSX"
    return "MULTI_FILE_CSV_HYBRID"

storeprofiles = {}
totalfiles = 0
totaltables = 0

if os.path.exists(traindatadir):
    storeids = sorted([d for d in os.listdir(traindatadir) if os.path.isdir(os.path.join(traindatadir, d)) and d.startswith("biz_")])
else:
    storeids = []
    logerr("INIT", traindatadir, "Train data directory not found")

for sid in storeids:
    sdir = os.path.join(traindatadir, sid)
    filetypes = set()
    tablesinfo = []
    readmetxt = ""
    sfiles = []
    for rdir, _, fnames in os.walk(sdir):
        for fn in sorted(fnames):
            sfiles.append(os.path.join(rdir, fn))
    for fpath in sorted(sfiles):
        relfn = os.path.relpath(fpath, sdir)
        ext = os.path.splitext(fpath)[1].lower()
        try:
            if ext in (".md", ".txt"):
                totalfiles += 1
                with open(fpath, "r", encoding="utf-8", errors="replace") as rf:
                    readmetxt += "\n" + rf.read()
            elif ext == ".csv":
                totalfiles += 1
                filetypes.add("csv")
                for tname, rows in readcsv(fpath):
                    totaltables += 1
                    tablesinfo.append(analyzeatable(relfn, tname, rows))
            elif ext == ".xlsx":
                totalfiles += 1
                filetypes.add("xlsx")
                for tname, rows in readxlsx(fpath):
                    totaltables += 1
                    tablesinfo.append(analyzeatable(relfn, tname, rows))
            elif ext in (".sqlite", ".db", ".sqlite3"):
                totalfiles += 1
                filetypes.add("sqlite")
                for tname, rows in readsqlite(fpath):
                    totaltables += 1
                    tablesinfo.append(analyzeatable(relfn, tname, rows))
        except Exception as e:
            logerr(sid, relfn, str(e))
    invinfo = checkstoreinvariant(tablesinfo)
    allmindates = [t["mindate"] for t in tablesinfo if t["mindate"]]
    allmaxdates = [t["maxdate"] for t in tablesinfo if t["maxdate"]]
    storemin = min(allmindates) if allmindates else None
    storemax = max(allmaxdates) if allmaxdates else None
    hasserial = any("serial" in t["dateformats"] for t in tablesinfo)
    totalsumrows = sum(t["summaryrows"] for t in tablesinfo)
    totalduprows = sum(t["exactduplicaterows"] for t in tablesinfo)
    domain = detectdomain(readmetxt, tablesinfo)
    sgroup = detectstructgroup(filetypes, tablesinfo, invinfo)
    for t in tablesinfo:
        t.pop("cleanrowsdata", None)
        t.pop("seenrows", None)
    storeprofiles[sid] = {
        "business_id": sid,
        "struct_group": sgroup,
        "domain": domain,
        "file_types": sorted(list(filetypes)),
        "table_count": len(tablesinfo),
        "min_date": storemin,
        "max_date": storemax,
        "has_excel_serial_date": hasserial,
        "total_summary_rows": totalsumrows,
        "total_exact_dup_rows": totalduprows,
        "invariant_a": invinfo,
        "tables": tablesinfo
    }

with open(outjson, "w", encoding="utf-8") as jf:
    json.dump(storeprofiles, jf, ensure_ascii=False, indent=2)

ansmap = {}
if os.path.exists(afilepath):
    with open(afilepath, "r", encoding="utf-8") as af:
        for line in af:
            if line.strip():
                try:
                    ao = json.loads(line)
                    qid = ao.get("id") or ao.get("question_id")
                    ansmap[qid] = ao
                except Exception as e:
                    logerr("ANSWERS", "line", str(e))
else:
    logerr("INIT", afilepath, "Answers file not found")

def detecttimegrain(qnorm, qstrip):
    if any(k in qnorm for k in ("tết", "âm lịch", "tháng chạp", "tháng giêng")):
        return "TET_LUNAR"
    if any(k in qnorm for k in ("ca sáng", "ca chiều", "ca tối", "buổi sáng", "buổi chiều", "buổi tối", "khung giờ", "giờ nào")):
        return "SHIFT_OR_HOUR"
    if any(k in qnorm for k in ("từ đầu năm", "từ đầu tháng", "tính đến", "đến hết ngày", "cuối ngày", "hết ngày")):
        return "AS_OF_CUMULATIVE"
    if re.search(r"\b(quý|q[1-4]|quy\s*[1-4])\b", qnorm):
        return "QUARTER"
    if re.search(r"\b(tuần|tuan)\b", qnorm):
        return "WEEK"
    if re.search(r"\b(tháng|thang|th\d+|t\d{1,2}/\d{4})\b", qnorm):
        return "MONTH"
    if re.search(r"\b(hôm nay|hnay|bữa nay|bữa ni|hôm qua|hqua|bữa qua|hôm kia|ngày)\b", qnorm) or re.search(r"\b\d{1,2}[/-]\d{1,2}([/-]\d{2,4})?\b", qnorm):
        return "DAY"
    if re.search(r"\b(năm|nam)\s*\d{4}\b", qnorm) or "năm nay" in qnorm or "năm ngoái" in qnorm:
        return "YEAR"
    return "UNSPECIFIED"

def detectentityfilter(qnorm):
    if re.search(r"\b(từ\s+\d+|trên\s+\d+|dưới\s+\d+|ít nhất\s+\d+|nhiều hơn\s+\d+)\b", qnorm):
        return "THRESHOLD_VALUE"
    if any(k in qnorm for k in ("nhân viên", "thợ", "thu ngân", "bác sĩ", "dược sĩ", "nv ")):
        return "STAFF"
    if any(k in qnorm for k in ("khách hàng", "khách quen", "khách lẻ", "khách mới", "biển số", "anh ", "chị ", "ông ", "bà ")):
        return "CUSTOMER"
    if any(k in qnorm for k in ("chuyển khoản", "tiền mặt", "quẹt thẻ", "momo", "ví", "trả góp", "mang về", "tại quán", "online", "ship")):
        return "PAYMENT_OR_CHANNEL"
    if any(k in qnorm for k in ("mặt hàng", "sản phẩm", "món", "thuốc", "hoạt chất", "nhóm", "loại", "dòng máy", "hãng", "size", "topping", "ống", "gạch", "sữa", "bỉm", "bia", "nước", "nhớt", "lốp", "ruột", "phụ kiện")):
        return "PRODUCT_OR_CATEGORY"
    return "NONE"

def checkdateoutofbounds(qnorm, asofstr, sprof):
    if not sprof or not sprof.get("min_date") or not sprof.get("max_date"):
        return False
    smin = sprof["min_date"]
    smax = sprof["max_date"]
    minyr = int(smin[:4])
    maxyr = int(smax[:4])
    years = [int(y) for y in re.findall(r"\b(20\d{2})\b", qnorm)]
    for y in years:
        if y < minyr or y > maxyr:
            return True
    mmy = re.findall(r"\b(?:tháng|thang|th|t)\s*(\d{1,2})\s*[/-]\s*(20\d{2})\b", qnorm)
    for mstr, ystr in mmy:
        m = int(mstr)
        y = int(ystr)
        if 1 <= m <= 12:
            ym = f"{y:04d}-{m:02d}"
            if ym < smin[:7] or ym > smax[:7]:
                return True
    return False

def classifyquestion(qobj, aobj, sprof):
    qraw = qobj.get("question", "")
    asof = qobj.get("as_of_date", "")
    qnorm = normtxt(qraw)
    qstrip = stripacc(qraw)
    atype = aobj.get("type", "unknown") if aobj else "unknown"
    tgrain = detecttimegrain(qnorm, qstrip)
    efilt = detectentityfilter(qnorm)

    if atype == "unanswerable":
        if checkdateoutofbounds(qnorm, asof, sprof):
            return ("U1_OUT_OF_BOUNDS_DATE", "unanswerable_date", tgrain, efilt)
        if any(k in qnorm for k in ("lãi ròng", "lợi nhuận ròng", "chi phí mặt bằng", "tiền điện", "giới tính", "khách nữ", "khách nam", "tuổi", "sinh nhật", "địa chỉ", "quận", "huyện", "lý do hủy", "đánh giá", "mấy sao", "giá vốn", "lãi gộp", "tiền lời")):
            return ("U2_MISSING_SCHEMA_ATTRIBUTE", "unanswerable_attr", tgrain, efilt)
        return ("U3_OTHER_UNANSWERABLE", "unanswerable_other", tgrain, efilt)

    if atype == "boolean" or any(k in qnorm for k in ("có phải", "đúng hay sai", "có hay không", "có vượt", "có đạt", "đúng không")):
        return ("T20_BOOLEAN_VERIFICATION", "boolean_flag", tgrain, efilt)

    if any(k in qnorm for k in ("so với", "tăng hay giảm", "tăng bao nhiêu", "giảm bao nhiêu", "chênh lệch", "hơn hay kém", "tốc độ tăng", "tăng trưởng")):
        metric = "growth_rate" if atype == "percent" or "%" in qnorm or "phần trăm" in qnorm else "period_diff"
        return ("T12_GROWTH_OR_COMPARISON", metric, tgrain, efilt)

    if any(k in qnorm for k in ("tỷ trọng", "tỉ trọng", "chiếm bao nhiêu %", "chiếm mấy %", "chiếm tỷ lệ", "đóng góp bao nhiêu %")):
        return ("T13_CONTRIBUTION_SHARE", "share_pct", tgrain, efilt)

    if any(k in qnorm for k in ("tỷ lệ hủy", "tỉ lệ hủy", "tỷ lệ đơn hủy", "tỷ lệ trả", "tỉ lệ trả", "phần trăm đơn hủy", "tỷ lệ hoàn")):
        return ("T05_CANCEL_OR_RETURN_RATE", "cancel_rate", tgrain, efilt)

    if any(k in qnorm for k in ("đơn hủy", "đơn bị hủy", "phiếu hủy", "hủy bao nhiêu đơn", "mấy đơn hủy", "đơn trả", "trả hàng", "hoàn hàng")) and any(k in qnorm for k in ("bao nhiêu", "mấy", "số đơn", "tổng số")):
        return ("T04_CANCEL_OR_RETURN_COUNT", "cancel_count", tgrain, efilt)

    if any(k in qnorm for k in ("trung bình", "bình quân", "aov")):
        return ("T14_AVERAGE_METRIC", "aov", tgrain, efilt)

    if atype == "date" or (any(k in qnorm for k in ("ngày nào", "hôm nào", "bữa nào", "tháng nào", "khung giờ nào", "giờ cao điểm")) and any(k in qnorm for k in ("cao nhất", "nhiều nhất", "thấp nhất", "ít nhất", "đắt khách nhất", "đỉnh nhất", "vắng nhất"))):
        return ("T09_PEAK_DATE_OR_TIME", "date_time", tgrain, efilt)

    if atype in ("list", "table") or re.search(r"\btop\s*\d+\b", qnorm) or any(k in qnorm for k in ("liệt kê", "danh sách", "những mặt hàng nào", "các mặt hàng nào")):
        return ("T10_TOP_N_LIST_OR_TABLE", "ranking_list", tgrain, efilt)

    if atype == "string" or (any(k in qnorm for k in ("nào", "ai ", "thợ nào", "nhân viên nào", "khách nào", "khách hàng nào", "món nào", "sản phẩm nào", "mặt hàng nào", "nhà cung cấp nào")) and any(k in qnorm for k in ("nhất", "đầu bảng", "chủ lực", "nhiều tiền nhất", "bán chạy", "ưa chuộng", "chăm chỉ", "giỏi nhất", "sộp nhất", "trung thành"))):
        return ("T11_TOP_1_ENTITY_STRING", "entity_name", tgrain, efilt)

    if any(k in qnorm for k in ("còn nợ", "công nợ", "ghi nợ", "nợ quá hạn", "thu nợ", "trả nợ", "khách nợ", "nợ nhà cung cấp", "phải thu", "phải trả")):
        return ("T15_DEBT_OR_RECEIVABLE", "debt", tgrain, efilt)

    if any(k in qnorm for k in ("tồn kho", "trong kho", "hàng dư", "cận date", "hết hạn", "nhập kho", "nhập hàng", "hết hàng", "hàng ế")):
        return ("T16_INVENTORY_OR_STOCK", "inventory", tgrain, efilt)

    if any(k in qnorm for k in ("lãi gộp", "lợi nhuận", "tiền lời", "giá vốn", "biên lợi nhuận")):
        return ("T17_PROFIT_OR_COGS", "profit", tgrain, efilt)

    if efilt == "STAFF" or any(k in qnorm for k in ("huê hồng", "hoa hồng", "tiền công", "thợ ", "nhân viên ")):
        return ("T27_STAFF_PERFORMANCE", "staff_metric", tgrain, efilt)

    if efilt == "CUSTOMER" or any(k in qnorm for k in ("bao nhiêu khách", "mấy khách", "khách mới", "khách quay lại", "khách quen")):
        return ("T18_CUSTOMER_ANALYSIS", "customer_metric", tgrain, efilt)

    if any(k in qnorm for k in ("bao nhiêu đơn", "mấy đơn", "số đơn", "tổng số đơn", "bao nhiêu hóa đơn", "mấy hóa đơn", "mấy phiếu", "bao nhiêu phiếu", "bao nhiêu lượt xe", "mấy lượt xe", "mấy đợt giao", "bao nhiêu đợt giao", "o đờ", "đh")):
        if not any(k in qnorm for k in ("doanh thu", "bán được bao nhiêu tiền", "thu về bao nhiêu tiền")):
            return ("T02_STORE_ORDER_COUNT", "order_count", tgrain, efilt)

    if any(k in qnorm for k in ("bao nhiêu ly", "mấy ly", "bao nhiêu lon", "bao nhiêu cái", "bao nhiêu cây", "bao nhiêu viên", "bao nhiêu hộp", "bao nhiêu bịch", "bao nhiêu gói", "bao nhiêu chai", "bao nhiêu đĩa", "bao nhiêu phần", "bao nhiêu chiếc", "bao nhiêu máy", "mấy máy", "số lượng bán", "bán ra bao nhiêu", "bán được mấy")):
        if "tiền" not in qnorm and "doanh thu" not in qnorm:
            return ("T07_ITEM_QUANTITY", "quantity", tgrain, efilt)

    if efilt == "PRODUCT_OR_CATEGORY" and any(k in qnorm for k in ("doanh thu", "bán được", "thu về", "tiền", "trị giá", "thành tiền")):
        return ("T06_ITEM_REVENUE", "revenue", tgrain, efilt)

    if any(k in qnorm for k in ("doanh thu", "dthu", "bán được bao nhiêu tiền", "bán đc bn tiền", "thu về bao nhiêu", "tổng tiền bán", "tổng tiền hàng", "bán được nhiêu tiền")):
        return ("T01_STORE_REVENUE", "revenue", tgrain, efilt)

    if atype == "number":
        return ("T01_STORE_REVENUE", "revenue", tgrain, efilt)

    return ("T99_OTHER_QUERY", "other", tgrain, efilt)

qrows = []
intentcounter = collections.Counter()
typecounter = collections.Counter()
storeintent = collections.defaultdict(lambda: collections.Counter())
storetype = collections.defaultdict(lambda: collections.Counter())

if os.path.exists(qfilepath):
    with open(qfilepath, "r", encoding="utf-8") as qf:
        for line in qf:
            if line.strip():
                try:
                    qo = json.loads(line)
                    qid = qo.get("id") or qo.get("question_id")
                    bid = qo.get("business_id") or qo.get("store_id") or "unknown"
                    asof = qo.get("as_of_date", "")
                    qtxt = qo.get("question", "")
                    ao = ansmap.get(qid, {})
                    atype = ao.get("type", "unknown")
                    ansval = ao.get("answer", "")
                    aliasval = ao.get("alias", [])
                    hasalias = bool(aliasval)
                    sprof = storeprofiles.get(bid, {})
                    sgroup = sprof.get("struct_group", "UNKNOWN")
                    sdom = sprof.get("domain", "UNKNOWN")
                    intent, metric, tgrain, efilt = classifyquestion(qo, ao, sprof)
                    intentcounter[intent] += 1
                    typecounter[atype] += 1
                    storeintent[bid][intent] += 1
                    storetype[bid][atype] += 1
                    qrows.append({
                        "id": qid,
                        "business_id": bid,
                        "struct_group": sgroup,
                        "domain": sdom,
                        "as_of_date": asof,
                        "intent": intent,
                        "metric": metric,
                        "time_grain": tgrain,
                        "entity_filter": efilt,
                        "answer_type": atype,
                        "has_alias": hasalias,
                        "gold_answer": json.dumps(ansval, ensure_ascii=False) if isinstance(ansval, (list, dict)) else ("" if ansval is None else str(ansval)),
                        "question": qtxt
                    })
                except Exception as e:
                    logerr("QUESTIONS", "line", str(e))
else:
    logerr("INIT", qfilepath, "Questions file not found")

qfieldnames = [
    "id", "business_id", "struct_group", "domain", "as_of_date",
    "intent", "metric", "time_grain", "entity_filter",
    "answer_type", "has_alias", "gold_answer", "question"
]

with open(outqcsv, "w", encoding="utf-8-sig", newline="") as cf:
    writer = csv.DictWriter(cf, fieldnames=qfieldnames)
    writer.writeheader()
    writer.writerows(qrows)

allintents = sorted(intentcounter.keys())
mapfieldnames = [
    "business_id", "struct_group", "domain", "file_types",
    "table_count", "has_excel_serial_date", "total_summary_rows",
    "invariant_exact_rate", "total_questions", "unanswerable_count"
] + allintents

maprows = []
for sid in sorted(storeprofiles.keys()):
    sp = storeprofiles[sid]
    inv = sp.get("invariant_a", {})
    invrate = inv.get("exactmatchrate", "") if inv.get("applicable") else "N/A"
    totq = sum(storeintent[sid].values())
    unans = storetype[sid].get("unanswerable", 0)
    row = {
        "business_id": sid,
        "struct_group": sp["struct_group"],
        "domain": sp["domain"],
        "file_types": "+".join(sp["file_types"]),
        "table_count": sp["table_count"],
        "has_excel_serial_date": sp["has_excel_serial_date"],
        "total_summary_rows": sp["total_summary_rows"],
        "invariant_exact_rate": invrate,
        "total_questions": totq,
        "unanswerable_count": unans
    }
    for it in allintents:
        row[it] = storeintent[sid].get(it, 0)
    maprows.append(row)

with open(outmapcsv, "w", encoding="utf-8-sig", newline="") as mf:
    writer = csv.DictWriter(mf, fieldnames=mapfieldnames)
    writer.writeheader()
    writer.writerows(maprows)

print("=" * 78)
print("BÁO CÁO TỔNG KẾT PROFILER & ARCHETYPE (30 STORES TRAIN - 3.000 CÂU HỎI)")
print("=" * 78)
print(f"1. Số store đã xử lý      : {len(storeprofiles)}")
print(f"2. Tổng số file đã đọc    : {totalfiles} (Tổng số bảng/sheet: {totaltables})")
print(f"3. Tổng số câu hỏi xử lý  : {len(qrows)} (Đáp án khớp ID: {len(ansmap)})")
print(f"4. Tổng số lỗi ghi nhận   : {len(errlist)}")

print("\n--- PHÂN BỐ NHÓM CẤU TRÚC STORE (STRUCTURAL ARCHETYPES) ---")
sgcnt = collections.Counter(v["struct_group"] for v in storeprofiles.values())
for k, v in sgcnt.most_common():
    print(f"  {k:<28} : {v:>3} stores")

print("\n--- PHÂN BỐ NGÀNH HÀNG (DOMAIN ARCHETYPES) ---")
domcnt = collections.Counter(v["domain"] for v in storeprofiles.values())
for k, v in domcnt.most_common():
    print(f"  {k:<28} : {v:>3} stores")

print("\n--- THỐNG KÊ ĐẶC TÍNH VẬT LÝ & INVARIANT A TRÊN 30 STORES ---")
serialstores = [k for k, v in storeprofiles.items() if v["has_excel_serial_date"]]
sumrowstores = [k for k, v in storeprofiles.items() if v["total_summary_rows"] > 0]
dupstores = [k for k, v in storeprofiles.items() if v["total_exact_dup_rows"] > 0]
invstores = [(k, v["invariant_a"]) for k, v in storeprofiles.items() if v["invariant_a"].get("applicable")]
print(f"  Stores có ngày Excel Serial : {len(serialstores)} -> {serialstores}")
print(f"  Stores có dòng Tổng/Cộng    : {len(sumrowstores)} -> {sumrowstores}")
print(f"  Stores có dòng lặp Exact    : {len(dupstores)} -> {dupstores}")
print(f"  Stores đo được Invariant A  : {len(invstores)}")
for sid, inv in invstores:
    print(f"    - {sid}: {inv['headercol']} vs SUM({inv['detailcol']}) | ExactRate={inv['exactmatchrate']*100:.1f}% | P50Diff={inv['p50absdiff']} | P90Diff={inv['p90absdiff']} | N={inv['matchedorders']}")

print("\n--- BẢNG TỔNG KẾT PHÂN LOẠI 3.000 CÂU HỎI THEO INTENT ---")
print(f"  {'INTENT CLASS':<32} | {'SỐ CÂU':>6} | {'TỶ LỆ %':>7}")
print("  " + "-" * 52)
for k, v in intentcounter.most_common():
    pct = (v / len(qrows) * 100.0) if qrows else 0.0
    print(f"  {k:<32} | {v:>6} | {pct:>6.2f}%")

print("\n--- BẢNG PHÂN BỐ KIỂU ĐÁP ÁN (ANSWER TYPES) ---")
for k, v in typecounter.most_common():
    pct = (v / len(qrows) * 100.0) if qrows else 0.0
    print(f"  {k:<20} : {v:>5} ({pct:>5.2f}%)")

if errlist:
    print("\n--- CHI TIẾT LỖI GHI NHẬN ---")
    for e in errlist[:15]:
        print(f"  [{e['scope']}] {e['item']}: {e['error']}")

print("\n--- ĐƯỜNG DẪN 3 FILE KẾT QUẢ ---")
print(f"  (1) {outjson}")
print(f"  (2) {outqcsv}")
print(f"  (3) {outmapcsv}")
print("=" * 78)
