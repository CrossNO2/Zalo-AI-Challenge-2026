# ==============================================================================
# SCRIPT 2: ROBUST METRIC ENGINE (Contract-Driven Execution)
# Project: DataMate V4.0 — Strict Store Contracts & Honest Backtesting
# ==============================================================================
import os
import sys
import re
import csv
import json
import sqlite3
import pandas as pd
from typing import Optional, Dict, Any, List

sys.stdout.reconfigure(encoding="utf-8")

ROOT_DIR = r"D:\Github\Zalo AI Challenge"
if not os.path.exists(ROOT_DIR):
    ROOT_DIR = os.getcwd()

# ==============================================================================
# 1. VALIDATED CONTRACTS REGISTRY (MOCK / HARDENED DEFINITIONS)
# ==============================================================================
VALIDATED_CONTRACTS = {
    # dev_009: Retail CSV with embedded daily summaries and whole-order settlement
    "dev_009": {
        "source_type": "csv",
        "file": "danh_sach_hoa_don.csv",
        "date_col": "Ngày tháng",
        "date_format": "%Y-%m-%d",  # Supports both YYYY-MM-DD and DD/MM/YYYY
        "order_id_col": "Mã hóa đơn",
        "revenue_col": "TongTien",  # Proven portal benchmark settlement revenue
        "status_col": "Trạng thái đơn",
        "cancel_status": ["hủy đơn", "da huy", "huy don", "trả hàng", "tra hang"],
        "exclude_summary_rule": {
            "col": "Đối tác",
            "prefix": "Tổng ngày"
        }
    },
    
    # dev_006: Pharmacy SQLite database with completed/cancelled status
    "dev_006": {
        "source_type": "sqlite",
        "file": "pos.sqlite",
        "table": "don_hang",
        "date_col": "ThoiGianLap",
        "date_format": "%Y-%m-%d",
        "order_id_col": "MaHoaDon",
        "revenue_col": "TongThanhToan",  # Proven actual settlement amount
        "status_col": "TinhTrang",
        "cancel_status": ["cancelled"],
        "exclude_summary_rule": None
    }
}

# Optional external contract override
CONTRACT_OVERRIDE_PATH = os.path.join(ROOT_DIR, "store_contracts.json")
if os.path.exists(CONTRACT_OVERRIDE_PATH):
    try:
        with open(CONTRACT_OVERRIDE_PATH, "r", encoding="utf-8") as f:
            ext_contracts = json.load(f)
            VALIDATED_CONTRACTS.update(ext_contracts)
    except Exception as e:
        print(f"Warning: could not load store_contracts.json: {e}")

# ==============================================================================
# 2. UTILITY PARSERS
# ==============================================================================
def clean_money(val: Any) -> float:
    if val is None or pd.isna(val):
        return 0.0
    s = str(val).strip().lower().replace("đ", "").replace("d", "").strip()
    if 'tr' in s:
        m = re.match(r"^(\d+(?:[.,]\d+)?)\s*tr\s*(\d+)?$", s)
        if m:
            tr = float(m.group(1).replace(",", "."))
            rest = float(m.group(2)) if m.group(2) else 0.0
            return tr * 1000000.0 + rest * 1000.0
    if 'k' in s:
        return float(s.replace("k", "").strip().replace(",", ".")) * 1000.0
    s = s.replace(".", "").replace(",", "").replace(" ", "").strip()
    try:
        return float(s)
    except:
        return 0.0

def parse_iso_date(val: Any) -> Optional[str]:
    if val is None or pd.isna(val):
        return None
    s = str(val).strip()
    if re.match(r"^\d{4}-\d{2}-\d{2}", s):
        return s[:10]
    m = re.match(r"^(\d{1,2})/(\d{1,2})/(\d{4})", s)
    if m:
        return f"{int(m.group(3)):04d}-{int(m.group(2)):02d}-{int(m.group(1)):02d}"
    m2 = re.match(r"^(\d{1,2})\s*thg\s*(\d{1,2})\s*(\d{4})", s, re.IGNORECASE)
    if m2:
        return f"{int(m2.group(3)):04d}-{int(m2.group(2)):02d}-{int(m2.group(1)):02d}"
    return None

