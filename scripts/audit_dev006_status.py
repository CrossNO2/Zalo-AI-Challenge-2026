import sqlite3, re, datetime, json, collections
DB = r"D:\Github\Zalo AI Challenge\public_test\public_test\data\dev_006\pos.sqlite"
BASE = r"D:\Github\Zalo AI Challenge\submissions\BASELINE_PORTAL_071.jsonl"
QS = r"D:\Github\Zalo AI Challenge\public_test\public_test\questions.jsonl"
con = sqlite3.connect(f"file:{DB}?mode=ro", uri=True)

print("== 1. Trang thai (TinhTrang) ==")
for r in con.execute("select TinhTrang, count(*) from don_hang group by 1 order by 2 desc"):
    print("  ", r)

print("\n== 2. Trung MaHoaDon ==")
dup = con.execute("select count(*) from (select MaHoaDon from don_hang group by MaHoaDon having count(*)>1)").fetchone()[0]
print(f"   ma hoa don bi trung: {dup}")

print("\n== 3. Cot tien va dinh nghia rulebook (tom tat) ==")
for c in ["TongTienHang", "ChietKhau", "PhiVanChuyen", "ThueGTGT", "TongThanhToan"]:
    v = con.execute(f"select count(*), sum(case when {c} is null or {c}='' then 1 else 0 end) from don_hang").fetchone()
    print(f"   {c}: tong={v[0]} trong={v[1]}")

print("\n== 4. Cac cau dev_006 trong baseline 0,071 ==")
qmap = {}
for l in open(QS, encoding="utf-8"):
    if l.strip():
        q = json.loads(l); qmap[q["id"]] = q
for l in open(BASE, encoding="utf-8"):
    if not l.strip(): continue
    r = json.loads(l)
    q = qmap.get(r["id"])
    if q and q["business_id"] == "dev_006" and r.get("type") != "abstain":
        print(f"   {r['id']} | {r.get('type')} {r.get('answer')} | {q['question'][:90]}")