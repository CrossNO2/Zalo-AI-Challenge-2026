import sys
import csv
import sqlite3
from pathlib import Path

sys.stdout.reconfigure(encoding='utf-8')
REPO_ROOT = Path(r"D:\Github\Zalo AI Challenge")
db_path = REPO_ROOT / "colab_submission_pack" / "public_test_inference.db"

conn = sqlite3.connect(db_path)
cur = conn.cursor()

cur.execute("SELECT name FROM sqlite_master WHERE type='table'")
tables = [r[0] for r in cur.fetchall()]

mapping_rows = []

for tbl in tables:
    if tbl == "calendar":
        continue
    parts = tbl.split("_")
    store_id = f"{parts[0]}_{parts[1]}" if len(parts) >= 2 else "other"
    
    cur.execute(f"PRAGMA table_info([{tbl}])")
    cols = [r[1] for r in cur.fetchall()]
    
    for col in cols:
        col_lower = col.lower().strip()
        status = "MAPPED"
        trans_rule = "Direct Pass-through"
        silver_type = "TEXT"
        silver_col = col_lower.replace(" ", "_").replace("(", "").replace(")", "").replace("/", "_").replace("-", "_")
        gold_view = "None"
        gold_attr = "None"
        notes = "Standard attribute"
        
        # Classify column semantics
        if any(k in col_lower for k in ["ma don", "ma hoa don", "so hoa don", "ma don hang"]):
            silver_col = "order_id"
            silver_type = "TEXT"
            trans_rule = "TRIM; Scoped forward-fill on blank continuation"
            gold_view = "v_gold_sales_order_items / v_gold_sales_orders"
            gold_attr = "order_id (Business PK)"
        elif any(k in col_lower for k in ["ngay", "thoi gian", "date", "time"]):
            silver_col = "order_date" if "don" in tbl or "ban" in tbl else "transaction_date"
            silver_type = "DATE"
            trans_rule = "Parse to ISO YYYY-MM-DD (handle DD/MM/YYYY, ISO, Excel serial)"
            gold_view = "v_gold_sales_orders"
            gold_attr = "order_date (Temporal Dimension)"
        elif any(k in col_lower for k in ["thanh tien", "tong tien", "gia tri hang", "amount", "tong phieu"]):
            silver_col = "line_amount" if "chi_tiet" in tbl or "chitiet" in tbl or "dev_004" in tbl else "total_amount"
            silver_type = "INTEGER"
            trans_rule = "Remove thousand separators, parse 'k'/'tr' multipliers, CAST to INTEGER"
            gold_view = "v_gold_sales_order_items"
            gold_attr = "line_amount / gross_revenue (Metric)"
            if store_id == "dev_009" and "doi tac" in [c.lower() for c in cols]:
                notes = "Requires EXCLUDE WHERE [Đối tác] LIKE 'Tổng ngày%'"
        elif any(k in col_lower for k in ["don gia", "gia ban", "gia 1 dv", "gia"]):
            silver_col = "unit_price"
            silver_type = "INTEGER"
            trans_rule = "Strip currency formatting; CAST to INTEGER"
            gold_view = "v_gold_sales_order_items"
            gold_attr = "unit_price (Measure)"
        elif any(k in col_lower for k in ["so luong", "sl ban", "sl"]):
            silver_col = "quantity"
            silver_type = "REAL"
            trans_rule = "Extract numeric part; convert multi-unit if DanhSachQuyDoi exists"
            gold_view = "v_gold_sales_order_items"
            gold_attr = "quantity_sold (Metric)"
        elif any(k in col_lower for k in ["san pham", "hang hoa", "ten hang", "ten san pham", "hang ban", "mat hang"]):
            silver_col = "product_name"
            silver_type = "TEXT"
            trans_rule = "TRIM; Unicode NFC normalization"
            gold_view = "v_gold_sales_order_items"
            gold_attr = "product_name (Dimension)"
        elif any(k in col_lower for k in ["ma san pham", "ma hang", "ma hang hoa"]):
            silver_col = "product_id"
            silver_type = "TEXT"
            trans_rule = "TRIM; Uppercase"
            gold_view = "v_gold_sales_order_items"
            gold_attr = "product_id (Dimension FK)"
        elif any(k in col_lower for k in ["khach hang", "doi tac", "ten khach"]):
            silver_col = "customer_name"
            silver_type = "TEXT"
            trans_rule = "TRIM; Unicode NFC normalization; check for summary marker"
            gold_view = "v_gold_sales_orders"
            gold_attr = "customer_name (Dimension)"
            if store_id == "dev_009":
                notes = "Contains 540 summary markers 'Tổng ngày dd/mm'"
        elif any(k in col_lower for k in ["trang thai", "trang thai don", "trang thai xu ly"]):
            silver_col = "order_status"
            silver_type = "TEXT"
            trans_rule = "Normalize to: 'hoan_thanh', 'huy', 'tra_hang', 'dang_giao'"
            gold_view = "v_gold_sales_orders"
            gold_attr = "order_status (Filter Dimension)"
        elif any(k in col_lower for k in ["ton kho", "ton"]):
            silver_col = "stock_quantity"
            silver_type = "REAL"
            trans_rule = "Numeric parse; convert multi-unit"
            gold_view = "v_gold_inventory_balance"
            gold_attr = "ending_stock (Metric)"
        elif store_id == "dev_012" and "lam gi" in col_lower:
            silver_col = "service_task"
            silver_type = "TEXT"
            trans_rule = "Repair task classifier: 'Nhot' -> engine oil, 'ruot' -> tube replacement"
            gold_view = "v_gold_repair_tickets"
            gold_attr = "service_task (Domain Dimension)"
            notes = "Motorcycle repair domain specific"
        elif store_id == "dev_014" and any(k in col_lower for k in ["tra gop", "thu may cu", "so no", "no"]):
            silver_col = "installment_or_debt_amount"
            silver_type = "INTEGER"
            trans_rule = "Parse numeric; debt collection semantics"
            gold_view = "v_gold_phone_transactions"
            gold_attr = "trade_in_value / debt_balance (Metric)"
            notes = "Phone shop trade-in / installment specific"
        else:
            status = "UNMAPPED_REFERENCE"
            trans_rule = "Preserve in Bronze; passthrough to Silver metadata"
            notes = "Reference or auxiliary attribute not mapped to Gold core metrics"
            
        mapping_rows.append({
            "store_id": store_id,
            "source_table": tbl,
            "source_column": col,
            "bronze_column": f"raw_{col.lower().replace(' ', '_')}",
            "silver_table": f"sil_{tbl}",
            "silver_column": silver_col,
            "silver_data_type": silver_type,
            "gold_view": gold_view,
            "gold_attribute": gold_attr,
            "transformation_rule": trans_rule,
            "mapping_status": status,
            "notes": notes
        })

conn.close()

out_csv = REPO_ROOT / "reports" / "v2_0" / "phase_01a" / "SOURCE_TO_CANONICAL_MAPPING.csv"
fieldnames = [
    "store_id", "source_table", "source_column", "bronze_column",
    "silver_table", "silver_column", "silver_data_type",
    "gold_view", "gold_attribute", "transformation_rule", "mapping_status", "notes"
]

with open(out_csv, "w", encoding="utf-8-sig", newline="") as f:
    writer = csv.DictWriter(f, fieldnames=fieldnames)
    writer.writeheader()
    writer.writerows(mapping_rows)

print(f"Generated {out_csv} with {len(mapping_rows)} column mapping definitions.")
