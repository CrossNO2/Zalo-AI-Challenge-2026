import json, csv, re, collections, sys, unicodedata
sys.stdout.reconfigure(encoding="utf-8")
QS = r"D:\Github\Zalo AI Challenge\train\train\questions.jsonl"
AS = r"D:\Github\Zalo AI Challenge\train\train\answers.jsonl"
OUT = r"D:\Github\Zalo AI Challenge\reports\archetype\intent_rules_v5.csv"

ABBR = [(r"\bdc\b","duoc"),(r"\bdthu\b","doanh thu"),(r"\bbnhiu\b","bao nhieu"),(r"\bbnhieu\b","bao nhieu"),
        (r"\bbn\b","bao nhieu"),(r"\bhqua\b","hom qua"),(r"\bhnay\b","hom nay"),(r"\bbans\b","ban"),
        (r"\btotal\b","tong"),(r"\brevenue\b","doanh thu"),(r"\bnhìu\b","nhieu"),(r"\bnhieeuf\b","nhieu"),
        (r"\bnhìu\b","nhieu"),(r"\bnhiu\b","nhieu"),(r"\bnhìu\b","nhieu"),(r"\bnhieu\b","nhieu"),(r"\btrc\b","truoc"),
        (r"\bnhất\b","nhat"),(r"\bnhiêu\b","nhieu"),(r"\bmaays\b","may")]

def fold(s):
    s = unicodedata.normalize("NFD", (s or "").lower().replace("\u0111","d"))
    s = "".join(c for c in s if unicodedata.category(c) != "Mn")
    s = re.sub(r"[^\w\s/%.,-]", " ", s)
    for p, r in ABBR: s = re.sub(p, r, s)
    return re.sub(r"\s+"," ", s).strip()

