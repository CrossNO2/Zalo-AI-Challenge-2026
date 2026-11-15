import json, csv, re, collections, sys, unicodedata
sys.stdout.reconfigure(encoding="utf-8")
QS = r"D:\Github\Zalo AI Challenge\train\train\questions.jsonl"
AS = r"D:\Github\Zalo AI Challenge\train\train\answers.jsonl"
OUT = r"D:\Github\Zalo AI Challenge\reports\archetype\intent_rules_v2.csv"

def fold(s):
    s = unicodedata.normalize("NFD", (s or "").lower().replace("\u0111", "d"))
    return "".join(c for c in s if unicodedata.category(c) != "Mn")

# Luat theo thu tu uu tien. Chi dung CAU HOI, khong dung dap an.
RULES = [
    ("U_OUT_DATE",  r"\b(nam|thang|quy)\s*(19|20)\d{2}\b(?!.*(2025|2026))"),
    ("PCT_SO_KY",   r"so voi|hon hay kem|tang hay giam|tang truong|cung ky|so voi thang|chenh|tang hay|giam hay"),
    ("PCT",         r"%|phan tram|ti le|chiem|ti trong|bao nhieu phan"),
    ("PEAK_DATE",   r"(ngay nao|hom nao|thang nao|luc nao).*(cao nhat|nhieu nhat|lon nhat|nhieu tien nhat|dinh)|(cao nhat|nhieu nhat|lon nhat).*(ngay nao|hom nao|thang nao)"),
    ("MULTI_PERIOD", r"lien|lien nhau|theo thu tu|tung thang|moi thang|cac thang|3 thang|ba thang"),
    ("TOP_N",       r"\btop\s*\d|\b\d+\s*(mat hang|san pham|sp|hang|khach|nhan vien)\s*(ban|mua)?\s*(chay|nhieu|nhat)|bán chạy nhất|ban chay nhat"),
    ("STAFF",       r"nhan vien|\bnv\b|nguoi ban|tho\b"),
    ("CUSTOMER",    r"khach (hang )?(nu|nam|si|le|than thiet|trung thanh|moi|co)|khach nhom|nhom khach|khach hang nao|bao nhieu khach"),
    ("CANCEL",      r"\bhuy\b|\bhuỷ\b|tra hang|hoan tra"),
    ("AOV",         r"trung binh|binh quan|moi don|mot don|tren mot don|tren moi don"),
    ("ITEM_QTY",    r"\bbao nhieu (ly|lon|chai|cai|phan|hop|vien|goi|bich|bo|ca|kg|cuon|thung|lo|bao)\b|mấy (ly|lon|chai|cai|hop|vien|goi)|\bbao nhieu (mon|sp|san pham)\b"),
    ("ITEM_REV",    r"(doanh thu|dthu|tien ban|ban duoc).*(cua|cho|ve|mat hang|san pham|mon|ly|ca phe|bia|thuoc)\b"),
    ("ORDER_COUNT", r"\bbao nhieu don\b|\bmay don\b|\bso don\b|\bdem don\b|\bbnhiu don\b|\bbnhieu don\b|\bdh\b|\bhoa don\b"),
    ("REVENUE",     r"doanh thu|dthu|tong tien|tien ban|ban duoc tong|tong cong|thu ve|tong gia tri|tien hang"),
    ("DEBT",        r"no\b|con no|cong no|ghi no|tra no|thu no|cong no"),
    ("STOCK",       r"ton kho|con hang|het hang|ton\b|hang ton"),
    ("BOOL",        r"\bco phai\b|\bco khong\b|\bcó\b.*\bkhong\b|dung khong|dung hay sai|co tang lien tuc"),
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
    rows.append({"id": q["id"], "store": q["business_id"], "intent_v2": name,
                 "rule": pat[:40], "answer_type": a.get("type"), "question": q["question"]})

with open(OUT, "w", encoding="utf-8-sig", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)

print("== 1. Phan bo intent_v2 ==")
c = collections.Counter(r["intent_v2"] for r in rows)
for k, n in c.most_common():
    print(f"  {n:5d}  {k}")

print("\n== 2. intent_v2 x answer_type (top 30) — chi de doi chieu ==")
ct = collections.Counter((r["intent_v2"], r["answer_type"]) for r in rows)
for (i, a), n in ct.most_common(30):
    print(f"  {n:5d}  {i:14s} {a}")

print("\n== 3. Muc tieu: moi intent nen co answer_type chu yeu 1 loai ==")
for i in sorted(c):
    sub = collections.Counter(r["answer_type"] for r in rows if r["intent_v2"] == i)
    top, tn = sub.most_common(1)[0]
    print(f"  {i:14s} n={c[i]:5d} | chu yeu: {top} ({tn/c[i]*100:.0f}%)")

print(f"\nDa ghi: {OUT}")
