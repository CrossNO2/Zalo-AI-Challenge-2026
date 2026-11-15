# scripts/diagnose_loader.py - CHI DOC. In duong dan, file, header de chan doan bo doc. Khong sua gi.
import os, re, csv, sqlite3, zipfile
import xml.etree.ElementTree as ET

ROOT = r"D:\Github\Zalo AI Challenge"
M = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
RR = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}"
PR = "{http://schemas.openxmlformats.org/package/2006/relationships}"
SKIP = {".venv", ".venv_qwen35", "experiments", "scratch", "submissions", "reports",
        "src", "scripts", "tests", "__pycache__"}
STORE_RE = re.compile(r"^(biz|dev)_\d{3}$")
DIAG = ["biz_101", "biz_102", "dev_001", "dev_006"]
MAXROW = 6

def find_stores():
    found = {}
    for dp, dn, fn in os.walk(ROOT):
        dn[:] = [d for d in dn if d not in SKIP and not d.startswith(".")]
        base = os.path.basename(dp)
        if STORE_RE.match(base):
            found.setdefault(base, []).append(dp)
    return found

def xlsx_sheets(path):
    out = []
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
            tgt = rels.get(sh.get(RR + "id"), "")
            if not tgt.startswith("xl/"): tgt = "xl/" + tgt
            rows = []
            if tgt in names:
                with z.open(tgt) as fh:
                    for _, row in ET.iterparse(fh, events=("end",)):
                        if row.tag != M + "row": continue
                        vals = {}
                        for c in row.iter(M + "c"):
                            letters = "".join(ch for ch in c.get("r") if ch.isalpha())
                            idx = 0
                            for ch in letters: idx = idx * 26 + ord(ch) - 64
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
                        if len(rows) >= 40: break
            out.append((sh.get("name"), rows))
    return out

def read_csv(path):
    for enc in ("utf-8-sig", "utf-8", "cp1258", "latin-1"):
        try:
            with open(path, encoding=enc, newline="") as f:
                return list(csv.reader(f))[:40], enc
        except UnicodeDecodeError:
            continue
    return [], None

def sqlite_tables(path):
    con = sqlite3.connect(f"file:{path}?mode=ro", uri=True)
    out = []
    for (t,) in con.execute("select name from sqlite_master where type='table'"):
        cols = [r[1] for r in con.execute(f"pragma table_info('{t}')")]
        rows = [["" if x is None else str(x) for x in r] for r in con.execute(f"select * from [{t}] limit 40")]
        out.append((t, [cols] + rows))
    con.close()
    return out

def show(title, rows):
    print(f"   [{title}]")
    for r in rows[:MAXROW]:
        print("     " + " | ".join(str(c)[:16] for c in r[:14]))

def main():
    stores = find_stores()
    print("== 1. DUONG DAN CAC STORE ==")
    for sid in sorted(stores):
        for dp in stores[sid]:
            files = []
            for f in sorted(os.listdir(dp)):
                p = os.path.join(dp, f)
                if os.path.isfile(p): files.append(f)
            split = "train" if "train" in dp.lower() else ("public" if "public" in dp.lower() else "?")
            print(f"  {sid} [{split}] {dp}")
            print(f"      {len(files)} file: {files[:12]}{' ...' if len(files) > 12 else ''}")
    print("\n== 2. CHAN DOAN BO DOC cho:", DIAG, "==")
    for sid in DIAG:
        if sid not in stores:
            print(f"\n-- {sid}: KHONG TIM THAY thu muc"); continue
        dp = stores[sid][0]
        print(f"\n-- {sid} tai {dp}")
        for f in sorted(os.listdir(dp)):
            p = os.path.join(dp, f)
            if os.path.isdir(p): continue
            ext = f.lower().rsplit(".", 1)[-1]
            try:
                if ext == "csv":
                    rows, enc = read_csv(p)
                    show(f"{f} enc={enc} rows={len(rows)}", rows)
                elif ext == "xlsx":
                    for name, rows in xlsx_sheets(p):
                        show(f"{f} | sheet '{name}' rows={len(rows)}", rows)
                elif ext in ("sqlite", "db"):
                    for t, rows in sqlite_tables(p):
                        show(f"{f} | table '{t}' rows={len(rows)-1}", rows)
            except Exception as e:
                print(f"   [{f}] LOI {type(e).__name__}: {e}")

if __name__ == "__main__":
    main()
