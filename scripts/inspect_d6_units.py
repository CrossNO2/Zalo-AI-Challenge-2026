import sqlite3
import json
import sys

sys.stdout.reconfigure(encoding="utf-8")

conn = sqlite3.connect("public_test/public_test/data/dev_006/pos.sqlite")
cur = conn.cursor()

with open("public_test/public_test/questions.jsonl", "r", encoding="utf-8") as f:
    pub_q = {json.loads(l)["id"]: json.loads(l) for l in f}

d6_prods = [
    ("q_f20f4f3ec923", "SP0003", "5-2025 tiệm bán ra bnhiu viên Panadol 500mg hộp 10 vỉ x 12 viên?"),
    ("q_f264ab49a2c8", "SP0078", "Nature's Bounty Vitamin E 400 IU chai 30 viên T5/2026 bán được mấy chai?"),
    ("q_4807f35b3b8c", "SP0020", "07/2025 bán được bao nhiêu miếng Băng cá nhân Urgo Transparent hộp 100 miếng?"),
    ("q_6cb40ee1f329", "SP0076", "Cho mình xem Costar Omega 3 1000mg lọ 100 viên trong T12/2025 bán được bao nhiêu lọ?"),
    ("q_6dc8a5070da6", "SP0047", "Zyrtec 10mg hộp 1 vỉ x 10 viên th7/2026 bán được tổng bn viên?")
]

print("=== CHECKING DEV_006 PRODUCT QUESTIONS ===")
for qid, sku, qtext in d6_prods:
    cur.execute("SELECT MaHangHoa, TenGoi, DonViCoSo FROM san_pham WHERE MaHangHoa = ?", (sku,))
    sp = cur.fetchone()
    cur.execute("SELECT DonViTinh, HeSoQuyDoi FROM don_vi_sp WHERE MaHangHoa = ?", (sku,))
    dvs = cur.fetchall()
    
    print(f"\n[{qid}] {qtext}")
    print(f"  SKU: {sp[0]} | Name: {sp[1]} | DonViCoSo: {sp[2]}")
    print(f"  Units in don_vi_sp: {dvs}")
    
    with open("submissions/v3_0/submission.jsonl", "r", encoding="utf-8") as f:
        for line in f:
            d = json.loads(line)
            if d["id"] == qid:
                print(f"  Submitted Answer in V3.0: {d.get('answer')}")
