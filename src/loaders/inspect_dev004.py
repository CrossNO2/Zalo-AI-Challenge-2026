
from pathlib import Path
from raw_loader import load_file

DATA_DIR = Path("data/public_test/data")

for path in DATA_DIR.rglob("SoBanHang.xlsx"):
    if "dev_004" not in str(path):
        continue

    tables = load_file(path)

    for name in ["T01-2025", "T02-2025"]:
        if name not in tables:
            continue

        df = tables[name]

        print("\n" + "=" * 80)
        print("TABLE:", name)

        print("\nFIRST 25 ROWS:")
        print(df.head(25).to_string())

        print("\nROWS WITH CUSTOMER INFORMATION:")
        mask = df["Khách hàng (tên)"].notna()
        print(df.loc[mask].head(15).to_string())

        print("\nROWS WITHOUT CUSTOMER INFORMATION:")
        mask = df["Khách hàng (tên)"].isna()
        print(df.loc[mask].head(15).to_string())

        print("\nDUPLICATE ROW SAMPLES:")
        duplicates = df[df.duplicated(keep=False)]
        print(duplicates.head(20).to_string())

        print("\nDATETIME VALUE TYPES:")
        print(
            df["Thời gian"]
            .dropna()
            .map(lambda x: type(x).__name__)
            .value_counts()
        )