# ==============================================================================
# 3. METRIC ENGINE EXECUTOR
# ==============================================================================
class MetricEngineContract:
    _cached_dfs: Dict[str, pd.DataFrame] = {}

    @classmethod
    def get_contract(cls, store_id: str) -> Optional[Dict[str, Any]]:
        return VALIDATED_CONTRACTS.get(store_id)

    @classmethod
    def load_store_dataframe(cls, store_id: str) -> Optional[pd.DataFrame]:
        if store_id in cls._cached_dfs:
            return cls._cached_dfs[store_id]

        contract = cls.get_contract(store_id)
        if not contract:
            return None

        # Resolve path across train and public directories
        candidate_paths = [
            os.path.join(ROOT_DIR, "train", "train", "data", store_id, contract["file"]),
            os.path.join(ROOT_DIR, "data", "public_test", "data", store_id, contract["file"]),
            os.path.join(ROOT_DIR, "public_test", "public_test", "data", store_id, contract["file"])
        ]
        
        file_path = None
        for p in candidate_paths:
            if os.path.exists(p):
                file_path = p
                break

        if not file_path:
            return None

        src_type = contract.get("source_type", "csv")
        
        # Load data
        if src_type == "csv":
            df = pd.read_csv(file_path, low_memory=False)
        elif src_type == "sqlite":
            conn = sqlite3.connect(f"file:{file_path}?mode=ro", uri=True)
            tbl = contract["table"]
            df = pd.read_sql_query(f"SELECT * FROM [{tbl}]", conn)
            conn.close()
        else:
            return None

        # 1. Apply exclude summary rule (if configured)
        ex_rule = contract.get("exclude_summary_rule")
        if ex_rule and ex_rule.get("col") and ex_rule.get("prefix"):
            ex_col = ex_rule["col"]
            ex_pfx = str(ex_rule["prefix"]).lower()
            if ex_col in df.columns:
                df = df[~df[ex_col].astype(str).str.lower().str.startswith(ex_pfx)].copy()

        # 2. Filter out cancel statuses
        status_col = contract.get("status_col")
        cancel_statuses = [str(x).lower() for x in contract.get("cancel_status", [])]
        if status_col and status_col in df.columns and cancel_statuses:
            df = df[~df[status_col].astype(str).str.lower().isin(cancel_statuses)].copy()

        # 3. Standardize clean date and money columns
        date_col = contract["date_col"]
        rev_col = contract["revenue_col"]
        id_col = contract["order_id_col"]

        df["_c_date"] = df[date_col].apply(parse_iso_date)
        df["_c_money"] = df[rev_col].apply(clean_money)
        df["_c_id"] = df[id_col].astype(str)

        cls._cached_dfs[store_id] = df
        return df

    # TEMPLATE 1: REVENUE BY DATE RANGE
    @classmethod
    def get_revenue(cls, store_id: str, start_date: str, end_date: str, as_of_date: Optional[str] = None) -> Optional[int]:
        df = cls.load_store_dataframe(store_id)
        if df is None:
            return None

        # Strict temporal clamping
        effective_end = min(end_date, as_of_date) if as_of_date else end_date
        mask = (df["_c_date"] >= start_date) & (df["_c_date"] <= effective_end)
        total = df[mask]["_c_money"].sum()
        return int(round(total))

    # TEMPLATE 2: ORDER COUNT BY DATE RANGE
    @classmethod
    def get_order_count(cls, store_id: str, start_date: str, end_date: str, as_of_date: Optional[str] = None) -> Optional[int]:
        df = cls.load_store_dataframe(store_id)
        if df is None:
            return None

        effective_end = min(end_date, as_of_date) if as_of_date else end_date
        mask = (df["_c_date"] >= start_date) & (df["_c_date"] <= effective_end)
        cnt = df[mask]["_c_id"].nunique()
        return int(cnt)

    # TEMPLATE 3: PEAK REVENUE DATE
    @classmethod
    def get_top_metric_date(cls, store_id: str, start_date: str, end_date: str, as_of_date: Optional[str] = None) -> Optional[str]:
        df = cls.load_store_dataframe(store_id)
        if df is None:
            return None

        effective_end = min(end_date, as_of_date) if as_of_date else end_date
        mask = (df["_c_date"] >= start_date) & (df["_c_date"] <= effective_end)
        sub = df[mask]
        if sub.empty:
            return ""

        daily_series = sub.groupby("_c_date")["_c_money"].sum()
        if daily_series.empty:
            return ""

        # Sort descending by rev, tie-break by date asc
        sorted_dates = sorted(daily_series.items(), key=lambda x: (-x[1], x[0]))
        return sorted_dates[0][0]

# Simple CLI test
if __name__ == "__main__":
    print("Testing Contract Engine on dev_009 (2025-02-01 to 2025-02-28)...")
    rev = MetricEngineContract.get_revenue("dev_009", "2025-02-01", "2025-02-28", "2026-06-24")
    print(f"  dev_009 Feb 2025 Revenue: {rev:,} VND (Expected: 611,276,000)")

    print("Testing Contract Engine on dev_006 (2025-11-01 to 2025-11-30)...")
    rev6 = MetricEngineContract.get_revenue("dev_006", "2025-11-01", "2025-11-30", "2026-08-08")
    print(f"  dev_006 Nov 2025 Revenue: {rev6:,} VND (Expected: 276,585,400)")
