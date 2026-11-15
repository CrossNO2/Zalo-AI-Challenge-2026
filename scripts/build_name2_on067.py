import json
B61 = r"submissions\BASELINE_PORTAL_061.jsonl"
D67 = r"submissions\BASELINE_PORTAL_067.jsonl"
OUT = r"reports\candidates_review\cand_dev007_NAME2_on067.jsonl"
NAME = {"q_6a52cddced60": 21805000, "q_6b6025944b9d": 9180000}

def load(p):
    return [l for l in open(p, encoding="utf-8").read().splitlines() if l.strip()]

base67 = load(D67)
out = []
for l in base67:
    r = json.loads(l)
    if r["id"] in NAME:
        r["type"] = "number"; r["answer"] = NAME[r["id"]]
    out.append(json.dumps(r, ensure_ascii=False))
open(OUT, "w", encoding="utf-8", newline="\n").write("\n".join(out) + "\n")

def diff(a, b):
    A = {json.loads(x)["id"]: json.loads(x) for x in a}
    B = {json.loads(x)["id"]: json.loads(x) for x in b}
    return [k for k in A if A[k] != B[k]]

v61 = load(B61); v67 = load(D67); n2 = load(OUT)
print("so dong:", len(n2))
print("khac 067:", diff(v67, n2))
print("khac 061:", len(diff(v61, n2)), "(ky vong 5)")