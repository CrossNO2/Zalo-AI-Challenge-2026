import sys
import csv
from pathlib import Path

sys.stdout.reconfigure(encoding='utf-8')
REPO_ROOT = Path(r"D:\Github\Zalo AI Challenge")

p = REPO_ROOT / "data" / "ml" / "processed" / "v1" / "sample_provenance.csv"
if p.exists():
    with open(p, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        print("Columns:", reader.fieldnames)
        first_row = next(reader)
        print("First row:", first_row)
