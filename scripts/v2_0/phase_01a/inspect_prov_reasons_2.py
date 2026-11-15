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
        status_counts = Counter()
        quarantine_reasons = Counter()
        for row in reader:
            status = row.get("eligibility_status")
            status_counts[status] += 1
            if "QUARANTINE" in status:
                quarantine_reasons[row.get("reason")] += 1
                
        print("Status counts:", dict(status_counts))
        print("\nQuarantine reasons (65 total):")
        for r, c in quarantine_reasons.most_common():
            print(f"  [{c}] {r}")
