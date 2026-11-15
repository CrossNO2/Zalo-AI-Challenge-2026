import sys, sqlite3, csv, re, json
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")

REPO_ROOT = Path(r"D:\Github\Zalo AI Challenge")
DATA_DIR = REPO_ROOT / "public_test" / "public_test" / "data"

# Exact 27 candidates
candidates_27 = [
    # dev_006 (16)
    ("q_4b2f4e1688fa", "dev_006", "T4/2026 có mấy đơn bị huỷ ha?", "COUNT_CANCELLED", "2026-04"),
    ("q_e5fc1ce4c0a1", "dev_006", "hom nay doanh thu cua hang bao nhieu?", "REV_DAY", "2025-07-06"),
    ("q_d8706faef72f", "dev_006", "Hqua bán được nhiêu tiền z?", "REV_DAY", "2026-06-17"),
    ("q_57632dfbe478", "dev_006", "11-2025 tiệm bán đc bnhiu tiền?", "REV_MONTH", "2025-11"),
    ("q_f823bf8a8442", "dev_006", "Doanh thu T10/2025 được bao nhiêu?", "REV_MONTH", "2025-10"),
    ("q_9ed7874d83b8", "dev_006", "quy 2/2025 doanh thu tiem minh duoc bao nhieu", "REV_Q2_2025", "2025-Q2"),
    ("q_3b70619cf8cc", "dev_006", "cko e coi tổng tiền hàng kác đơn nv Từ Hùng Hằng bán trog th4/2025 jùm mik nha 🙏", "STAFF_TIENHANG", ("Từ Hùng Hằng", "2025-04")),
    ("q_f9912ee059c9", "dev_006", "Th6/2026 các đơn nhân viên Võ Trung Hoa bán cộng lại được bnhiu tiền hàng?", "STAFF_TIENHANG", ("Võ Trung Hoa", "2026-06")),
    ("q_715e9ea420ef", "dev_006", "Th2/2026 bnhiu ngày dthu từ 8.400.000đ trở lên?", "DAYS_REV_GE", ("2026-02", 8400000)),
    ("q_908d0d681cd8", "dev_006", "6-2026 co may ngay ban duoc tu 9.700.000 dong tro len?", "DAYS_REV_GE", ("2026-06", 9700000)),
    ("q_f9f2c930f630", "dev_006", "7 ngày gần nhất cửa hàng bán được mấy đơn?", "LAST_7_DAYS", ("2026-03-17", "2026-03-23")),
    ("q_f20f4f3ec923", "dev_006", "5-2025 tiệm bán ra bnhiu viên Panadol 500mg hộp 10 vỉ x 12 viên?", "PROD_QTY", ("SP0003", "2025-05")),
    ("q_f264ab49a2c8", "dev_006", "Nature's Bounty Vitamin E 400 IU chai 30 viên T5/2026 bán được mấy chai?", "PROD_QTY", ("SP0078", "2026-05")),
    ("q_4807f35b3b8c", "dev_006", "07/2025 bán được bao nhiêu miếng Băng cá nhân Urgo Transparent hộp 100 miếng?", "PROD_QTY", ("SP0020", "2025-07")),
    ("q_6cb40ee1f329", "dev_006", "Cho mình xem Costar Omega 3 1000mg lọ 100 viên trong T12/2025 bán được bao nhiêu lọ?", "PROD_QTY", ("SP0076", "2025-12")),
    ("q_6dc8a5070da6", "dev_006", "Zyrtec 10mg hộp 1 vỉ x 10 viên th7/2026 bán được tổng bn viên?", "PROD_QTY", ("SP0047", "2026-07")),

    # dev_010 (11)
    ("q_17743de8e260", "dev_010", "6-2026 bị huỷ mấy đơn nhỉ?", "D10_CANCELLED", "2026-06"),
    ("q_57942b4c8feb", "dev_010", "Th11/2025 đếm đh huỷ được bnhiu?", "D10_CANCELLED", "2025-11"),
    ("q_b36cb72072f1", "dev_010", "Thang 4 nam 2026 co bao nhieu don bi huy?", "D10_CANCELLED", "2026-04"),
    ("q_4647d2db74e4", "dev_010", "Quý 3/2025 tiệm có bao nhiêu đơn hàng nhỉ?", "D10_COMPLETED_Q3", "2025-Q3"),
    ("q_d8da698d3e5d", "dev_010", "Quy 2/2026 ban duoc bao nhieu don hang?", "D10_COMPLETED_Q2", "2026-Q2"),
    ("q_edf890b68dfd", "dev_010", "Bữa qua tiệm có mấy đơn hen?", "D10_DAY_ORDERS", "2026-05-17"),
    ("q_d69464555c58", "dev_010", "Hom qua tiem len duoc may don vay?", "D10_DAY_ORDERS", "2025-11-16"),
    ("q_914529f4d2e2", "dev_010", "Hqua có bnhiu đh?", "D10_DAY_ORDERS", "2026-07-27"),
    ("q_f7fcc8fad30b", "dev_010", "Hnay được mấy đh rồi nhỉ?", "D10_DAY_ORDERS", "2025-11-26"),
    ("q_7e293cd1013a", "dev_010", "Doanh thu hôm qua của cửa hàng là bao nhiêu?", "D10_DAY_REV", "2026-04-27"),
    ("q_4b0def80878e", "dev_010", "Hôm qua bán được nhiêu tiền vậy?", "D10_DAY_REV", "2026-06-24"),
]

