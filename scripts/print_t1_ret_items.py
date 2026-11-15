import sys
import pandas as pd
sys.stdout.reconfigure(encoding="utf-8")

df_t1 = pd.read_excel("public_test/public_test/data/dev_014/SoBanHang.xlsx", sheet_name="T1-2026", header=1)
ret = df_t1[df_t1["Ghi chú"].astype(str).str.lower().str.contains("khách trả lại")]
print(ret[["STT", "Hàng", "SL"]])
