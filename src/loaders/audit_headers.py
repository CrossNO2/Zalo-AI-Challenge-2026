from raw_loader import detect_header
from pathlib import Path
import pandas as pd
import sys

sys.stdout.reconfigure(encoding="utf-8")

DATA_DIR = Path("data/public_test/data")
OUTPUT = Path("outputs/header_audit.txt")

def main():
    with OUTPUT.open("w", encoding="utf-8") as f:
        for business in sorted(DATA_DIR.iterdir()):
            if not business.is_dir():
                continue

            print(f"\nBUSINESS: {business.name}", file=f)

            for path in sorted(business.iterdir()):
                if path.suffix.lower() not in [".xlsx", ".xls"]:
                    continue

                try:
                    workbook = pd.ExcelFile(path)

                    for sheet in workbook.sheet_names:
                        header = detect_header(path, sheet)

                        if header is None:
                            continue

                        df = pd.read_excel(
                            path,
                            sheet_name=sheet,
                            header=header,
                            nrows=2,
                            dtype=object
                        )

                        suspicious = (
                            len(df.columns) <= 2
                            or sum(str(c).startswith("Unnamed") for c in df.columns) > 0
                            or len(df.columns) != len(set(df.columns))
                        )

                        print(
                            f"\n{path.name} | {sheet}",
                            file=f
                        )
                        print(f"Header row: {header}", file=f)
                        print(f"Columns: {len(df.columns)}", file=f)
                        print(f"Names: {list(df.columns)}", file=f)
                        print(f"Suspicious: {suspicious}", file=f)

                except Exception as e:
                    print(f"ERROR: {path.name}: {e}", file=f)

    print(f"Report saved: {OUTPUT}")


if __name__ == "__main__":
    main()
