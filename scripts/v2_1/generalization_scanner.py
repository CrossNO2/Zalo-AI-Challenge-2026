# -*- coding: utf-8 -*-
"""
DataMate V2.1-A: Generalization Audit Across All 44 Businesses
Systematically scans all businesses in train (biz_101 to biz_130)
and public_test (dev_001 to dev_014) for summary-row / aggregation patterns.
"""
import sys
import os
import csv
import sqlite3
import openpyxl
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")

REPO_ROOT = Path(r"D:\Github\Zalo AI Challenge")
TRAIN_DIR = REPO_ROOT / "train" / "train" / "data"
if not TRAIN_DIR.exists():
    TRAIN_DIR = REPO_ROOT / "train" / "data"
if not TRAIN_DIR.exists():
    # Try finding train data
    for p in REPO_ROOT.glob("**/biz_101"):
        TRAIN_DIR = p.parent
        break

TEST_DIR = REPO_ROOT / "public_test" / "public_test" / "data"

print(f"Train data dir: {TRAIN_DIR}")
print(f"Test data dir:  {TEST_DIR}")

# Find all 44 businesses
businesses = []
if TRAIN_DIR.exists():
    for p in sorted(TRAIN_DIR.iterdir()):
        if p.is_dir() and p.name.startswith("biz_"):
            businesses.append((p.name, p, "train"))

if TEST_DIR.exists():
    for p in sorted(TEST_DIR.iterdir()):
        if p.is_dir() and p.name.startswith("dev_"):
            businesses.append((p.name, p, "public_test"))

print(f"Found {len(businesses)} businesses to audit.")

audit_records = []

SUMMARY_KEYWORDS = ["cộng ngày", "tổng ngày", "tổng cộng", "cộng", "subtotal", "grand total", "total", "tổng"]

def audit_csv(biz_id, file_path, split):
    try:
        with open(file_path, "r", encoding="utf-8-sig", errors="ignore") as f:
            reader = csv.reader(f)
            headers = next(reader, None)
            if not headers:
                return
            
            row_count = 0
            summary_patterns_found = []
            
            for row_idx, row in enumerate(reader, start=2):
                row_count += 1
                row_text = " ".join(row).lower()
                for kw in ["cộng ngày", "tổng ngày", "tổng cộng", "tổng cộng:", "tổng:"]:
                    if kw in row_text:
                        summary_patterns_found.append((kw, row_idx, row[:3]))
                        break
                if len(summary_patterns_found) >= 5:
                    break
            
            if summary_patterns_found:
                status = "VERIFIED_PRESENT"
                pattern = f"Found {summary_patterns_found[0][0]} on row {summary_patterns_found[0][1]}"
                risk = "HIGH (Financial double counting)"
                handling = "Needs segregation into quarantine layer"
            else:
                status = "VERIFIED_ABSENT"
                pattern = "No daily/monthly summary rows detected in text columns"
                risk = "LOW"
                handling = "Standard transactional ingestion"
                
            audit_records.append({
                "business_id": biz_id,
                "split": split,
                "source_file": file_path.name,
                "file_type": "CSV",
                "row_count": row_count,
                "status": status,
                "pattern_detected": pattern,
                "risk": risk,
                "proposed_handling": handling
            })
    except Exception as e:
        audit_records.append({
            "business_id": biz_id,
            "split": split,
            "source_file": file_path.name,
            "file_type": "CSV",
            "row_count": -1,
            "status": "UNKNOWN",
            "pattern_detected": f"Read error: {e}",
            "risk": "MEDIUM",
            "proposed_handling": "Manual investigation"
        })

def audit_xlsx(biz_id, file_path, split):
    try:
        wb = openpyxl.load_workbook(file_path, data_only=True, read_only=True)
        for sname in wb.sheetnames:
            ws = wb[sname]
            row_count = 0
            summary_patterns_found = []
            
            for row_idx, row in enumerate(ws.iter_rows(values_only=True), start=1):
                row_count += 1
                row_str = " ".join([str(c) for c in row if c is not None]).lower()
                for kw in ["cộng ngày", "tổng ngày", "tổng cộng", "tổng:"]:
                    if kw in row_str:
                        summary_patterns_found.append((kw, row_idx))
                        break
                if len(summary_patterns_found) >= 5:
                    break
                    
            if summary_patterns_found:
                status = "VERIFIED_PRESENT"
                pattern = f"Found {summary_patterns_found[0][0]} in sheet '{sname}' row {summary_patterns_found[0][1]}"
                risk = "HIGH (Financial double counting)"
                handling = "Segregate summary rows by label and null product"
            else:
                status = "VERIFIED_ABSENT"
                pattern = f"No summary rows detected in sheet '{sname}'"
                risk = "LOW"
                handling = "Standard transactional ingestion"
                
            audit_records.append({
                "business_id": biz_id,
                "split": split,
                "source_file": f"{file_path.name}:{sname}",
                "file_type": "XLSX",
                "row_count": row_count,
                "status": status,
                "pattern_detected": pattern,
                "risk": risk,
                "proposed_handling": handling
            })
    except Exception as e:
        audit_records.append({
            "business_id": biz_id,
            "split": split,
            "source_file": file_path.name,
            "file_type": "XLSX",
            "row_count": -1,
            "status": "UNKNOWN",
            "pattern_detected": f"Read error: {e}",
            "risk": "MEDIUM",
            "proposed_handling": "Manual investigation"
        })

