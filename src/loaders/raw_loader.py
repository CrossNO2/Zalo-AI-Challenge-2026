
from pathlib import Path
import pandas as pd
import sqlite3


HEADER_KEYWORDS = [
    "mã đơn hàng", "mã hàng", "mã hàng hóa", "mã sản phẩm",
    "ngày đặt hàng", "ngày bán", "ngày",
    "tên khách hàng", "tên sản phẩm", "tên hàng", "tên hàng hóa",
    "số lượng", "đơn giá", "giá bán", "giá sản phẩm",
    "thành tiền", "tổng tiền", "trạng thái",
    "khách hàng", "đơn vị tính", "ghi chú", "ghi tắt",
    "loại", "sđt", "imei", "barcode", "nhóm hàng",
    "tồn kho", "nhà cung cấp", "nhân viên",
    "địa chỉ", "bảo hành", "phiếu"
]

SUMMARY_KEYWORDS = [
    "tổng ngày", "cộng ngày", "tổng cộng",
    "cộng tổng", "tổng doanh thu"
]


def normalize(value):
    if pd.isna(value):
        return ""

    return str(value).strip().lower()


def detect_header(path, sheet_name, scan_rows=30):
    raw = pd.read_excel(
        path,
        sheet_name=sheet_name,
        header=None,
        nrows=scan_rows,
        dtype=object
    )

    best_row = None
    best_score = -1

    for i, row in raw.iterrows():
        values = [
            normalize(x)
            for x in row
            if pd.notna(x)
        ]

        if not values:
            continue

        keyword_count = sum(
            any(keyword == value or keyword in value
                for keyword in HEADER_KEYWORDS)
            for value in values
        )

        unique_count = len(set(values))
        non_empty = len(values)

        # Ưu tiên dòng có nhiều tên cột nhận diện được
        score = keyword_count * 10 + unique_count * 2 + non_empty

        if keyword_count >= 2 and score > best_score:
            best_score = score
            best_row = i

    return best_row


def load_excel(path):
    result = {}

    workbook = pd.ExcelFile(path)

    for sheet in workbook.sheet_names:
        header = detect_header(path, sheet)

        if header is None:
            continue

        df = pd.read_excel(
            path,
            sheet_name=sheet,
            header=header,
            dtype=object
        )

        df.columns = [
            str(col).strip() if pd.notna(col) else f"column_{i}"
            for i, col in enumerate(df.columns)
        ]

        df = df.dropna(how="all").copy()

        summary_mask = df.apply(
            lambda row: any(
                keyword in normalize(value)
                for value in row
                for keyword in SUMMARY_KEYWORDS
            ),
            axis=1
        )

        # Lưu riêng dòng tổng kết để đối soát
        summary_rows = df[summary_mask].copy()

        # Nhận diện header lặp
        header_values = [normalize(col) for col in df.columns]

        repeated_header_mask = df.apply(
            lambda row: (
                [
                    normalize(value)
                    for value in row
                ] == header_values
            ),
            axis=1
        )

        # Chỉ giữ các dòng giao dịch
        transaction_mask = ~summary_mask & ~repeated_header_mask
        transaction_df = df[transaction_mask].copy()

        transaction_df.attrs["summary_rows"] = summary_rows
        transaction_df.attrs["header_row"] = header

        result[sheet] = transaction_df

    return result


def load_csv(path):
    for encoding in ["utf-8-sig", "utf-8", "cp1258", "latin1"]:
        try:
            return pd.read_csv(path, encoding=encoding, dtype=object)
        except UnicodeDecodeError:
            continue

    raise ValueError(f"Cannot decode CSV: {path}")


def load_sqlite(path):
    result = {}

    with sqlite3.connect(path) as conn:
        tables = pd.read_sql_query(
            "SELECT name FROM sqlite_master WHERE type='table'",
            conn
        )["name"].tolist()

        for table in tables:
            result[table] = pd.read_sql_query(
                f'SELECT * FROM "{table}"',
                conn
            )

    return result


def load_file(path):
    path = Path(path)
    suffix = path.suffix.lower()

    if suffix in [".xlsx", ".xls"]:
        return load_excel(path)

    if suffix == ".csv":
        return {"data": load_csv(path)}

    if suffix in [".sqlite", ".db"]:
        return load_sqlite(path)

    return {}


if __name__ == "__main__":
    data_dir = Path("data/public_test/data")

    for business in sorted(data_dir.iterdir()):
        if not business.is_dir():
            continue

        print(f"\nBUSINESS: {business.name}")

        for path in sorted(business.iterdir()):
            if path.suffix.lower() not in [
                ".xlsx", ".xls", ".csv", ".sqlite", ".db"
            ]:
                continue

            try:
                tables = load_file(path)

                for name, df in tables.items():
                    print(
                        f"{path.name} | {name} | "
                        f"Transactions: {df.shape} | "
                        f"Summaries: {len(df.attrs.get('summary_rows', []))} | "
                        f"Columns: {list(df.columns)}"
                    )

                    if business.name == "dev_014":
                        summary = df.attrs.get("summary_rows")

                        if summary is not None and len(summary) > 0:
                            print(f"\nSUMMARY: {name}")
                            print(summary)

            except Exception as e:
                print(f"ERROR: {path.name}: {e}")