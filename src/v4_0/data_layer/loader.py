# ==============================================================================
# CANONICAL DATA LAYER: STORE DATA LOADER
# Package: src.v4_0.data_layer.loader
# ==============================================================================
import os
import json
import sqlite3
import pandas as pd
from typing import Optional, Dict, Any
from src.v4_0.data_layer.parsers import clean_money, parse_iso_date

ROOT_DIR = r"D:\Github\Zalo AI Challenge"
CONTRACTS_DIR = os.path.join(ROOT_DIR, "data", "v4_0", "store_contracts")

class DataLoader:
    _cached_dfs: Dict[str, pd.DataFrame] = {}
    _contracts: Dict[str, Dict[str, Any]] = {}

    @classmethod
    def load_contract(cls, store_id: str) -> Optional[Dict[str, Any]]:
        if store_id in cls._contracts:
            return cls._contracts[store_id]
        cpath = os.path.join(CONTRACTS_DIR, f"{store_id}.json")
        if os.path.exists(cpath):
            with open(cpath, "r", encoding="utf-8") as f:
                contract = json.load(f)
                cls._contracts[store_id] = contract
                return contract
        return None

    @classmethod
    def get_store_dataframe(cls, store_id: str) -> Optional[pd.DataFrame]:
        if store_id in cls._cached_dfs:
            return cls._cached_dfs[store_id]

        contract = cls.load_contract(store_id)
        if not contract or not contract.get("file"):
            return None

        # Resolve path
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
        
        # Load raw
        if src_type == "csv":
            df = pd.read_csv(file_path, low_memory=False)
        elif src_type == "sqlite":
            conn = sqlite3.connect(f"file:{file_path}?mode=ro", uri=True)
            tbl = contract.get("table", "don_hang")
            df = pd.read_sql_query(f"SELECT * FROM [{tbl}]", conn)
            conn.close()
        else:
            return None

        # 0. Deduplicate exact identical raw export rows
        df = df.drop_duplicates().copy()

        # 1. Apply exclude summary rule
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

        # 3. Canonical columns
        date_col = contract.get("date_col")
        rev_col = contract.get("revenue_col")
        id_col = contract.get("order_id_col")

        if date_col and date_col in df.columns:
            df["_c_date"] = df[date_col].apply(parse_iso_date)
        else:
            df["_c_date"] = None

        if rev_col and rev_col in df.columns:
            df["_c_money"] = df[rev_col].apply(clean_money)
        else:
            df["_c_money"] = 0.0

        if id_col and id_col in df.columns:
            df["_c_id"] = df[id_col].astype(str)
        else:
            df["_c_id"] = df.index.astype(str)

        cls._cached_dfs[store_id] = df
        return df

    @classmethod
    def clear_cache(cls):
        cls._cached_dfs.clear()
