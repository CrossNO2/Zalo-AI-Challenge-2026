import sys
import json
import pandas as pd
from datetime import datetime, timedelta

sys.stdout.reconfigure(encoding="utf-8")

# Let's inspect all 60 dev_007 questions in full detail
with open("scripts/d7_questions.json", "r", encoding="utf-8") as f:
    d7_q = json.load(f)

print("=== ALL DEV_007 QUESTIONS ===")
for i, q in enumerate(d7_q):
    print(f"{i+1:2d}. [{q['id']}] (as_of: {q['as_of_date']}): {q['question']}")

