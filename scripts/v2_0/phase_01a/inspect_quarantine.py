import sys
import json
import csv
from pathlib import Path
from collections import Counter

sys.stdout.reconfigure(encoding='utf-8')
REPO_ROOT = Path(r"D:\Github\Zalo AI Challenge")

quarantine_path = REPO_ROOT / "data" / "ml" / "processed" / "v1" / "quarantine.jsonl"
repair_path = REPO_ROOT / "data" / "ml" / "processed" / "v1" / "repair_log.csv"

quarantine_reasons = Counter()
if quarantine_path.exists():
    with open(quarantine_path, "r", encoding="utf-8") as f:
        for line in f:
            if line.strip():
                obj = json.loads(line)
                reason = obj.get("quarantine_reason") or obj.get("validation_error") or "Unknown"
                quarantine_reasons[reason] += 1
                
print("=== QUARANTINE REASONS (65 samples) ===")
for r, c in quarantine_reasons.most_common():
    print(f"  [{c}] {r}")

if repair_path.exists():
    print("\n=== REPAIR LOG (8 samples) ===")
    with open(repair_path, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            print(f"  {row.get('sample_id')}: {row.get('repair_action') or row.get('description')}")
