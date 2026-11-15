import json, csv, re, collections, sys, unicodedata, random
sys.stdout.reconfigure(encoding="utf-8")
QS = r"D:\Github\Zalo AI Challenge\train\train\questions.jsonl"
AS = r"D:\Github\Zalo AI Challenge\train\train\answers.jsonl"
OUT = r"D:\Github\Zalo AI Challenge\reports\archetype\intent_rules_v4.csv"

ABBR = [
    (r"\bdc\b", "duoc"), (r"\bdc\b", "duoc"), (r"\bdthu\b", "doanh thu"), (r"\bbnhiu\b", "bao nhieu"),
    (r"\bbnhieu\b", "bao nhieu"), (r"\bbn\b", "bao nhieu"), (r"\bbnhiu\b", "bao nhieu"),
    (r"\bhqua\b", "hom qua"), (r"\bhnay\b", "hom nay"), (r"\bbans\b", "ban"),
    (r"\bthangs\b", "thang"), (r"\btoongr\b", "tong"), (r"\btotal\b", "tong"),
    (r"\brevenue\b", "doanh thu"), (r"\bbu\b", "bao nhieu"), (r"\bbn tien\b", "bao nhieu tien"),
    (r"\bdon\b", "don"), (r"\bdh\b", "don hang"), (r"\bnv\b", "nhan vien"),
    (r"\bdthu\b", "doanh thu"), (r"\bth\s*(\d)", r"thang \1"), (r"\bt(\d{1,2})/", r"thang \1/"),
]

def fold(s):
    s = unicodedata.normalize("NFD", (s or "").lower().replace("\u0111", "d"))
    s = "".join(c for c in s if unicodedata.category(c) != "Mn")
    s = re.sub(r"[^\w\s/%.-]", " ", s)
    for pat, rep in ABBR:
        s = re.sub(pat, rep, s)
    return re.sub(r"\s+", " ", s).strip()

RULES = [
    ("BOOL",         r"co phai|dung khong|dung hay sai|tang lien tuc|giam lien tuc|co tang khong|co giam khong|co khong\b"),
    ("PCT_SO_KY",    r"so voi|hon hay kem|tang hay giam|tang truong|cung ky|chenh|tang hay|giam hay|tang bao nhieu|giam bao nhieu"),
    ("PCT",          r"%|phan tram|ti le|chiem|ti trong|bao nhieu phan"),
    ("PEAK_DATE",    r"(ngay nao|hom nao|thang nao|luc nao).*(cao nhat|nhieu nhat|lon nhat|nhieu tien nhat|dinh)|(cao nhat|nhieu nhat|lon nhat).*(ngay nao|hom nao|thang nao)"),
    ("MULTI_PERIOD", r"lien nhau|lien\b|theo thu tu|tung thang|moi thang|cac thang|\b3 thang|\bba thang|\b4 thang|\bhai thang"),
    ("TOP_1_PERSON", r"(ai|khach nao|nguoi nao|nhan vien nao).*(nhieu nhat|chi nhieu|mua nhieu|mua nhieu nhat|cao nhat)|(nhieu nhat|chi nhieu|mua nhieu).*(ai|khach nao|nguoi nao)"),
    ("TOP_1",        r"(mat hang|san pham|mon|sp|hang|thuoc|ly)\b.*(hot nhat|ban chay|ban nhieu|mua nhieu|ban cham)|\bnhat\b.*(ban chay|ban nhieu|hot)"),
    ("TOP_N",        r"\btop\s*\d|\b\d+\s*(mat hang|san pham|sp|hang|khach|nhan vien|mon)\b|\bnhung (mat hang|san pham|mon)\b"),
    ("DEBT_LIST",    r"(danh sach|ai|nhung khach|khach nao|ai dang).*(no|con no|cong no)|(no|con no|cong no).*(danh sach|khach nao|ai)"),
    ("STAFF",        r"nhan vien|\bnv\b|nguoi ban|tho\b"),
    ("CUSTOMER",     r"khach (hang )?(nu|nam|si|le|than thiet|trung thanh|moi|co)|khach nhom|nhom khach|bao nhieu khach"),
    ("CANCEL",       r"\bhuy\b|tra hang|hoan tra|ko ai mua|khong ban duoc|ban cham"),
    ("AOV",          r"trung binh|binh quan|moi don|mot don|tren mot don|tren moi don"),
    ("ITEM_PRICE",   r"(don gia|gia ban|gia bao nhieu|gia bao nhieu|bao nhieu mot|gia mot|gia 1)\b"),
    ("ITEM_QTY",     r"\bbao nhieu (ly|lon|chai|cai|phan|hop|vien|goi|bich|bo|ca|kg|cuon|thung|lo|bao|dia|goi)\b|\bmay (ly|lon|chai|cai|hop|vien|goi|dia)\b|\bso (ly|lon|chai|cai|hop|vien|goi|dia)\b|bao nhieu (mon|sp|san pham)"),
    ("ITEM_REV",     r"(doanh thu|tien ban|ban duoc|ban dc).*(cua|cho|ve|mat hang|san pham|mon|ly|ca phe|bia|thuoc|hang)\b"),
    ("ORDER_COUNT",  r"\bbao nhieu don\b|\bmay don\b|\bso don\b|\bdem don\b|\bdon hang\b|\bhoa don\b|\bmay don hang\b"),
    ("DEBT_AMOUNT",  r"\bno\b|con no|cong no|ghi no|tra no|thu no|khach no"),
    ("REVENUE_SHORT",r"ban duoc bao nhieu tien|bao nhieu tien|ban duoc tong|tong cong|tong tien|tien hang|thu duoc|ban dc bao nhieu|ban dc"),
    ("REVENUE",      r"doanh thu|dthu|tien ban|ban duoc tong|tong cong|thu ve|tong gia tri|tien hang"),
    ("STOCK",        r"ton kho|con hang|het hang|\bton\b|hang ton|nhap hang"),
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
    rows.append({"id": q["id"], "store": q["business_id"], "intent_v4": name,
                 "rule": pat[:40], "answer_type": a.get("type"), "question": q["question"]})

with open(OUT, "w", encoding="utf-8-sig", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)

print("== 1. Phan bo intent_v4 ==")
c = collections.Counter(r["intent_v4"] for r in rows)
for k, n in c.most_common():
    print(f"  {n:5d}  {k}")

print("\n== 2. answer_type chu yeu cua tung intent ==")
for i in sorted(c):
    sub = collections.Counter(r["answer_type"] for r in rows if r["intent_v4"] == i)
    top, tn = sub.most_common(1)[0]
    print(f"  {i:14s} n={c[i]:5d} | chu yeu: {top} ({tn/c[i]*100:.0f}%)")

print("\n== 3. 30 cau OTHER ngau nhien (moi, chua thay trong v3) ==")
other = [r for r in rows if r["intent_v4"] == "OTHER"]
random.seed(11)
for r in random.sample(other, min(30, len(other))):
    print(f"  [{r['answer_type']}] {r['question'][:120]}")

print(f"\nDa ghi: {OUT}")
