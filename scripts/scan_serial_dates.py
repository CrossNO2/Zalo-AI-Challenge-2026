import os, glob, csv, sqlite3, re
ROOT = r"D:\Github\Zalo AI Challenge\public_test\public_test\data"
def serial_share(vals):
    vals = [str(v).strip() for v in vals if v is not None and str(v).strip() != ""]
    if not vals: return (0, 0)
    return (sum(1 for v in vals if re.fullmatch(r"\d{5}(\.0)?", v)), len(vals))
for store in sorted(os.listdir(ROOT)):
    sd = os.path.join(ROOT, store)
    if not os.path.isdir(sd): continue
    for f in sorted(glob.glob(os.path.join(sd, "*"))):
        name = os.path.basename(f)
        try:
            if f.endswith(".csv"):
                with open(f, encoding="utf-8-sig", newline="") as fh:
                    rd = csv.reader(fh); h = next(rd, [])
                    cols = [i for i, c in enumerate(h) if re.search(r"ng[aà]y|date", c, re.I)]
                    vals = {i: [] for i in cols}
                    for k, row in enumerate(rd):
                        if k > 50000: break
                        for i in cols:
                            if i < len(row): vals[i].append(row[i])
                    for i in cols:
                        s, n = serial_share(vals[i])
                        if n: print(f"{store}/{name} [{h[i]}]: serial {s}/{n}")
            elif f.endswith(".xlsx"):
                import openpyxl
                wb = openpyxl.load_workbook(f, read_only=True, data_only=True)
                for ws in wb.worksheets[:3]:
                    rows = ws.iter_rows(max_row=3000, values_only=True)
                    data = list(rows)
                    if not data: continue
                    hdr = [str(c or "") for c in data[0]]
                    for i, c in enumerate(hdr):
                        if re.search(r"ng[aà]y|date", c, re.I):
                            s, n = serial_share([r[i] for r in data[1:] if i < len(r)])
                            if n: print(f"{store}/{name}:{ws.title} [{c}]: serial {s}/{n}")
            elif f.endswith((".sqlite", ".db")):
                con = sqlite3.connect(f"file:{f}?mode=ro", uri=True)
                for (t,) in con.execute("select name from sqlite_master where type='table'"):
                    cols = [r[1] for r in con.execute(f"pragma table_info('{t}')")]
                    for c in [c for c in cols if re.search(r"ng[aà]y|date", c, re.I)]:
                        vals = [r[0] for r in con.execute(f"select {c} from {t} limit 50000")]
                        s, n = serial_share(vals)
                        if n: print(f"{store}/{name}:{t} [{c}]: serial {s}/{n}")
                con.close()
        except Exception as e:
            print(f"{store}/{name}: LOI {type(e).__name__}: {e}")