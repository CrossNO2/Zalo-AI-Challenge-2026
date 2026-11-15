import json, csv, re, collections, sys, unicodedata, random
sys.stdout.reconfigure(encoding="utf-8")
QS = r"D:\Github\Zalo AI Challenge\train\train\questions.jsonl"
AS = r"D:\Github\Zalo AI Challenge\train\train\answers.jsonl"
OUT = r"D:\Github\Zalo AI Challenge\reports\archetype\intent_rules_v3.csv"

def fold(s):
    s = unicodedata.normalize("NFD", (s or "").lower().replace("\u0111", "d"))
    return "".join(c for c in s if unicodedata.category(c) != "Mn")

# Thu tu uu tien: cu the truoc, tong quat sau. Chi dung CAU HOI.
RULES = [
    ("BOOL",        r"\bco phai\b|\bcó phải\b|dung khong|dung hay sai|tang lien tuc|giam lien tuc|co tang khong|co giam khong|co khong\b"),
    ("PCT_SO_KY",   r"so voi|hon hay kem|tang hay giam|tang truong|cung ky|chenh|tang hay|giam hay|tang bao nhieu|giam bao nhieu"),
    ("PCT",         r"%|phan tram|ti le|chiem|ti trong|bao nhieu phan"),
    ("PEAK_DATE",   r"(ngay nao|hom nao|thang nao|luc nao).*(cao nhat|nhieu nhat|lon nhat|nhieu tien nhat|dinh)|(cao nhat|nhieu nhat|lon nhat).*(ngay nao|hom nao|thang nao)"),
    ("MULTI_PERIOD", r"lien nhau|lien|theo thu tu|tung thang|moi thang|cac thang|3 thang|ba thang|4 thang|hai thang"),
    ("TOP_1",       r"(mat hang|san pham|mon|sp|hang|nhan vien|khach|nguoi|ly|thuoc).*(ban chay|ban nhieu|mua nhieu|nhieu nhat|cham nhat)(?!.*\b(top|\d+ )\b)|\bnhat\b.*(ban chay|ban nhieu)"),
    ("TOP_N",       r"\btop\s*\d|\b\d+\s*(mat hang|san pham|sp|hang|khach|nhan vien|mon)|\bnhung (mat hang|san pham|mon)"),
    ("DEBT_LIST",   r"(danh sach|ai|nhung khach|khach nao|khach nao|ai dang).*(no|con no|cong no)|(no|con no|cong no).*(danh sach|khach nao|ai)"),
    ("STAFF",       r"nhan vien|\bnv\b|nguoi ban|tho\b"),
    ("CUSTOMER",    r"khach (hang )?(nu|nam|si|le|than thiet|trung thanh|moi|co)|khach nhom|nhom khach|bao nhieu khach"),
    ("CANCEL",      r"\bhuy\b|tra hang|hoan tra"),
    ("AOV",         r"trung binh|binh quan|moi don|mot don|tren mot don|tren moi don"),
    ("ITEM_QTY",    r"\bbao nhieu (ly|lon|chai|cai|phan|hop|vien|goi|bich|bo|ca|kg|cuon|thung|lo|bao)\b|may (ly|lon|chai|cai|hop|vien|goi)|\bbao nhieu (mon|sp|san pham)\b"),
    ("ITEM_REV",    r"(doanh thu|dthu|tien ban|ban duoc).*(cua|cho|ve|mat hang|san pham|mon|ly|ca phe|bia|thuoc)\b"),
    ("ORDER_COUNT", r"\bbao nhieu don\b|\bmay don\b|\bso don\b|\bdem don\b|\bbnhiu don\b|\bbnhieu don\b|\bdh\b|\bhoa don\b"),
    ("DEBT_AMOUNT", r"no\b|con no|cong no|ghi no|tra no|thu no"),
    ("REVENUE",     r"doanh thu|dthu|tong tien|tien ban|ban duoc tong|tong cong|thu ve|tong gia tri|tien hang"),
    ("STOCK",       r"ton kho|con hang|het hang|\bton\b|hang ton"),
]

def classify(q):
    f = fold(q)
    for name, pat in RULES:
        if re.search(pat, f):
            return name, pat
    return "OTHER", ""

qs = [json.loads(l) for l in open(QS, encoding="utf-8") if l.strip()]
ans = {json.loads(l)["id"]: json.loads(l) for l in open(AS, encoding="utf-8") if l.strip()}
rows = []
for q in qs:
    name, pat = classify(q["question"])
    a = ans.get(q["id"], {})
    rows.append({"id": q["id"], "store": q["business_id"], "intent_v3": name,
                 "rule": pat[:40], "answer_type": a.get("type"), "question": q["question"]})

with open(OUT, "w", encoding="utf-8-sig", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)

print("== 1. Phan bo intent_v3 ==")
c = collections.Counter(r["intent_v3"] for r in rows)
for k, n in c.most_common():
    print(f"  {n:5d}  {k}")

print("\n== 2. Muc tieu: answer_type chu yeu cua tung intent ==")
for i in sorted(c):
    sub = collections.Counter(r["answer_type"] for r in rows if r["intent_v3"] == i)
    top, tn = sub.most_common(1)[0]
    print(f"  {i:14s} n={c[i]:5d} | chu yeu: {top} ({tn/c[i]*100:.0f}%)")

print("\n== 3. 30 cau OTHER ngau nhien (de doc, them luat) ==")
other = [r for r in rows if r["intent_v3"] == "OTHER"]
random.seed(7)
for r in random.sample(other, min(30, len(other))):
    print(f"  [{r['answer_type']}] {r['question'][:120]}")

print(f"\nDa ghi: {OUT}")
