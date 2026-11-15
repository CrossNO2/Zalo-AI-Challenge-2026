from pathlib import Path
import pandas as pd

DATA_DIR = Path("data/public_test")
OUTPUT = Path("outputs/header_inspection.txt")


def inspect_excel(path, out):
    sheets = pd.read_excel(
        path,
        sheet_name=None,
        header=None,
        nrows=12,
        dtype=object
    )

    for sheet, df in sheets.items():
        out.write("\n" + "=" * 90 + "\n")
        out.write(f"FILE: {path}\nSHEET: {sheet}\n")

        for i, row in df.iterrows():
            values = [
                str(x).strip() if pd.notna(x) else ""
                for x in row.tolist()
            ]

            non_empty = sum(bool(x) for x in values)

            out.write(
                f"ROW {i}: ({non_empty} cells) "
                + " | ".join(values)
                + "\n"
            )


def main():
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)

    with OUTPUT.open("w", encoding="utf-8-sig") as out:
        for path in sorted(DATA_DIR.rglob("*")):
            if path.is_file() and path.suffix.lower() in [".xlsx", ".xls"]:
                try:
                    inspect_excel(path, out)
                except Exception as e:
                    out.write(f"\nERROR: {path}: {e}\n")


if __name__ == "__main__":
    main()
