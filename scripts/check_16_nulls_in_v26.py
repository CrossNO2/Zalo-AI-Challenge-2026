import json

with open("submissions/v2_6/submission.jsonl", "r", encoding="utf-8") as f:
    v2_6 = {json.loads(line)["id"]: json.loads(line) for line in f}

ids = [
    "q_08f075b54698", "q_18b0cb2e9c4c", "q_4f77d67fdf9c", "q_625ec1abde64",
    "q_8fef6f1e6ff0", "q_b3c5bd56d757", "q_b723bbe29e20", "q_b963dcade0d3",
    "q_585664a97754", "q_9b5377726889", "q_b2bbe9c1e9fc", "q_dec759a2f085",
    "q_02feb595d6b7", "q_617cccfd98d1", "q_6cd986ac9717", "q_cc69cb411f24"
]

print("Checking 16 null rows in v2_6 submission:")
for qid in ids:
    print(qid, v2_6.get(qid))
