from pathlib import Path
import pandas as pd
import sqlite3

DATA_DIR = Path("data/public_test")


def inspect_file(path):
    print(f"\n{'=' * 60}")
    print(f"FILE: {path.name}")

    try:
        if path.suffix.lower() == ".csv":
            df = pd.read_csv(path)
            print(df.head())
            print("Shape:", df.shape)
            print("Columns:", list(df.columns))

        elif path.suffix.lower() in [".xlsx", ".xls"]:
            sheets = pd.read_excel(path, sheet_name=None)

            for name, df in sheets.items():
                print(f"\nSheet: {name}")
                print(df.head())
                print("Shape:", df.shape)
                print("Columns:", list(df.columns))

        elif path.suffix.lower() in [".db", ".sqlite"]:
            conn = sqlite3.connect(path)
            tables = pd.read_sql(
                "SELECT name FROM sqlite_master WHERE type='table'",
                conn
            )

            for table in tables["name"]:
                df = pd.read_sql(
                    f'SELECT * FROM "{table}" LIMIT 5',
                    conn
                )
                print(f"\nTable: {table}")
                print(df)

            conn.close()

    except Exception as e:
        print("ERROR:", e)


def main():
    for path in DATA_DIR.rglob("*"):
        if path.is_file() and path.suffix.lower() in [
            ".csv", ".xlsx", ".xls", ".db", ".sqlite"
        ]:
            inspect_file(path)


if __name__ == "__main__":
    main()
