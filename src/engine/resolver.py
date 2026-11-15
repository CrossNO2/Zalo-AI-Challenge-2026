# -*- coding: utf-8 -*-
"""
Database resolver for DataMate Semantic Engine.
Maps business_id to an active SQLite connection or database file path.
Supports pos.sqlite and dynamic in-memory caching for CSV-based shops.
"""
import os
import sqlite3
import pandas as pd
from typing import Optional, Dict

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

class DBResolver:
    def __init__(self, repo_root: Optional[str] = None):
        self.repo_root = repo_root or REPO_ROOT
        self._cache: Dict[str, sqlite3.Connection] = {}

    def get_db_path(self, business_id: str) -> Optional[str]:
        candidates = [
            os.path.join(self.repo_root, "train", "train", "data", business_id, "pos.sqlite"),
            os.path.join(self.repo_root, "data", "public_test", "data", business_id, "pos.sqlite"),
            os.path.join(self.repo_root, "public_test", "public_test", "data", business_id, "pos.sqlite")
        ]
        for path in candidates:
            if os.path.exists(path) and os.path.getsize(path) > 0:
                return path
        return None

    def get_connection(self, business_id: str, db_path: Optional[str] = None) -> sqlite3.Connection:
        if business_id in self._cache:
            return self._cache[business_id]

        target_path = db_path or self.get_db_path(business_id)
        if target_path and os.path.exists(target_path) and os.path.getsize(target_path) > 0:
            conn = sqlite3.connect(target_path)
            conn.row_factory = sqlite3.Row
            return conn

        # Fallback: In-memory SQLite loaded from CSV/Excel in business directory
        biz_dir = os.path.join(self.repo_root, "train", "train", "data", business_id)
        if not os.path.exists(biz_dir):
            biz_dir = os.path.join(self.repo_root, "data", "public_test", "data", business_id)

        mem_conn = sqlite3.connect(":memory:")
        mem_conn.row_factory = sqlite3.Row

        if os.path.exists(biz_dir):
            for fname in os.listdir(biz_dir):
                fpath = os.path.join(biz_dir, fname)
                if fname.endswith(".csv"):
                    tname = os.path.splitext(fname)[0].lower()
                    try:
                        df = pd.read_csv(fpath)
                        df.to_sql(tname, mem_conn, index=False, if_exists="replace")
                    except Exception:
                        pass

        self._cache[business_id] = mem_conn
        return mem_conn
