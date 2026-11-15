import sys
import json
import pandas as pd
sys.stdout.reconfigure(encoding="utf-8")

with open("scripts/d14_questions.json", "r", encoding="utf-8") as f:
    d14_q = json.load(f)

for q in d14_q:
    print(f"{q['id']} | as_of: {q['as_of_date']} | {q['question']}")