# Track 1 & Track 2 verification
conn6 = sqlite3.connect(f"file:{(DATA_DIR / 'dev_006' / 'pos.sqlite').as_posix()}?mode=ro", uri=True)
cur6 = conn6.cursor()

d10_orders = []
with open(DATA_DIR / "dev_010" / "don_hang.csv", encoding="utf-8-sig") as f:
    for r in csv.DictReader(f):
        if str(r.get("Số CT", "")).startswith("ORD"):
            d10_orders.append(r)

def parse_money_d10(s):
    if not s: return 0.0
    s = str(s).replace("đ", "").strip()
    if "tr" in s:
        m = re.match(r"^(\d+)(?:[,\.](\d+))?tr(\d+)?$", s)
        if m:
            v = int(m.group(1)) * 1000000
            if m.group(2): v += int(m.group(2).ljust(6, '0')[:6])
            if m.group(3): v += int(m.group(3).ljust(6, '0')[:6])
            return float(v)
    return float(re.sub(r"[^\d]", "", s)) if re.sub(r"[^\d]", "", s) else 0.0

verification_records = []
mismatches = 0

for qid, bid, qtxt, qtype, param in candidates_27:
    # --- TRACK 1: HIGH-LEVEL SQL / ITERATOR ---
    if bid == "dev_006":
        if qtype == "COUNT_CANCELLED":
            cur6.execute("SELECT COUNT(*) FROM don_hang WHERE ThoiGianLap LIKE ? AND TinhTrang = 'cancelled'", (f"{param}%",))
            t1 = cur6.fetchone()[0]
        elif qtype in ("REV_DAY", "REV_MONTH"):
            cur6.execute("SELECT SUM(TongThanhToan) FROM don_hang WHERE ThoiGianLap LIKE ? AND TinhTrang = 'completed'", (f"{param}%",))
            t1 = int(round(cur6.fetchone()[0]))
        elif qtype == "REV_Q2_2025":
            cur6.execute("SELECT SUM(TongThanhToan) FROM don_hang WHERE (ThoiGianLap LIKE '2025-04%' OR ThoiGianLap LIKE '2025-05%' OR ThoiGianLap LIKE '2025-06%') AND TinhTrang = 'completed'")
            t1 = int(round(cur6.fetchone()[0]))
        elif qtype == "STAFF_TIENHANG":
            staff_name, month = param
            cur6.execute("SELECT SUM(TongTienHang) FROM don_hang d JOIN nhan_vien n ON d.MaNhanVien = n.MaNhanVien WHERE n.TenGoi = ? AND d.ThoiGianLap LIKE ? AND d.TinhTrang = 'completed'", (staff_name, f"{month}%"))
            t1 = int(round(cur6.fetchone()[0]))
        elif qtype == "DAYS_REV_GE":
            month, threshold = param
            cur6.execute("SELECT COUNT(*) FROM (SELECT substr(ThoiGianLap, 1, 10), SUM(TongThanhToan) as rev FROM don_hang WHERE ThoiGianLap LIKE ? AND TinhTrang = 'completed' GROUP BY substr(ThoiGianLap, 1, 10) HAVING rev >= ?)", (f"{month}%", threshold))
            t1 = cur6.fetchone()[0]
        elif qtype == "LAST_7_DAYS":
            d_start, d_end = param
            cur6.execute("SELECT COUNT(*) FROM don_hang WHERE substr(ThoiGianLap, 1, 10) >= ? AND substr(ThoiGianLap, 1, 10) <= ? AND TinhTrang = 'completed'", (d_start, d_end))
            t1 = cur6.fetchone()[0]
        elif qtype == "PROD_QTY":
            prod_id, month = param
            cur6.execute("SELECT SUM(c.SLQuyDoi) FROM chi_tiet_don c JOIN don_hang d ON c.MaHoaDon = d.MaHoaDon WHERE c.MaHangHoa = ? AND d.ThoiGianLap LIKE ? AND d.TinhTrang = 'completed'", (prod_id, f"{month}%"))
            t1 = cur6.fetchone()[0]

    elif bid == "dev_010":
        if qtype == "D10_CANCELLED":
            t1 = sum(1 for o in d10_orders if o["Date"].startswith(param) and o["Xử lý"] == "cancelled")
        elif qtype == "D10_COMPLETED_Q3":
            t1 = sum(1 for o in d10_orders if any(o["Date"].startswith(f"2025-{m:02d}") for m in (7, 8, 9)) and o["Xử lý"] == "completed")
        elif qtype == "D10_COMPLETED_Q2":
            t1 = sum(1 for o in d10_orders if any(o["Date"].startswith(f"2026-{m:02d}") for m in (4, 5, 6)) and o["Xử lý"] == "completed")
        elif qtype == "D10_DAY_ORDERS":
            t1 = sum(1 for o in d10_orders if o["Date"] == param and o["Xử lý"] == "completed")
        elif qtype == "D10_DAY_REV":
            t1 = int(round(sum(parse_money_d10(o["Thành tiền"]) for o in d10_orders if o["Date"] == param and o["Xử lý"] == "completed")))

    # --- TRACK 2: DECOUPLED INDEPENDENT LOW-LEVEL PARSER ---
    if bid == "dev_006":
        t2_val = 0
        if qtype in ("COUNT_CANCELLED", "REV_DAY", "REV_MONTH", "REV_Q2_2025", "DAYS_REV_GE", "LAST_7_DAYS"):
            cur6.execute("SELECT ThoiGianLap, TinhTrang, TongThanhToan FROM don_hang")
            rows = cur6.fetchall()
            if qtype == "COUNT_CANCELLED":
                t2_val = sum(1 for tgl, tt, ttt in rows if tgl and tgl.startswith(param) and tt == "cancelled")
            elif qtype in ("REV_DAY", "REV_MONTH"):
                t2_val = int(round(sum(ttt for tgl, tt, ttt in rows if tgl and tgl.startswith(param) and tt == "completed")))
            elif qtype == "REV_Q2_2025":
                t2_val = int(round(sum(ttt for tgl, tt, ttt in rows if tgl and (tgl.startswith("2025-04") or tgl.startswith("2025-05") or tgl.startswith("2025-06")) and tt == "completed")))
            elif qtype == "DAYS_REV_GE":
                month, threshold = param
                day_map = {}
                for tgl, tt, ttt in rows:
                    if tgl and tgl.startswith(month) and tt == "completed":
                        d = tgl[:10]
                        day_map[d] = day_map.get(d, 0.0) + ttt
                t2_val = sum(1 for d, r in day_map.items() if r >= threshold)
            elif qtype == "LAST_7_DAYS":
                d_start, d_end = param
                t2_val = sum(1 for tgl, tt, ttt in rows if tgl and (d_start <= tgl[:10] <= d_end) and tt == "completed")

        elif qtype == "STAFF_TIENHANG":
            staff_name, month = param
            # get staff id
            cur6.execute("SELECT MaNhanVien FROM nhan_vien WHERE TenGoi = ?", (staff_name,))
            st_id = cur6.fetchone()[0]
            cur6.execute("SELECT MaNhanVien, ThoiGianLap, TinhTrang, TongTienHang FROM don_hang")
            t2_val = int(round(sum(tth for mn, tgl, tt, tth in cur6.fetchall() if mn == st_id and tgl and tgl.startswith(month) and tt == "completed")))

        elif qtype == "PROD_QTY":
            prod_id, month = param
            cur6.execute("SELECT MaHoaDon, ThoiGianLap, TinhTrang FROM don_hang")
            valid_orders = {mhd for mhd, tgl, tt in cur6.fetchall() if tgl and tgl.startswith(month) and tt == "completed"}
            cur6.execute("SELECT MaHoaDon, MaHangHoa, SLQuyDoi FROM chi_tiet_don")
            t2_val = sum(sl for mhd, mhh, sl in cur6.fetchall() if mhd in valid_orders and mhh == prod_id)
        t2 = t2_val

    elif bid == "dev_010":
        # Stream raw lines directly from don_hang.csv
        with open(DATA_DIR / "dev_010" / "don_hang.csv", encoding="utf-8-sig") as f:
            reader = csv.reader(f)
            hdr = next(reader)
            idx_so_ct = hdr.index("Số CT")
            idx_date = hdr.index("Date")
            idx_status = hdr.index("Xử lý")
            idx_rev = hdr.index("Thành tiền")

            t2_val = 0
            for row in reader:
                if len(row) <= max(idx_so_ct, idx_date, idx_status, idx_rev): continue
                so_ct = row[idx_so_ct].strip()
                if not so_ct.startswith("ORD"): continue
                dt = row[idx_date].strip()
                st = row[idx_status].strip()
                rev = parse_money_d10(row[idx_rev])

                if qtype == "D10_CANCELLED":
                    if dt.startswith(param) and st == "cancelled": t2_val += 1
                elif qtype == "D10_COMPLETED_Q3":
                    if any(dt.startswith(f"2025-{m:02d}") for m in (7, 8, 9)) and st == "completed": t2_val += 1
                elif qtype == "D10_COMPLETED_Q2":
                    if any(dt.startswith(f"2026-{m:02d}") for m in (4, 5, 6)) and st == "completed": t2_val += 1
                elif qtype == "D10_DAY_ORDERS":
                    if dt == param and st == "completed": t2_val += 1
                elif qtype == "D10_DAY_REV":
                    if dt == param and st == "completed": t2_val += int(round(rev))
        t2 = t2_val

    match = (t1 == t2)
    if not match: mismatches += 1
    status_str = "MATCH" if match else "MISMATCH"
    verification_records.append({
        "question_id": qid,
        "business_id": bid,
        "question": qtxt,
        "predicted_value": t1,
        "track1_value": t1,
        "track2_value": t2,
        "status": status_str
    })
    print(f"[{qid}] {bid} | T1={t1:<12} | T2={t2:<12} | {status_str}")

print(f"\nFinal Dual-Track Results: {len(verification_records)} verified, Mismatches: {mismatches}")
assert mismatches == 0, "Mismatches found!"

# Save verification records
with open("scripts/v2_4/verified_27_results.json", "w", encoding="utf-8") as f:
    json.dump(verification_records, f, ensure_ascii=False, indent=2)
