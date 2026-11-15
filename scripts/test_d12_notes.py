import openpyxl
import pandas as pd
import sys
sys.stdout.reconfigure(encoding="utf-8")

wb = openpyxl.load_workbook("public_test/public_test/data/dev_012/SoSuaXe.xlsx", read_only=True)
print("dev_012 sheets:", wb.sheetnames)

# Inspect Ghi chú across sheets
notes = []
for sheet in wb.sheetnames:
    ws = wb[sheet]
    rows = list(ws.iter_rows(values_only=True))
    if not rows: continue
    header = rows[0]
    # find Ghi chu
    gc_idx = -1
    for i, col in enumerate(header):
        if col and "ghi" in str(col).lower():
            gc_idx = i
            break
    if gc_idx >= 0:
        for r in rows[1:]:
            if r and len(r) > gc_idx and r[gc_idx]:
                notes.append((sheet, r[gc_idx]))

df_notes = pd.DataFrame(notes, columns=["sheet", "note"])
print("Total notes found:", len(df_notes))
print("Sample notes:")
print(df_notes["note"].value_counts().head(15))
