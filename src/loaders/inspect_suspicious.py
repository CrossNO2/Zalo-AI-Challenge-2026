
from pathlib import Path
import pandas as pd

DATA_DIR = Path("data/public_test/data")
OUTPUT_DIR = Path("outputs")
OUTPUT_DIR.mkdir(exist_ok=True)

REPORT = []

def log(value=""):
    REPORT.append(str(value))

def inspect_file(path):
    log("=" * 80)
    log(f"FILE: {path}")

    try:
        sheets = pd.read_excel(path, sheet_name=None)
    except Exception as e:
        log(f"ERROR: {e}")
        return

    for sheet_name, df in sheets.items():
        log("-" * 80)
        log(f"SHEET: {sheet_name}")
        log(f"Shape: {df.shape}")

        # 1. Tìm các dòng bị lặp lại header
        log("\n[REPEATED HEADER ROWS]")

        repeated = []
        for idx, row in df.iterrows():
            matched = 0
            checked = 0

            for col in df.columns:
                value = row[col]

                if pd.isna(value):
                    continue

                checked += 1
                if str(value).strip() == str(col).strip():
                    matched += 1

            if checked > 0 and matched == checked:
                repeated.append(idx)

        log(f"Count: {len(repeated)}")
        for idx in repeated[:20]:
            log(f"Row {idx}: {df.iloc[idx].to_dict()}")

        # 2. Kiểm tra các dòng có dữ liệu thiếu
        log("\n[ROWS WITH MISSING VALUES]")

        missing_rows = df[df.isna().any(axis=1)]
        log(f"Count: {len(missing_rows)}")

        for idx, row in missing_rows.head(10).iterrows():
            log(f"Row {idx}: {row.to_dict()}")

        # 3. Kiểm tra các cột ngày
        log("\n[DATE VALUE SAMPLES]")

        date_cols = [
            col for col in df.columns
            if any(word in str(col).lower()
                   for word in ["ngày", "date", "time", "thời gian"])
        ]

        for col in date_cols:
            log(f"\nColumn: {col}")
            log(f"Data type: {df[col].dtype}")

            values = df[col].dropna()
            log(f"Non-null values: {len(values)}")

            for value in values.head(10):
                log(f"{repr(value)} | type={type(value).__name__}")

            # Lấy ví dụ những giá trị không parse được
            parsed = pd.to_datetime(df[col], errors="coerce", dayfirst=True)
            invalid = df[df[col].notna() & parsed.isna()]

            log(f"Unparsed values: {len(invalid)}")
            for idx, row in invalid.head(10).iterrows():
                log(f"Row {idx}: {repr(row[col])}")

        # 4. Kiểm tra các dòng trùng lặp
        log("\n[DUPLICATE ROW SAMPLES]")

        duplicated = df[df.duplicated(keep=False)]
        log(f"Rows involved: {len(duplicated)}")

        for idx, row in duplicated.head(20).iterrows():
            log(f"Row {idx}: {row.to_dict()}")


# Chỉ kiểm tra các file đang có dấu hiệu bất thường
targets = [
    DATA_DIR / "dev_001" / "So_chi_tiet_ban_hang.xlsx",
    DATA_DIR / "dev_002" / "BanHang_T10_2025.xlsx",
    DATA_DIR / "dev_002" / "BanHang_T11_2025.xlsx",
]

for path in targets:
    if path.exists():
        inspect_file(path)
    else:
        log(f"FILE NOT FOUND: {path}")

output_path = OUTPUT_DIR / "suspicious_inspection.txt"
output_path.write_text("\n".join(REPORT), encoding="utf-8")

print(f"Inspection completed: {output_path}")