def audit_sqlite(biz_id, file_path, split):
    try:
        conn = sqlite3.connect(f"file:{file_path.as_posix()}?mode=ro", uri=True)
        cur = conn.cursor()
        cur.execute("SELECT name FROM sqlite_master WHERE type='table'")
        tables = [r[0] for r in cur.fetchall() if not r[0].startswith("sqlite_")]
        
        for tbl in tables:
            cur.execute(f"SELECT COUNT(*) FROM [{tbl}]")
            cnt = cur.fetchone()[0]
            
            # Check text columns
            cur.execute(f"PRAGMA table_info([{tbl}])")
            cols = [r[1] for r in cur.fetchall() if "CHAR" in r[2].upper() or "TEXT" in r[2].upper()]
            
            summary_found = False
            detected_pattern = ""
            
            for c in cols:
                cur.execute(f"SELECT [{c}] FROM [{tbl}] WHERE [{c}] LIKE '%tổng ngày%' OR [{c}] LIKE '%cộng ngày%' OR [{c}] LIKE '%tổng cộng%' LIMIT 1")
                row = cur.fetchone()
                if row:
                    summary_found = True
                    detected_pattern = f"Found '{row[0]}' in column [{c}]"
                    break
                    
            if summary_found:
                status = "VERIFIED_PRESENT"
                risk = "HIGH (Financial double counting)"
                handling = "Segregate into quarantine_records"
            else:
                status = "VERIFIED_ABSENT"
                risk = "LOW"
                handling = "Standard transactional ingestion"
                detected_pattern = f"Zero summary rows in table [{tbl}] ({cnt:,} rows)"
                
            audit_records.append({
                "business_id": biz_id,
                "split": split,
                "source_file": f"{file_path.name}:{tbl}",
                "file_type": "SQLITE",
                "row_count": cnt,
                "status": status,
                "pattern_detected": detected_pattern,
                "risk": risk,
                "proposed_handling": handling
            })
        conn.close()
    except Exception as e:
        audit_records.append({
            "business_id": biz_id,
            "split": split,
            "source_file": file_path.name,
            "file_type": "SQLITE",
            "row_count": -1,
            "status": "UNKNOWN",
            "pattern_detected": f"DB error: {e}",
            "risk": "MEDIUM",
            "proposed_handling": "Manual investigation"
        })

for b_id, b_path, split in businesses:
    for f in b_path.glob("*"):
        if f.is_file():
            ext = f.suffix.lower()
            if ext == ".csv":
                audit_csv(b_id, f, split)
            elif ext in (".xlsx", ".xls"):
                audit_xlsx(b_id, f, split)
            elif ext in (".sqlite", ".db"):
                audit_sqlite(b_id, f, split)

# Write CSV report
out_csv = REPO_ROOT / "reports" / "v2_1" / "ALL_BUSINESSES_SUMMARY_PATTERN_AUDIT.csv"
with open(out_csv, "w", newline="", encoding="utf-8-sig") as f:
    writer = csv.DictWriter(f, fieldnames=[
        "business_id", "split", "source_file", "file_type", "row_count",
        "status", "pattern_detected", "risk", "proposed_handling"
    ])
    writer.writeheader()
    writer.writerows(audit_records)

print(f"\nAudit completed across all {len(businesses)} businesses.")
print(f"Total source tables/files audited: {len(audit_records)}")
present_count = sum(1 for r in audit_records if r["status"] == "VERIFIED_PRESENT")
absent_count = sum(1 for r in audit_records if r["status"] == "VERIFIED_ABSENT")
unknown_count = sum(1 for r in audit_records if r["status"] == "UNKNOWN")
print(f"Summary: VERIFIED_PRESENT = {present_count}, VERIFIED_ABSENT = {absent_count}, UNKNOWN = {unknown_count}")
print(f"Saved: {out_csv}")
