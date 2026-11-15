
from pathlib import Path
import re


INPUT_FILE = Path("outputs/data_quality_audit.txt")
OUTPUT_FILE = Path("outputs/audit_summary.txt")


def classify_table(file_name, table_name, columns):
    text = normalize(
        file_name + " " + table_name + " " + " ".join(columns)
    )

    if any(x in text for x in [
        "donhang_lo",
        "donhang_chitiet",
        "chitietdonhang",
        "order_detail"
    ]):
        return "Bảng chi tiết / liên kết đơn hàng"

    if any(x in text for x in [
        "donhang",
        "banhang",
        "so ban hang",
        "sales",
        "order"
    ]):
        return "Bảng giao dịch bán hàng"

    if any(x in text for x in [
        "donnhaphang",
        "nhaphang",
        "nhap hang",
        "purchase"
    ]):
        return "Bảng giao dịch nhập hàng"

    if any(x in text for x in [
        "sanpham",
        "hanghoa",
        "product",
        "danhmuc"
    ]):
        return "Bảng danh mục sản phẩm"

    if any(x in text for x in [
        "khachhang",
        "customer"
    ]):
        return "Bảng khách hàng"

    if any(x in text for x in [
        "nhacungcap",
        "supplier"
    ]):
        return "Bảng nhà cung cấp"

    if any(x in text for x in [
        "congno",
        "sono",
        "thanhtoan",
        "payment",
        "debt"
    ]):
        return "Bảng công nợ / thanh toán"

    if any(x in text for x in [
        "tonkho",
        "inventory",
        "stock"
    ]):
        return "Bảng tồn kho"

    if any(x in text for x in [
        "baohanh",
        "warranty"
    ]):
        return "Bảng bảo hành"

    return "Chưa phân loại"


def normalize(text):
    import unicodedata

    text = str(text).lower().replace("đ", "d")

    text = unicodedata.normalize("NFD", text)

    text = "".join(
        char for char in text
        if unicodedata.category(char) != "Mn"
    )

    return re.sub(r"\s+", " ", text)


def parse_reports(content):
    blocks = re.split(
        r"={20,}",
        content
    )

    tables = []

    for block in blocks:
        block = block.strip()

        if not block:
            continue

        business = re.search(
            r"BUSINESS:\s*(.+)",
            block
        )

        file_name = re.search(
            r"FILE:\s*(.+)",
            block
        )

        table_name = re.search(
            r"TABLE:\s*(.+)",
            block
        )

        rows = re.search(
            r"Rows:\s*(\d+)",
            block
        )

        columns = re.search(
            r"Column names:\s*(\[.*\])",
            block
        )

        if not all([
            business,
            file_name,
            table_name,
            rows,
            columns
        ]):
            continue

        try:
            column_names = eval(columns.group(1))
        except Exception:
            column_names = []

        missing = re.search(
            r"\[MISSING VALUES\](.*?)(?=\[|$)",
            block,
            re.S
        )

        duplicate = re.search(
            r"Exact duplicate rows:\s*(\d+)",
            block
        )

        date = re.search(
            r"(\d+)/(\d+) values parsed successfully",
            block
        )

        tables.append({
            "business": business.group(1).strip(),
            "file": file_name.group(1).strip(),
            "table": table_name.group(1).strip(),
            "rows": int(rows.group(1)),
            "columns": column_names,
            "missing": missing.group(1).strip() if missing else "",
            "duplicates": int(duplicate.group(1)) if duplicate else 0,
            "date_parse": date.groups() if date else None
        })

    return tables


def main():
    if not INPUT_FILE.exists():
        print("Audit file not found!")
        return

    content = INPUT_FILE.read_text(
        encoding="utf-8"
    )

    tables = parse_reports(content)

    categories = {}

    for table in tables:
        category = classify_table(
            table["file"],
            table["table"],
            table["columns"]
        )

        categories.setdefault(
            category,
            []
        ).append(table)

    lines = []

    lines.append("=" * 80)
    lines.append("DATABASE AUDIT SUMMARY")
    lines.append("=" * 80)

    lines.append(f"Total tables: {len(tables)}")

    lines.append("\n[TABLE CLASSIFICATION]")

    for category, items in sorted(categories.items()):
        total_rows = sum(
            item["rows"] for item in items
        )

        lines.append(
            f"\n{category}: {len(items)} tables, "
            f"{total_rows:,} rows"
        )

        for item in items:
            lines.append(
                f"  - {item['business']} | "
                f"{item['file']} | "
                f"{item['table']} | "
                f"{item['rows']:,} rows"
            )

    lines.append("\n[DUPLICATE OVERVIEW]")

    duplicate_tables = [
        item for item in tables
        if item["duplicates"] > 0
    ]

    lines.append(
        f"Tables containing exact duplicates: "
        f"{len(duplicate_tables)}"
    )

    for item in duplicate_tables:
        lines.append(
            f"  - {item['business']} | "
            f"{item['file']} | "
            f"{item['table']}: "
            f"{item['duplicates']} rows"
        )

    lines.append("\n[DATE PARSING OVERVIEW]")

    for item in tables:
        if item["date_parse"]:
            valid, total = item["date_parse"]

            lines.append(
                f"  - {item['business']} | "
                f"{item['file']} | "
                f"{valid}/{total} parsed"
            )

    OUTPUT_FILE.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    OUTPUT_FILE.write_text(
        "\n".join(lines),
        encoding="utf-8"
    )

    print("Summary completed!")
    print(f"Tables parsed: {len(tables)}")
    print(f"Output: {OUTPUT_FILE}")


if __name__ == "__main__":
    main()
