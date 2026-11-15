import sys
import json
from pathlib import Path
from datetime import datetime

REPO_ROOT = Path(r"D:\Github\Zalo AI Challenge")
plan_path = REPO_ROOT / "reports" / "v2_0" / "final_execution" / "EXECUTION_PLAN_STATUS.json"

with open(plan_path, "r", encoding="utf-8") as f:
    plan = json.load(f)

for p in ["PHASE_C", "PHASE_D", "PHASE_E", "PHASE_F"]:
    plan["phases"][p]["status"] = "DONE"
    plan["phases"][p]["updated_at"] = datetime.now().isoformat()

with open(plan_path, "w", encoding="utf-8") as f:
    json.dump(plan, f, indent=2)

print("Phases C, D, E, F marked DONE.")
