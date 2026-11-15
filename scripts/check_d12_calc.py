import sys
sys.stdout.reconfigure(encoding="utf-8")

with open("scripts/v2_6_verify_30_exact.py", "r", encoding="utf-8") as f:
    text = f.read()

for qid in ["q_79b2abb21862", "q_78126a171991", "q_40a6843b2c37"]:
    idx = text.find(qid)
    if idx >= 0:
        print(f"=== {qid} ===")
        print(text[idx-50:idx+400])
