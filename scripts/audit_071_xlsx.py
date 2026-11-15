# scripts/audit_071_xlsx.py - CHI DOC
import os, glob, json, hashlib, zipfile, collections
import xml.etree.ElementTree as ET

ROOT = r"D:\Github\Zalo AI Challenge"
PT = os.path.join(ROOT, "public_test", "public_test")
DATA = os.path.join(PT, "data")
QS = os.path.join(PT, "questions.jsonl")
BASE = os.path.join(ROOT, "submissions", "BASELINE_PORTAL_071.jsonl")
FALLBACK = os.path.join(ROOT, "reports", "candidates_review", "cand_dev007_NAME2_on067.jsonl")
OUT = os.path.join(ROOT, "reports", "audit_071_xlsx.txt")
log = []
def out(s=""):
    print(s); log.append(s)

M = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
R = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}"
PR = "{http://schemas.openxmlformats.org/package/2006/relationships}"

qmap = {}
for l in open(QS, encoding="utf-8"):
    if l.strip():
        q = json.loads(l); qmap[q["id"]] = q

base_path = BASE if os.path.exists(BASE) else FALLBACK
out(f"== 1. Baseline: {base_path}")
out(f"   SHA256: {hashlib.sha256(open(base_path, 'rb').read()).hexdigest()}")
ans = {}
for l in open(base_path, encoding="utf-8"):
    if l.strip():
        r = json.loads(l)
        if r.get("type") != "abstain":
            ans[r["id"]] = r
out(f"   so cau tra loi: {len(ans)}")
bystore = collections.Counter(qmap[i]["business_id"] for i in ans if i in qmap)
out(f"   theo store: {dict(sorted(bystore.items()))}")

def read_xlsx(path, nrows=3):
    res = []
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
            name = sh.get("name")
            tgt = rels.get(sh.get(R + "id"), "")
            if not tgt.startswith("xl/"):
                tgt = "xl/" + tgt
            if tgt not in names:
                res.append((name, "KHONG TIM THAY " + tgt, [])); continue
            rows = []
            with z.open(tgt) as fh:
                for ev, row in ET.iterparse(fh, events=("end",)):
                    if row.tag != M + "row":
                        continue
                    vals = {}
                    for c in row.iter(M + "c"):
                        letters = "".join(ch for ch in c.get("r") if ch.isalpha())
                        idx = 0
                        for ch in letters:
                            idx = idx * 26 + ord(ch) - 64
                        t = c.get("t"); v = c.find(M + "v")
                        if t == "s" and v is not None:
                            val = ss[int(v.text)]
                        elif t == "inlineStr":
                            val = "".join(x.text or "" for x in c.iter(M + "t"))
                        else:
                            val = v.text if v is not None else ""
                        vals[idx - 1] = val
                    rows.append([vals.get(i, "") for i in range(max(vals) + 1)] if vals else [])
                    row.clear()
                    if len(rows) >= nrows:
                        break
            res.append((name, "", rows))
    return res

out("\n== 2. XLSX: cac sheet, 3 dong dau ==")
for st in sorted(os.listdir(DATA)):
    sd = os.path.join(DATA, st)
    if not os.path.isdir(sd):
        continue
    for f in sorted(glob.glob(os.path.join(sd, "*.xlsx"))):
        out(f"\n-- {st}/{os.path.basename(f)}")
        try:
            for name, err, rows in read_xlsx(f):
                out(f"   sheet '{name}' {err}")
                for r in rows[:3]:
                    out("     " + " | ".join(str(x)[:18] for x in r[:12]))
        except Exception as e:
            out(f"   LOI {type(e).__name__}: {e}")

out("\n== 3. dev_006: 7 cau nghi ngo ==")
for qid in ["q_4807f35b3b8c", "q_6cb40ee1f329", "q_6dc8a5070da6", "q_f20f4f3ec923",
            "q_f264ab49a2c8", "q_f9912ee059c9", "q_3b70619cf8cc"]:
    q = qmap.get(qid, {}); a = ans.get(qid, {})
    out(f"  {qid} | as_of={q.get('as_of_date')} | 071={a.get('answer')} | {q.get('question', '')[:100]}")

os.makedirs(os.path.dirname(OUT), exist_ok=True)
open(OUT, "w", encoding="utf-8").write("\n".join(log))
out(f"\nDa ghi: {OUT}")