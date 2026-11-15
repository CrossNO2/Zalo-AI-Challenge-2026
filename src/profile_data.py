from pathlib import Path
import pandas as pd
import sqlite3

DATA_DIR = Path("data/public_test")


def profile_table(name, df):
    print(f"\n  [{name}]")
    print(f"  Rows: {len(df):,} | Columns: {len(df.columns)}")

    for col in df.columns:
        print(f"    - {col}: {df[col].dtype}")

    print("  Sample:")
    print(df.head(2).to_string(index=False))


def inspect_file(path):
    print("\n" + "=" * 80)
    print(f"FILE: {path.relative_to(DATA_DIR)}")

    try:
        suffix = path.suffix.lower()

        if suffix == ".csv":
            df = pd.read_csv(path, nrows=1000)
            profile_table(path.name, df)

        elif suffix in [".xlsx", ".xls"]:
            sheets = pd.read_excel(path, sheet_name=None, nrows=1000)

            for name, df in sheets.items():
                profile_table(name, df)

        elif suffix in [".db", ".sqlite"]:
            with sqlite3.connect(path) as conn:
                tables = pd.read_sql(
                    "SELECT name FROM sqlite_master WHERE type='table'",
                    conn
                )

                for table in tables["name"]:
                    df = pd.read_sql(
                        f'SELECT * FROM "{table}" LIMIT 1000',
                        conn
                    )
                    profile_table(table, df)

    except Exception as e:
        print("ERROR:", e)


def main():
    if not DATA_DIR.exists():
        print("Public test directory not found:", DATA_DIR)
        return

    files = [
        p for p in DATA_DIR.rglob("*")
        if p.is_file() and p.suffix.lower() in
        [".csv", ".xlsx", ".xls", ".db", ".sqlite"]
    ]

    print("TOTAL FILES:", len(files))

    for path in sorted(files):
        inspect_file(path)


if __name__ == "__main__":
    main()

