import sys
import os
import re
import json
import sqlite3
import unicodedata
from pathlib import Path
from collections import Counter
import pandas as pd
import numpy as np

sys.stdout.reconfigure(encoding='utf-8')
REPO_ROOT = Path(r"D:\Github\Zalo AI Challenge")

def remove_accents(input_str):
    if not input_str:
        return ""
    nfkd_form = unicodedata.normalize('NFKD', str(input_str))
    return "".join([c for c in nfkd_form if not unicodedata.combining(c)]).lower()

HEADER_KEYWORDS = [
    "ma don hang", "ma don", "ma hang", "ma hang hoa", "ma san pham", "ma phieu",
    "ngay dat hang", "ngay ban", "ngay", "ngay nhap", "ngay lap", "thoi gian",
    "ten khach hang", "ten san pham", "ten hang", "ten hang hoa", "khach hang", "doi tac",
    "so luong", "don gia", "gia ban", "gia san pham", "thanh tien", "tong tien",
    "trang thai", "trang thai don", "don vi tinh", "dvt", "ghi chu", "ghi tat",
    "loai", "sdt", "dien thoai", "imei", "barcode", "nhom hang", "ton kho",
    "nha cung cap", "nhan vien", "dia chi", "bao hanh", "phieu"
]

SUMMARY_KEYWORDS = [
    "tong ngay", "cong ngay", "tong cong", "cong tong", "tong doanh thu",
    "tong tien", "tong so", "tong luot", "tong cong no", "tong gia tri"
]

def detect_excel_header(excel_path, sheet_name, scan_rows=30):
    try:
        raw = pd.read_excel(excel_path, sheet_name=sheet_name, header=None, nrows=scan_rows, dtype=object)
    except Exception:
        return 0
    best_row = 0
    best_score = -1
    for i, row in raw.iterrows():
        vals = [remove_accents(str(x).strip()) for x in row if pd.notna(x) and str(x).strip() != ""]
        if not vals:
            continue
        kw_count = sum(any(kw == v or kw in v for kw in HEADER_KEYWORDS) for v in vals)
        unique_cnt = len(set(vals))
        non_empty = len(vals)
        score = kw_count * 15 + unique_cnt * 2 + non_empty
        if kw_count >= 1 and score > best_score:
            best_score = score
            best_row = i
    return best_row

def analyze_dataframe(df, source_name):
    total_rows = len(df)
    total_cols = len(df.columns)
    
    # Check exact duplicates
    dup_rows = int(df.duplicated().sum()) if total_rows > 0 else 0
    
    col_profiles = {}
    date_formats_found = Counter()
    summary_rows_found = []
    blank_continuation_cols = []
    
    # Check summary rows
    for idx, row in df.iterrows():
        row_str = " ".join([remove_accents(str(v).strip()) for v in row if pd.notna(v)])
        if any(kw in row_str for kw in SUMMARY_KEYWORDS):
            summary_rows_found.append(int(idx))
            
    for col in df.columns:
        col_str = str(col)
        norm_col = remove_accents(col_str)
        series = df[col]
        non_null_series = series.dropna()
        null_count = int(series.isna().sum())
        non_null_count = len(non_null_series)
        distinct_count = int(series.nunique(dropna=True))
        
        # Check blank continuation pattern
        if null_count > 0 and null_count < total_rows:
            # Check if nulls occur after non-nulls (forward-fill pattern)
            first_valid = series.first_valid_index()
            if first_valid is not None and first_valid == 0:
                # Potential grouped header
                if any(k in norm_col for k in ["ma don", "ngay", "khach", "doi tac", "trang thai"]):
                    blank_continuation_cols.append(col_str)
                    
        # Check type and sample
        sample_vals = [str(x) for x in non_null_series.iloc[:5]] if non_null_count > 0 else []
        
        # Check numeric
        is_num = False
        min_val = None
        max_val = None
        try:
            # Clean currency formatting
            cleaned_num = non_null_series.astype(str).str.replace(r"[^\d\.\-]", "", regex=True)
            numeric_conv = pd.to_numeric(cleaned_num, errors="coerce").dropna()
            if len(numeric_conv) > 0.8 * non_null_count and non_null_count > 0:
                is_num = True
                min_val = float(numeric_conv.min())
                max_val = float(numeric_conv.max())
        except Exception:
            pass
            
        # Check date
        is_date = False
        min_date = None
        max_date = None
        if any(k in norm_col for k in ["ngay", "thoi gian", "date", "time"]):
            is_date = True
            # Inspect string formats
            for v in non_null_series.iloc[:100]:
                v_str = str(v).strip()
                if re.match(r"^\d{4}-\d{2}-\d{2}", v_str):
                    date_formats_found["YYYY-MM-DD"] += 1
                elif re.match(r"^\d{1,2}/\d{1,2}/\d{4}", v_str):
                    date_formats_found["DD/MM/YYYY"] += 1
                elif re.match(r"^\d{1,2}-\d{1,2}-\d{4}", v_str):
                    date_formats_found["DD-MM-YYYY"] += 1
                elif isinstance(v, (int, float)) or (v_str.isdigit() and len(v_str) == 5):
                    date_formats_found["Excel_Serial"] += 1
                    
        col_profiles[col_str] = {
            "null_count": null_count,
            "null_pct": round(null_count / total_rows * 100, 2) if total_rows > 0 else 0,
            "distinct_count": distinct_count,
            "is_numeric": is_num,
            "numeric_min": min_val,
            "numeric_max": max_val,
            "is_date": is_date,
            "sample_values": sample_vals[:3]
        }
        
    # Candidate PK
    candidate_pks = [c for c, p in col_profiles.items() if p["distinct_count"] == total_rows and p["null_count"] == 0]
    
    # Infer Grain
    cols_norm = [remove_accents(c) for c in df.columns]
    has_item = any("san pham" in c or "hang hoa" in c or "mat hang" in c or "ten hang" in c for c in cols_norm)
    has_order = any("ma don" in c or "ma hoa don" in c or "so hoa don" in c for c in cols_norm)
    has_nhap = any("nhap" in c for c in cols_norm)
    has_ton = any("ton" in c for c in cols_norm)
    has_khach = any("khach hang" in c or "ma khach" in c for c in cols_norm)
    
    if has_ton:
        grain = "Inventory Snapshot / Balance Record"
    elif has_nhap and has_item:
        grain = "Purchase Order Line Item"
    elif has_nhap:
        grain = "Purchase Order Header / Batch"
    elif has_order and has_item:
        grain = "Sales Order Line Item"
    elif has_order:
        grain = "Sales Order Header"
    elif has_khach and total_rows < 5000:
        grain = "Customer Master Record"
    else:
        grain = "Transaction / Reference Entity"
        
    return {
        "source": source_name,
        "total_rows": total_rows,
        "total_cols": total_cols,
        "columns": list(df.columns),
        "duplicate_rows": dup_rows,
        "summary_rows_count": len(summary_rows_found),
        "summary_rows_indices": summary_rows_found[:10],
        "blank_continuation_cols": blank_continuation_cols,
        "date_formats": dict(date_formats_found),
        "candidate_pks": candidate_pks,
        "inferred_grain": grain,
        "column_profiles": col_profiles
    }

print("Profile function compiled successfully.")
