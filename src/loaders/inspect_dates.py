from pathlib import Path
from raw_loader import load_file
import pandas as pd

data_dir = Path("data/public_test/data")

for path in data_dir.rglob("ThuMayCu.xlsx"):
    tables = load_file(path)

    for name, df in tables.items():
        print(f"\nTABLE: {name}")
        print("DATE VALUE TYPES:")
        print(df["Ngày"].map(
            lambda x: type(x).__name__
        ).value_counts())

        print("\nSAMPLE DATE VALUES:")
        print(df["Ngày"].head(30).to_string(index=False))

        print("\nVALUES NOT PARSED:")
        parsed = pd.to_datetime(
            df["Ngày"],
            errors="coerce",
            dayfirst=True
        )

        print(
            df.loc[parsed.isna(), "Ngày"]
            .drop_duplicates()
            .head(30)
            .to_string(index=False)
        )