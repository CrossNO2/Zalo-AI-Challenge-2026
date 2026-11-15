# -*- coding: utf-8 -*-
"""
Builder for DataMate V2.1 Canonical Database (data/v2_1/canonical_v2_1.db)
Preserves data/v2_0/canonical_v2.db 100% immutable.
Builds clean slv_dev_001_sales (90,297 clean items) and quarantines 554 summary rows.
"""
import sys
import sqlite3
import openpyxl
from pathlib import Path
from datetime import datetime

sys.stdout.reconfigure(encoding="utf-8")

REPO_ROOT = Path(r"D:\Github\Zalo AI Challenge")
SRC_DB = REPO_ROOT / "data" / "v2_0" / "canonical_v2.db"
DST_DB = REPO_ROOT / "data" / "v2_1" / "canonical_v2_1.db"
XLSX_PATH = REPO_ROOT / "public_test" / "public_test" / "data" / "dev_001" / "So_chi_tiet_ban_hang.xlsx"

DST_DB.parent.mkdir(parents=True, exist_ok=True)
if DST_DB.exists():
    DST_DB.unlink()

print(f"Copying existing canonical tables from {SRC_DB} to {DST_DB}...")
conn_src = sqlite3.connect(SRC_DB)
conn_dst = sqlite3.connect(DST_DB)

# Copy all schema and data from V2.0 (except slv_dev_001_sales if it exists)
conn_src.backup(conn_dst)
conn_src.close()

cur = conn_dst.cursor()

# Drop the old unsegregated slv_dev_001_sales if present
cur.execute("DROP TABLE IF EXISTS slv_dev_001_sales")
conn_dst.commit()

# Create clean slv_dev_001_sales
cur.execute("""
CREATE TABLE slv_dev_001_sales (
    store_id TEXT NOT NULL DEFAULT 'dev_001',
    order_date TEXT,
    order_id TEXT,
    product_name TEXT,
    unit TEXT,
    quantity REAL,
    unit_price REAL,
    line_total INTEGER,
    order_status TEXT,
    converted_quantity REAL,
    customer_name TEXT,
    _source_file TEXT,
    _source_row_num INTEGER
)
""")

# Read Excel and insert clean rows, segregating summary rows to quarantine_records
print(f"Reading {XLSX_PATH} and segregating summary rows...")
wb = openpyxl.load_workbook(XLSX_PATH, data_only=True, read_only=True)
ws = wb.active

clean_rows = []
quarantine_rows = []

last_order_date = None
last_order_id = None
last_order_status = None

def parse_date(date_str):
    if not date_str:
        return ""
    date_str = str(date_str).strip().split(" ")[0]
    if "/" in date_str:
        parts = date_str.split("/")
        if len(parts) == 3:
            d, m, y = parts[0], parts[1], parts[2]
            return f"{y}-{m.zfill(2)}-{d.zfill(2)}"
    return date_str

for row_idx, row in enumerate(ws.iter_rows(values_only=True), start=1):
    if row_idx <= 4:
        continue # Title and header rows

    ng_raw = row[0]
    ma_raw = row[1]
    th_raw = row[2]
    dvt_raw = row[3]
    sl_raw = row[4]
    dg_raw = row[5]
    tt_raw = row[6]
    st_raw = row[7]
    slqd_raw = row[8]
    kh_raw = row[9]

    kh_str = str(kh_raw).strip() if kh_raw else ""
    th_str = str(th_raw).strip() if th_raw else ""

    # Parse numeric line_total
    tt_val = 0
    if tt_raw is not None:
        try:
            tt_val = int(round(float(str(tt_raw).replace(",", "").strip())))
        except Exception:
            tt_val = 0

    # Summary row detection (multiple independent signals)
    is_summary = (
        "cộng ngày" in kh_str.lower() or
        "tổng" in kh_str.lower() or
        (th_raw is None and dg_raw is None and sl_raw is None and tt_val > 0)
    )

    if is_summary:
        quarantine_rows.append((
            "dev_001",
            "So_chi_tiet_ban_hang.xlsx",
            row_idx,
            "DAILY_SUMMARY_ROW",
            "customer_name",
            f"Daily subtotal row '{kh_str}' with amount={tt_val:,}",
            "Daily summary row segregated from sales orders",
            datetime.now().isoformat()
        ))
    else:
        # Legitimate transaction
        # Clean date
        if ng_raw:
            order_date = parse_date(ng_raw)
            last_order_date = order_date
        else:
            order_date = last_order_date

        if ma_raw:
            order_id = str(ma_raw).strip()
            last_order_id = order_id
        else:
            order_id = last_order_id

        status = str(st_raw).strip() if st_raw else "Hoàn thành"

        # Quantity
        qty = 0.0
        if sl_raw:
            try:
                # Could be string like '1 lon' or numeric
                qty_clean = "".join([c for c in str(sl_raw) if c.isdigit() or c == "."])
                qty = float(qty_clean) if qty_clean else 1.0
            except:
                qty = 1.0

        # Unit price
        price = 0.0
        if dg_raw:
            try:
                price = float(str(dg_raw).replace(",", "").strip())
            except:
                price = 0.0

        clean_rows.append((
            "dev_001",
            order_date,
            order_id,
            th_str,
            str(dvt_raw).strip() if dvt_raw else "",
            qty,
            price,
            tt_val,
            status,
            1.0,
            kh_str,
            "So_chi_tiet_ban_hang.xlsx",
            row_idx
        ))

