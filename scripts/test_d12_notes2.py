import openpyxl
import pandas as pd
import sys
sys.stdout.reconfigure(encoding="utf-8")

wb = openpyxl.load_workbook("public_test/public_test/data/dev_012/SoSuaXe.xlsx", read_only=True)

notes = []
for sheet in wb.sheetnames:
    ws = wb[sheet]
    rows = list(ws.iter_rows(values_only=True))
    for r in rows:
        if r and len(r) >= 6 and r[5] and str(r[5]).strip() != "Ghi chú":
            notes.append((sheet, str(r[5]).strip()))

df_notes = pd.DataFrame(notes, columns=["sheet", "note"])
print("Total notes found:", len(df_notes))
print("Sample notes:")
print(df_notes["note"].value_counts().head(20))
