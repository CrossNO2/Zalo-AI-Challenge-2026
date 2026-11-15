import json, collections
qs = [json.loads(l) for l in open(r"D:\Github\Zalo AI Challenge\public_test\public_test\questions.jsonl", encoding="utf-8") if l.strip()]
c = collections.Counter(q["business_id"] for q in qs)
print("tong cau:", len(qs), "| so store:", len(c))
for s, n in sorted(c.items()):
    print(f"  {s}: {n}")