print(f"Parsed {len(clean_rows):,} clean sales transactions.")
print(f"Segregated {len(quarantine_rows):,} daily summary rows.")

# Insert clean transactions
cur.executemany("""
INSERT INTO slv_dev_001_sales (
    store_id, order_date, order_id, product_name, unit, quantity,
    unit_price, line_total, order_status, converted_quantity,
    customer_name, _source_file, _source_row_num
) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
""", clean_rows)

# Insert quarantined summary rows
cur.executemany("""
INSERT INTO quarantine_records (
    store_id, source_table, source_row_num, error_code, error_column, raw_value, quarantine_reason, quarantined_at
) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
""", quarantine_rows)

# Create index
cur.execute("CREATE INDEX IF NOT EXISTS idx_slv_dev001_date ON slv_dev_001_sales(order_date)")
cur.execute("CREATE INDEX IF NOT EXISTS idx_slv_dev001_status ON slv_dev_001_sales(order_status)")
cur.execute("CREATE INDEX IF NOT EXISTS idx_slv_dev001_prod ON slv_dev_001_sales(product_name)")

conn_dst.commit()

# Verify counts and revenue
cur.execute("SELECT COUNT(*) FROM slv_dev_001_sales")
print("Total rows in slv_dev_001_sales:", cur.fetchone()[0])

cur.execute("SELECT COUNT(*) FROM quarantine_records WHERE store_id = 'dev_001'")
print("Total quarantined rows for dev_001:", cur.fetchone()[0])

# Recompute the 2 questions on the new canonical database
cur.execute("""
SELECT SUM(line_total) FROM slv_dev_001_sales
WHERE order_date LIKE '2025-11-%'
  AND (order_status IS NULL OR order_status NOT IN ('Huỷ', 'hủy', 'Đã hủy', 'trả hàng'))
""")
rev_nov_2025 = cur.fetchone()[0]

cur.execute("""
SELECT SUM(line_total) FROM slv_dev_001_sales
WHERE order_date LIKE '2026-01-%'
  AND (order_status IS NULL OR order_status NOT IN ('Huỷ', 'hủy', 'Đã hủy', 'trả hàng'))
""")
rev_jan_2026 = cur.fetchone()[0]

cur.execute("""
SELECT SUM(line_total) FROM slv_dev_001_sales
WHERE product_name LIKE '%Bia Heineken 330ml%'
  AND order_date LIKE '2025-07-%'
  AND (order_status IS NULL OR order_status NOT IN ('Huỷ', 'hủy', 'Đã hủy', 'trả hàng'))
""")
rev_heineken = cur.fetchone()[0]

print(f"\n--- VERIFICATION ON CANONICAL V2.1 DB ---")
print(f"q_49b8346acb90 (Nov 2025): {rev_nov_2025:,} (Expected: 301,865,700)")
print(f"q_4cffc6443c2c (Jan 2026): {rev_jan_2026:,} (Expected: 301,576,200)")
print(f"q_01d1fc600b26 (Heineken): {rev_heineken:,} (Expected: 2,491,000)")

assert rev_nov_2025 == 301865700, f"Mismatch Nov 2025! {rev_nov_2025}"
assert rev_jan_2026 == 301576200, f"Mismatch Jan 2026! {rev_jan_2026}"
assert rev_heineken == 2491000, f"Mismatch Heineken! {rev_heineken}"

print("\nAll dev_001 canonical calculations MATCH 100%!")
conn_dst.close()
