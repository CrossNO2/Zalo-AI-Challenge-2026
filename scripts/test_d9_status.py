import pandas as pd
import sys
sys.stdout.reconfigure(encoding="utf-8")

df9 = pd.read_csv("public_test/public_test/data/dev_009/danh_sach_hoa_don.csv")
print("dev_009 columns:", df9.columns.tolist())
print(df9.head(2).to_dict(orient="records"))
for col in df9.columns:
    if any(k in col.lower() for k in ["trạng thái", "status", "huỷ", "trả", "ghi chú"]):
        print(f"Col {col} unique values:", df9[col].value_counts(dropna=False).head(5))
