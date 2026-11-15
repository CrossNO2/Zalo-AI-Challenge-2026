import sys
import os
import re
import json
import sqlite3
import unicodedata
from pathlib import Path
from collections import Counter
import pandas as pd

sys.stdout.reconfigure(encoding='utf-8')
REPO_ROOT = Path(r"D:\Github\Zalo AI Challenge")

def remove_accents(input_str):
    if not input_str:
        return ""
    nfkd_form = unicodedata.normalize('NFKD', str(input_str))
    return "".join([c for c in nfkd_form if not unicodedata.combining(c)]).lower()

def profile_store_public_test(store_id):
    store_dir = REPO_ROOT / "public_test" / "public_test" / "data" / store_id
    files = list(store_dir.glob("*"))
    
    profile = {
        "store_id": store_id,
        "files_count": len(files),
        "files": [],
        "total_records": 0,
        "has_summary_rows": False,
        "summary_rows_detail": [],
        "has_blank_continuation": False,
        "blank_continuation_detail": [],
        "has_k_multiplier": False,
        "currency_formats": Counter(),
        "date_formats": Counter(),
        "status_values": Counter(),
        "anomalies": []
    }
    
    for f in files:
        if f.name == "README.md":
            continue
        f_entry = {
            "name": f.name,
            "size": f.stat().st_size,
            "ext": f.suffix.lower()
        }
        profile["files"].append(f_entry)
        
    return profile

print("Profiler initialized.")