# Thu tu quan trong: cu the truoc, tong quat sau.
RULES = [
    ("BOOL",          r"co phai|dung khong|dung hay sai|tang lien tuc|giam lien tuc|co tang khong|co giam khong|co khong\b|luon cao hon|luon thap hon|luon tang|luon giam"),
    ("PCT_SO_KY",     r"so voi|hon hay kem|tang hay giam|tang truong|cung ky|chenh|tang hay|giam hay|tang bao nhieu|giam bao nhieu"),
    ("SEGMENT_SHARE", r"(khach (nu|nam|si|le|than thiet|trung thanh|moi|nhom)|nhom khach|kenh|qua dien thoai|qua zalo|tai quay|tra bang|thanh toan).*(chiem|bao nhieu phan|bao nhieu %|ti le|ti trong)|(chiem|ti trong|ti le).*(khach|kenh|nhom khach|tra bang|thanh toan)"),
    ("PCT",           r"chiem|ti trong|ti le|phan tram|bao nhieu phan|bao nhieu %|\d+%?\s*tong doanh thu|tong doanh thu"),
    ("PEAK_DATE",     r"(ngay nao|hom nao|thang nao|luc nao).*(cao nhat|nhieu nhat|lon nhat|nhieu tien nhat|dinh)|(cao nhat|nhieu nhat|lon nhat).*(ngay nao|hom nao|thang nao)"),
    ("MULTI_PERIOD",  r"lien nhau|lien\b|theo thu tu|tung thang|moi thang|cac thang|\b3 thang|\bba thang|\b4 thang|\bhai thang"),
    ("TOP_1_PERSON",  r"(ai|khach nao|nguoi nao|nhan vien nao).*(nhieu nhat|chi nhieu|mua nhieu|cao nhat)|(nhieu nhat|chi nhieu|mua nhieu).*(ai|khach nao|nguoi nao)"),
    ("TOP_1",         r"(mat hang|san pham|mon|sp|hang|thuoc|ly)\b.*(hot nhat|ban chay|ban nhieu|mua nhieu|ban cham|nhieu nhat|nhat)|\bnhat\b.*(ban chay|ban nhieu|hot)"),
    ("SEGMENT_COMPARE_LIST", r"(tra bang|qua zalo|tai quay|qua dien thoai|tien mat|cod|vi dien tu|zalo oa).*(va|voi).*(tra bang|qua zalo|tai quay|qua dien thoai|tien mat|cod|vi dien tu|zalo oa)|lan luot la"),
    ("TOP_N",         r"\btop\s*\d|\b\d+\s*(mat hang|san pham|sp|hang|khach|nhan vien|mon)\b|\bnhung (mat hang|san pham|mon)\b"),
    ("DEBT_LIST",     r"(danh sach|ai|nhung khach|khach nao|ai dang).*(no|con no|cong no)|(no|con no|cong no).*(danh sach|khach nao|ai)"),
    ("STAFF",         r"nhan vien|\bnv\b|nguoi ban|tho\b"),
    ("CUSTOMER",      r"khach (hang )?(nu|nam|si|le|than thiet|trung thanh|moi|co)|khach nhom|nhom khach|bao nhieu khach|khach da mua|khach mua|mua tu \d+ don"),
    ("CANCEL",        r"\bhuy\b|tra hang|hoan tra|ko ai mua|khong ban duoc|ban cham"),
    ("AOV",           r"trung binh|binh quan|moi don|mot don|tren mot don|tren moi don"),
    ("ITEM_PRICE",    r"(don gia|gia ban|gia bao nhieu|bao nhieu mot|gia mot|gia 1)\b"),
    ("ITEM_QTY",      r"\bbao nhieu (ly|lon|chai|cai|phan|hop|vien|goi|bich|bo|ca|kg|cuon|thung|lo|bao|dia|tuyp|cay|tui|goi)\b|\bmay (ly|lon|chai|cai|hop|vien|goi|dia|cay)\b|\bso (ly|lon|chai|cai|hop|vien|goi|dia)\b|bao nhieu (mon|sp|san pham)|ban duoc bao nhieu (ly|chai|cai|tuyp)"),
    ("ITEM_REV",      r"(doanh thu|tien ban|ban duoc|ban duoc|ban dc).*(cua|cho|ve|mat hang|san pham|mon|ly|ca phe|bia|thuoc|hang)\b"),
    ("ORDER_COUNT",   r"\bbao nhieu don\b|\bmay don\b|\bso don\b|\bdem don\b|\bdon hang\b|\bhoa don\b|\bso bill\b|\bbill\b"),
    ("DEBT_AMOUNT",   r"\bno\b|con no|cong no|ghi no|tra no|thu no|khach no"),
    ("REVENUE_SHORT", r"ban duoc bao nhieu tien|bao nhieu tien|ban duoc tong|tong cong|tong tien|tien hang|thu duoc|ban duoc bao nhieu|ban dc bao nhieu|ban dc"),
    ("REVENUE",       r"doanh thu|dthu|tien ban|ban duoc tong|tong cong|thu ve|tong gia tri|tien hang"),
    ("STOCK",         r"ton kho|con hang|het hang|\bton\b|hang ton|nhap hang|trong kho"),
]

def classify(q):
    f = fold(q)
    for name, pat in RULES:
        if re.search(pat, f): return name, pat
    return "OTHER", ""

qs = [json.loads(l) for l in open(QS, encoding="utf-8") if l.strip()]
ans = {json.loads(l)["id"]: json.loads(l) for l in open(AS, encoding="utf-8") if l.strip()}
rows = []
for q in qs:
    name, pat = classify(q["question"])
    a = ans.get(q["id"], {})
    rows.append({"id": q["id"], "store": q["business_id"], "intent_v5": name,
                 "rule": pat[:40], "answer_type": a.get("type"), "question": q["question"]})
with open(OUT, "w", encoding="utf-8-sig", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)

print("== 1. Phan bo intent_v5 ==")
c = collections.Counter(r["intent_v5"] for r in rows)
for k, n in c.most_common(): print(f"  {n:5d}  {k}")
print("\n== 2. answer_type chu yeu cua tung intent ==")
for i in sorted(c, key=lambda k: -c[k]):
    sub = collections.Counter(r["answer_type"] for r in rows if r["intent_v5"] == i)
    top, tn = sub.most_common(1)[0]
    flag = "SAN_SANG" if tn / c[i] >= 0.95 and i != "OTHER" else ""
    print(f"  {i:22s} n={c[i]:5d} | chu yeu: {top:12s} ({tn/c[i]*100:5.1f}%) {flag}")
print(f"\nDa ghi: {OUT}")
