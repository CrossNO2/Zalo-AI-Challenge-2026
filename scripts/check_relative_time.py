import sys
import json
import pandas as pd

sys.stdout.reconfigure(encoding="utf-8")

df_audit = pd.read_csv("reports/v2_6/ANSWER_BY_ANSWER_AUDIT.csv")

with open("public_test/public_test/questions.jsonl", "r", encoding="utf-8") as f:
    pub_q = {json.loads(line)["id"]: json.loads(line) for line in f}

df_audit["as_of_date"] = df_audit["question_id"].apply(lambda q: pub_q.get(q, {}).get("as_of_date"))
df_audit["business_id"] = df_audit["question_id"].apply(lambda q: pub_q.get(q, {}).get("business_id"))
df_audit["question_text"] = df_audit["question_id"].apply(lambda q: pub_q.get(q, {}).get("question"))

# Check relative time phrases in questions
relative_phrases = ["hôm nay", "hnay", "bữa nay", "hôm qua", "hqua", "bữa qua", "tuần này", "tuần trước", "tháng này", "th này", "năm nay"]

rel_rows = []
for idx, r in df_audit.iterrows():
    qt = str(r["question_text"]).lower()
    found = [p for p in relative_phrases if p in qt]
    if found:
        rel_rows.append({
            "question_id": r["question_id"],
            "business_id": r["business_id"],
            "as_of_date": r["as_of_date"],
            "provenance_phase": r["provenance_phase"],
            "phrases": found,
            "submitted_answer": r["submitted_answer"],
            "question_text": r["question_text"]
        })

df_rel = pd.DataFrame(rel_rows)
print(f"Total questions with relative time phrases: {len(df_rel)}")
print("\nBreakdown by provenance_phase:")
print(df_rel["provenance_phase"].value_counts())
print("\nSample relative questions:")
for idx, r in df_rel.head(15).iterrows():
    print(f"{r['question_id']} | {r['business_id']} | as_of: {r['as_of_date']} | {r['phrases']} | {r['submitted_answer']} | {r['question_text'][:50]}")
