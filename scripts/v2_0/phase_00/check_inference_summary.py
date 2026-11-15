import sys
import json
from pathlib import Path

sys.stdout.reconfigure(encoding='utf-8')
REPO_ROOT = Path(r"D:\Github\Zalo AI Challenge")

with open(REPO_ROOT / "reports" / "v2_0" / "phase_00" / "public_test_inference_profile.json", "r", encoding="utf-8") as f:
    data = json.load(f)

print(f"Total tables: {data['total_tables']}, Total rows: {data['total_rows']}")
tables_with_summary = [t for t in data["tables"] if t["summary_rows_detected"] > 0]
print(f"\nTables with summary rows detected ({len(tables_with_summary)}):")
for t in tables_with_summary:
    print(f"  {t['table_name']}: {t['summary_rows_detected']} summary rows (out of {t['row_count']} total rows)")

grains = {}
for t in data["tables"]:
    g = t["inferred_grain"]
    grains[g] = grains.get(g, 0) + 1
print(f"\nGrain distribution: {grains}")
