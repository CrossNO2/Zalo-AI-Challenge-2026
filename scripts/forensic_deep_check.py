import os
import sys
import json
import pandas as pd

sys.stdout.reconfigure(encoding="utf-8")

df = pd.read_csv("reports/v2_6/ANSWER_BY_ANSWER_AUDIT.csv")

with open("public_test/public_test/questions.jsonl", "r", encoding="utf-8") as f:
    pub_q = {json.loads(line)["id"]: json.loads(line) for line in f}

df["business_id"] = df["question_id"].apply(lambda q: pub_q.get(q, {}).get("business_id"))
df["question_text"] = df["question_id"].apply(lambda q: pub_q.get(q, {}).get("question"))
df["as_of_date"] = df["question_id"].apply(lambda q: pub_q.get(q, {}).get("as_of_date"))

print("=== 1. AUDIT OF ALL 10 DATE QUESTIONS ===")
df_dates = df[df["answer_type"] == "date"]
for idx, r in df_dates.iterrows():
    print(f"ID: {r['question_id']} | Shop: {r['business_id']} | Phase: {r['provenance_phase']}")
    print(f"  Q: {r['question_text']}")
    print(f"  As of: {r['as_of_date']}")
    print(f"  Answer: {r['submitted_answer']}")
    print(f"  Evidence: {r['evidence_source']}")
    print()

print("\n=== 2. AUDIT OF QUESTIONS BY TIME GRAIN ===")
time_keywords = ["hôm nay", "hnay", "bữa nay", "hôm qua", "hqua", "bữa qua", "tuần này", "tuần trước", "tháng này", "tháng trước", "năm nay", "đến nay", "tính đến", "hiện tại"]

rel_q = []
for idx, r in df.iterrows():
    qt = str(r["question_text"]).lower()
    matches = [k for k in time_keywords if k in qt]
    if matches:
        rel_q.append({
            "id": r["question_id"],
            "biz": r["business_id"],
            "phase": r["provenance_phase"],
            "matches": matches,
            "as_of": r["as_of_date"],
            "answer": r["submitted_answer"],
            "q": r["question_text"]
        })

df_rel = pd.DataFrame(rel_q)
print(f"Total relative/time-sensitive questions found: {len(df_rel)}")
print(df_rel.groupby(["phase", "biz"]).size())
