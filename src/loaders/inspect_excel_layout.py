
from pathlib import Path
import pandas as pd

targets = [
    Path("data/public_test/data/dev_001/So_chi_tiet_ban_hang.xlsx"),
    Path("data/public_test/data/dev_002/BanHang_T10_2025.xlsx"),
    Path("data/public_test/data/dev_002/BanHang_T11_2025.xlsx"),
]

for path in targets:
    print("\n" + "=" * 90)
    print("FILE:", path)

    df = pd.read_excel(path, header=None)

    print("SHAPE:", df.shape)
    print("\nFIRST 12 ROWS:")

    for idx, row in df.head(12).iterrows():
        values = [
            f"{col}={value!r}"
            for col, value in row.items()
            if pd.notna(value)
        ]
        print(f"Row {idx}: " + " | ".join(values))

    print("\nROWS CONTAINING SUMMARY KEYWORDS:")

    for idx, row in df.iterrows():
        values = [str(x) for x in row if pd.notna(x)]
        text = " ".join(values).lower()

        if any(key in text for key in [
            "tổng ngày", "cộng ngày", "tổng cộng", "cộng tổng"
        ]):
            print(f"Row {idx}: {values}")
