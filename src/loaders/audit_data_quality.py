
from pathlib import Path
import pandas as pd
import re
import unicodedata

from raw_loader import load_file


DATA_DIR = Path("data/public_test/data")
OUTPUT_DIR = Path("outputs")
OUTPUT_FILE = OUTPUT_DIR / "data_quality_audit.txt"


DATE_KEYWORDS = {
    "ngay",
    "ngay nhap",
    "ngay dat hang",
    "ngay ban",
    "ngay nhan",
    "ngay mua",
    "ngay tra",
    "ngay gop",
    "ngay thanh toan",
    "thoi gian",
    "date",
    "datetime",
    "time"
}

CURRENCY_KEYWORDS = {
    "gia",
    "gia 1 dv",
    "gia san pham",
    "gia ban",
    "gia von",
    "gia thu",
    "thanh tien",
    "tong tien",
    "tong phieu",
    "amount",
    "price",
    "cost",
    "no",
    "da tra",
    "tra truoc",
    "gop thang",
    "da gop"
}

SUMMARY_KEYWORDS = [
    "tong ngay",
    "cong ngay",
    "tong cong",
    "cong tong",
    "tong doanh thu",
    "tong tien"
]


def normalize(value):
    value = str(value).strip().lower()
    value = value.replace("đ", "d")

    value = unicodedata.normalize("NFD", value)

    value = "".join(
        char for char in value
        if unicodedata.category(char) != "Mn"
    )

    return re.sub(r"\s+", " ", value)


def parse_date(value):
    if pd.isna(value):
        return pd.NaT

    if isinstance(value, (int, float)) and not isinstance(value, bool):
        if 1 <= value <= 100000:
            return pd.to_datetime(
                value,
                unit="D",
                origin="1899-12-30",
                errors="coerce"
            )

        return pd.NaT

    if isinstance(value, pd.Timestamp):
        return value

    if isinstance(value, str):
        value = value.strip()

        if not value:
            return pd.NaT

        match = re.fullmatch(
            r"(\d{1,2})\s+thg\s+(\d{1,2})\s+(\d{4})",
            value,
            flags=re.IGNORECASE
        )

        if match:
            day, month, year = map(int, match.groups())

            return pd.to_datetime(
                f"{day}/{month}/{year}",
                format="%d/%m/%Y",
                errors="coerce"
            )

        if re.fullmatch(r"\d{1,2}/\d{1,2}", value):
            return pd.to_datetime(
                value + "/2025",
                format="%d/%m/%Y",
                errors="coerce"
            )

        if re.fullmatch(r"\d{4}-\d{2}-\d{2}", value):
            return pd.to_datetime(
                value,
                format="%Y-%m-%d",
                errors="coerce"
            )

        if re.fullmatch(r"\d{1,2}/\d{1,2}/\d{4}", value):
            return pd.to_datetime(
                value,
                format="%d/%m/%Y",
                errors  ="coerce"
            )

    return pd.to_datetime(value, errors="coerce")



def is_currency(value):
    if pd.isna(value):
        return False

    if isinstance(value, (int, float)):
        return True

    value = str(value).strip().lower()

    if not value:
        return False

    pattern = (
        r"^-?\s*[\d.,]+(?:\s*[\d.,]+)*\s*"
        r"(đ|vnd|vnđ|k|tr|triệu|nghìn)?$"
    )

    return bool(re.fullmatch(pattern, value))


def is_summary_row(row):
    for value in row:
        if pd.isna(value):
            continue

        text = normalize(value)

        if any(
            keyword in text
            for keyword in SUMMARY_KEYWORDS
        ):
            return True

    return False


def audit_missing(df):
    lines = ["[MISSING VALUES]"]

    missing = df.isna().sum()
    missing = missing[missing > 0]

    if missing.empty:
        lines.append("No missing values")
    else:
        for col, count in missing.items():
            percentage = (
                count / len(df) * 100
                if len(df) > 0 else 0
            )

            lines.append(
                f"{col}: {count}/{len(df)} "
                f"({percentage:.2f}%)"
            )

    return lines


def audit_duplicates(df):
    lines = ["[DUPLICATE ROWS]"]

    duplicate_count = df.duplicated().sum()

    lines.append(
        f"Exact duplicate rows: {duplicate_count}"
    )

    return lines


