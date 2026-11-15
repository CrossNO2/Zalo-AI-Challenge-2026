import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")

for store in ["dev_012", "dev_014"]:
    p = Path(f"public_test/public_test/data/{store}")
    print(f"\n=== STORE: {store} ===")
    if not p.exists():
        print(f"Directory not found: {p}")
        continue
    for f in p.iterdir():
        print(f"  {f.name} ({f.stat().st_size:,} bytes)")

