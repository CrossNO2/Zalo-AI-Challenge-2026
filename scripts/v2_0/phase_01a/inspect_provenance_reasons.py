import sys
import csv
from pathlib import Path
from collections import Counter

sys.stdout.reconfigure(encoding='utf-8')
REPO_ROOT = Path(r"D:\Github\Zalo AI Challenge")

p = REPO_ROOT / "data" / "ml" / "processed" / "v1" / "sample_provenance.csv"
if p.exists():
    with open(p, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        reasons = Counter()
        for row in reader:
            if row.get("status") == "quarantined":
                reasons[row.get("reason") or row.get("quarantine_reason") or "quarantined"] += 1
        print("Quarantine reasons in provenance:")
        for r, c in reasons.most_common():
            print(f"  [{c}] {r}")