def audit_dates(df):
    lines = ["[DATE CANDIDATES]"]

    candidates = [
        col for col in df.columns
        if normalize(col) in DATE_KEYWORDS
    ]

    if not candidates:
        lines.append("No date columns detected")
        return lines

    for col in candidates:
        parsed = df[col].apply(parse_date)

        valid = parsed.notna().sum()

        lines.append(
            f"{col}: {valid}/{len(df)} "
            "values parsed successfully"
        )

        types = (
            df[col]
            .dropna()
            .map(lambda x: type(x).__name__)
            .value_counts()
        )

        lines.append(
            f"  Value types: {dict(types)}"
        )

        invalid = df.loc[
            df[col].notna() & parsed.isna(),
            col
        ]

        if not invalid.empty:
            lines.append(
                f"  Invalid examples: "
                f"{invalid.drop_duplicates().head(10).tolist()}"
            )

    return lines


def audit_currency(df):
    lines = ["[CURRENCY CANDIDATES]"]

    candidates = [
        col for col in df.columns
        if normalize(col) in CURRENCY_KEYWORDS
    ]

    if not candidates:
        lines.append("No currency columns detected")
        return lines

    for col in candidates:
        valid = df[col].apply(is_currency).sum()

        lines.append(
            f"{col}: {valid}/{len(df)} "
            "values match currency patterns"
        )

    return lines


def audit_summaries(df):
    lines = ["[POSSIBLE SUMMARY OR NOTE ROWS]"]

    summary_mask = df.apply(
        is_summary_row,
        axis=1
    )

    count = summary_mask.sum()

    lines.append(f"Candidate rows: {count}")

    if count > 0:
        lines.append(
            df.loc[summary_mask]
            .head(10)
            .to_string()
        )

    return lines


def audit_stt(df):
    lines = ["[STT CHECK]"]

    candidates = [
        col for col in df.columns
        if normalize(col) in {"stt", "so thu tu"}
    ]

    if not candidates:
        lines.append("No STT column")
        return lines

    for col in candidates:
        values = pd.to_numeric(
            df[col],
            errors="coerce"
        )

        lines.append(
            f"{col}: {values.notna().sum()}/{len(df)} "
            "numeric values"
        )

    return lines


def audit_table(business, file_name, table_name, df):
    lines = []

    lines.append("=" * 80)
    lines.append(f"BUSINESS: {business}")
    lines.append(f"FILE: {file_name}")
    lines.append(f"TABLE: {table_name}")
    lines.append(f"Rows: {len(df)}")
    lines.append(f"Columns: {len(df.columns)}")
    lines.append(f"Column names: {list(df.columns)}")

    lines.extend(audit_missing(df))
    lines.extend(audit_duplicates(df))
    lines.extend(audit_dates(df))
    lines.extend(audit_currency(df))
    lines.extend(audit_summaries(df))
    lines.extend(audit_stt(df))

    summary_rows = df.attrs.get("summary_rows")

    lines.append("\n[LOADER SUMMARY ROWS]")

    if summary_rows is not None and len(summary_rows) > 0:
        lines.append(
            f"Summary rows: {len(summary_rows)}"
        )

        if isinstance(summary_rows, pd.DataFrame):
            lines.append(
                summary_rows.head(10).to_string()
            )
        else:
            lines.append(str(summary_rows))
    else:
        lines.append("No loader summary rows")

    return "\n".join(lines)


def main():
    OUTPUT_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    reports = []
    table_count = 0

    for business_dir in sorted(DATA_DIR.iterdir()):
        if not business_dir.is_dir():
            continue

        business = business_dir.name

        for path in sorted(business_dir.iterdir()):
            if path.suffix.lower() not in [
                ".xlsx", ".xls", ".csv", ".sqlite", ".db"
            ]:
                continue

            try:
                tables = load_file(path)

                for table_name, df in tables.items():
                    report = audit_table(
                        business,
                        path.name,
                        table_name,
                        df
                    )

                    reports.append(report)
                    table_count += 1

            except Exception as error:
                reports.append(
                    f"ERROR: {business}/{path.name}: {error}"
                )

    OUTPUT_FILE.write_text(
        "\n\n".join(reports),
        encoding="utf-8"
    )

    print("Audit completed!")
    print(f"Tables audited: {table_count}")
    print(f"Output: {OUTPUT_FILE}")


if __name__ == "__main__":
    main()
