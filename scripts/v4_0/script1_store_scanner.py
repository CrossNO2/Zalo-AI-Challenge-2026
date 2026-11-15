# ==============================================================================
# SCRIPT 1: STORE METRIC SCANNER & ACCOUNTING INVARIANT CHECKER
# Project: DataMate V4.0 — End-to-End Maximum Coverage Pipeline
# ==============================================================================
import os
import sys
import glob
import re
import csv
import json
import sqlite3
import pandas as pd

sys.stdout.reconfigure(encoding="utf-8")

ROOT_DIR = r"D:\Github\Zalo AI Challenge"
if not os.path.exists(ROOT_DIR):
    ROOT_DIR = os.getcwd()

TRAIN_DATA_DIR = os.path.join(ROOT_DIR, "train", "train", "data")
PUBLIC_DATA_DIR = os.path.join(ROOT_DIR, "data", "public_test", "data")
if not os.path.exists(PUBLIC_DATA_DIR):
    PUBLIC_DATA_DIR = os.path.join(ROOT_DIR, "public_test", "public_test", "data")

def clean_money_val(val):
    if pd.isna(val) or val is None:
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

def scan_store(store_id, store_path):
    print(f"\n{'='*70}")
    print(f"STORE: {store_id} | Path: {store_path}")
    print(f"{'='*70}")
    
    files = os.listdir(store_path)
    csv_files = [f for f in files if f.endswith('.csv')]
    xlsx_files = [f for f in files if f.endswith('.xlsx')]
    sqlite_files = [f for f in files if f.endswith(('.sqlite', '.db'))]
    
    print(f"Files found: CSV={len(csv_files)}, XLSX={len(xlsx_files)}, SQLITE={len(sqlite_files)}")
    
    status_keywords = ['trạng thái', 'tinh trang', 'tinhtrang', 'tiến độ', 'tiendo', 'xử lý', 'xuly', 'tt đơn', 'status']
    money_keywords = ['tiền', 'tien', 'doanh thu', 'gia tri', 'giá trị', 'thanh toan', 'cộng', 'amount', 'khách trả', 'phải trả']
    
    # 1. Process SQLite files
    for sf in sqlite_files:
        p = os.path.join(store_path, sf)
        print(f"\n--- SQLite: {sf} ---")
        try:
            conn = sqlite3.connect(f"file:{p}?mode=ro", uri=True)
            cur = conn.cursor()
            tables = [r[0] for r in cur.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall()]
            print(f"Tables: {tables}")
            for t in tables:
                cols = [c[1] for c in cur.execute(f"PRAGMA table_info({t})").fetchall()]
                print(f"  Table '{t}' Columns: {cols}")
                # check status cols
                for c in cols:
                    if any(k in c.lower() for k in status_keywords):
                        distinct_vals = [r[0] for r in cur.execute(f"SELECT DISTINCT [{c}] FROM [{t}] WHERE [{c}] IS NOT NULL LIMIT 15").fetchall()]
                        print(f"    -> Status Column [{c}] Unique Values: {distinct_vals}")
            conn.close()
        except Exception as e:
            print(f"  Error reading SQLite {sf}: {e}")

    # 2. Process CSV files
    for cf in csv_files:
        p = os.path.join(store_path, cf)
        print(f"\n--- CSV: {cf} ---")
        try:
            df = pd.read_csv(p, nrows=5000, low_memory=False)
            cols = list(df.columns)
            print(f"Columns ({len(cols)}): {cols[:15]}")
            
            # Detect status columns and print unique values
            for c in cols:
                if any(k in c.lower() for k in status_keywords):
                    unique_vals = list(df[c].dropna().unique()[:15])
                    print(f"  -> Status Column [{c}] Unique Values ({len(df[c].unique())} total): {unique_vals}")
            
            # Detect candidate money columns
            money_cols = [c for c in cols if any(k in c.lower() for k in money_keywords)]
            if money_cols:
                print(f"  -> Candidate Money Columns: {money_cols}")
                for mc in money_cols[:5]:
                    sample_nums = df[mc].dropna().apply(clean_money_val)
                    if sample_nums.sum() > 0:
                        print(f"     * Col [{mc}]: Sample Sum={sample_nums.sum():,.0f} | Non-zero={len(sample_nums[sample_nums > 0])}")
        except Exception as e:
            print(f"  Error reading CSV {cf}: {e}")

    # 3. Process XLSX files (sample sheets)
    for xf in xlsx_files[:2]:
        p = os.path.join(store_path, xf)
        print(f"\n--- Excel: {xf} ---")
        try:
            xl = pd.ExcelFile(p)
            print(f"Sheet names ({len(xl.sheet_names)}): {xl.sheet_names[:10]}")
            sample_df = pd.read_excel(p, sheet_name=0, nrows=100)
            print(f"  Sheet '{xl.sheet_names[0]}' Columns: {list(sample_df.columns)[:10]}")
        except Exception as e:
            print(f"  Error reading Excel {xf}: {e}")

def main():
    print("=" * 80)
    print("DATAMATE V4.0 — STORE METRIC SCANNER & ACCOUNTING INVARIANT CHECKER")
    print(f"TRAIN DIR: {TRAIN_DATA_DIR}")
    print(f"PUBLIC DIR: {PUBLIC_DATA_DIR}")
    print("=" * 80)
    
    all_stores = []
    if os.path.exists(PUBLIC_DATA_DIR):
        for d in sorted(os.listdir(PUBLIC_DATA_DIR)):
            sp = os.path.join(PUBLIC_DATA_DIR, d)
            if os.path.isdir(sp):
                all_stores.append((d, sp, "PUBLIC"))
                
    if os.path.exists(TRAIN_DATA_DIR):
        for d in sorted(os.listdir(TRAIN_DATA_DIR)):
            sp = os.path.join(TRAIN_DATA_DIR, d)
            if os.path.isdir(sp):
                all_stores.append((d, sp, "TRAIN"))
                
    print(f"Total stores registered for scanning: {len(all_stores)}")
    
    for s_id, s_path, s_type in all_stores:
        scan_store(f"[{s_type}] {s_id}", s_path)

if __name__ == "__main__":
    main()
