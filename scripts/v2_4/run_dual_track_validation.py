import sys, sqlite3, csv, re
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")

REPO_ROOT = Path(r"D:\Github\Zalo AI Challenge")
DATA_DIR = REPO_ROOT / "public_test" / "public_test" / "data"

# ==========================================================
# TRACK 1 & 2 VALIDATION FOR ALL CANDIDATES
# ==========================================================

candidates = [
    # dev_006 (19)
    ("q_4b2f4e1688fa", "dev_006", "T4/2026 có mấy đơn bị huỷ ha?", "COUNT", "2026-04", "cancelled"),
    ("q_83eb6d4d1222", "dev_006", "6/2025 có mấy đh bị huỷ vậy?", "COUNT", "2025-06", "cancelled"),
    ("q_85f1cbf5bfeb", "dev_006", "Đếm xem 10/2025 có bnhiu đơn bị huỷ?", "COUNT", "2025-10", "cancelled"),
    ("q_8b99d0e28f11", "dev_006", "11/2025 tiệm có mấy đơn huỷ?", "COUNT", "2025-11", "cancelled"),
    ("q_6abebf61a153", "dev_006", "T6/2025 tiệm có mấy đơn huỷ?", "COUNT", "2025-06", "cancelled"),
    ("q_91b11b5e3962", "dev_006", "Trong T8/2025 có bao nhiêu đơn hàng bị huỷ?", "COUNT", "2025-08", "cancelled"),
    ("q_94cb6801dcfe", "dev_006", "T7/2025 có bao nhiêu đơn bị huỷ z?", "COUNT", "2025-07", "cancelled"),
    ("q_f18991eafe5c", "dev_006", "Tháng 8/2025 tiệm mình có mấy đơn bị huỷ z?", "COUNT", "2025-08", "cancelled"),
    ("q_fbb6aa7b6f6f", "dev_006", "10/2025 tiệm có mấy đơn huỷ?", "COUNT", "2025-10", "cancelled"),
    ("q_ffcf46e559bc", "dev_006", "Tháng 5 năm 2025 có bao nhiêu đơn hàng bị huỷ?", "COUNT", "2025-05", "cancelled"),
    ("q_e5fc1ce4c0a1", "dev_006", "hom nay doanh thu cua hang bao nhieu?", "REVENUE_DAY", "2025-07-06", "completed"),
    ("q_d8706faef72f", "dev_006", "Hqua bán được nhiêu tiền z?", "REVENUE_DAY", "2026-06-17", "completed"),
    ("q_57632dfbe478", "dev_006", "11-2025 tiệm bán đc bnhiu tiền?", "REVENUE_MONTH", "2025-11", "completed"),
    ("q_f823bf8a8442", "dev_006", "Doanh thu T10/2025 được bao nhiêu?", "REVENUE_MONTH", "2025-10", "completed"),
    ("q_83c4bc471a5c", "dev_006", "7-2025 tiệm bán đc bnhiu tiền?", "REVENUE_MONTH", "2025-07", "completed"),
    ("q_9ba7d159a68a", "dev_006", "Doanh thu tháng 1 năm 2026 là bao nhiêu?", "REVENUE_MONTH", "2026-01", "completed"),
    ("q_eb4aee76b92a", "dev_006", "Doanh thu tháng 3/2026 tiệm mình được bao nhiêu?", "REVENUE_MONTH", "2026-03", "completed"),
    ("q_9f2702580ec1", "dev_006", "Tổng doanh thu tháng 12 năm 2025 là bao nhiêu?", "REVENUE_MONTH", "2025-12", "completed"),
    ("q_9ed7874d83b8", "dev_006", "quy 2/2025 doanh thu tiem minh duoc bao nhieu", "REVENUE_Q2_2025", "2025-Q2", "completed"),

    # dev_010 (19)
    ("q_17743de8e260", "dev_010", "6-2026 bị huỷ mấy đơn nhỉ?", "COUNT", "2026-06", "cancelled"),
    ("q_57942b4c8feb", "dev_010", "Th11/2025 đếm đh huỷ được bnhiu?", "COUNT", "2025-11", "cancelled"),
    ("q_b36cb72072f1", "dev_010", "Thang 4 nam 2026 co bao nhieu don bi huy?", "COUNT", "2026-04", "cancelled"),
    ("q_4647d2db74e4", "dev_010", "Quý 3/2025 tiệm có bao nhiêu đơn hàng nhỉ?", "ORDER_COUNT_Q3_2025", "2025-Q3", "completed"),
    ("q_d8da698d3e5d", "dev_010", "Quy 2/2026 ban duoc bao nhieu don hang?", "ORDER_COUNT_Q2_2026", "2026-Q2", "completed"),
    ("q_4b0def80878e", "dev_010", "Hôm qua bán được nhiêu tiền vậy?", "REVENUE_DAY", "2026-06-24", "completed"),
    ("q_7e293cd1013a", "dev_010", "Doanh thu hôm qua của cửa hàng là bao nhiêu?", "REVENUE_DAY", "2026-04-27", "completed"),
    ("q_7f7b0eab2ab3", "dev_010", "Hnay tiệm bán đc tổng nhiêu tiền z?", "REVENUE_DAY", "2025-05-19", "completed"),
    ("q_acb6a360a60d", "dev_010", "Doanh thu của cửa hàng ngày hôm qua là bao nhiêu?", "REVENUE_DAY", "2026-01-14", "completed"),
    ("q_edf890b68dfd", "dev_010", "Bữa qua tiệm có mấy đơn hen?", "ORDER_COUNT_DAY", "2026-05-17", "completed"),
    ("q_d69464555c58", "dev_010", "Hom qua tiem len duoc may don vay?", "ORDER_COUNT_DAY", "2025-11-16", "completed"),
    ("q_914529f4d2e2", "dev_010", "Hqua có bnhiu đh?", "ORDER_COUNT_DAY", "2026-07-27", "completed"),
    ("q_f7fcc8fad30b", "dev_010", "Hnay được mấy đh rồi nhỉ?", "ORDER_COUNT_DAY", "2025-11-26", "completed"),
    ("q_ef0073de2935", "dev_010", "10/2025 tiệm mình thu được bao nhiêu doanh thu thế?", "REVENUE_MONTH", "2025-10", "completed"),
    ("q_e848f74be11e", "dev_010", "Trong tháng 4 năm 2026, sốp có doanh thu bao nhiêu tiền?", "REVENUE_MONTH", "2026-04", "completed"),
    ("q_ba875ec0872f", "dev_010", "Dthu th 8/26 tính tất cả bnhiu?", "REVENUE_MONTH", "2026-08", "completed"),
    ("q_08c521dda3d9", "dev_010", "Cả quý 4/2025 cửa hàng bán được bao nhiêu tiền?", "REVENUE_Q4_2025", "2025-Q4", "completed"),
    ("q_e2bedb87cc3d", "dev_010", "Tổng dthu quý 1/2026, bnhiu?", "REVENUE_Q1_2026", "2026-Q1", "completed"),
    ("q_427b79554ed7", "dev_010", "Nước giặt xả D-nee 3000ml tháng 9/2025, tiềng báng nhiêu z?", "PRODUCT_REVENUE", "2025-09", "SP0017"),
]

# Track 1: SQL / high-level
# Track 2: Raw iterators from scratch

conn6 = sqlite3.connect(f"file:{(DATA_DIR / 'dev_006' / 'pos.sqlite').as_posix()}?mode=ro", uri=True)

# dev_010 raw orders
def parse_val(v):
    if v is None: return 0.0
    s = re.sub(r"[^\d]", "", str(v))
    return float(s) if s else 0.0

d10_orders = []
with open(DATA_DIR / "dev_010" / "don_hang.csv", encoding="utf-8-sig") as f:
    for r in csv.DictReader(f):
        if str(r.get("Số CT", "")).startswith("ORD"):
            d10_orders.append(r)

# dev_010 raw details for product revenue
d10_details = []
with open(DATA_DIR / "dev_010" / "chi_tiet_don.csv", encoding="utf-8-sig") as f:
    for r in csv.DictReader(f):
        d10_details.append(r)

results = []
mismatches = 0

for qid, bid, qtext, qtype, date_param, status_param in candidates:
    # --- TRACK 1 ---
    if bid == "dev_006":
        cur = conn6.cursor()
        if qtype == "COUNT":
            cur.execute("SELECT COUNT(*) FROM don_hang WHERE ThoiGianLap LIKE ? AND TinhTrang = ?", (f"{date_param}%", status_param))
            t1 = cur.fetchone()[0]
        elif qtype == "REVENUE_DAY":
            cur.execute("SELECT SUM(TongThanhToan) FROM don_hang WHERE ThoiGianLap LIKE ? AND TinhTrang = ?", (f"{date_param}%", status_param))
            t1 = int(round(cur.fetchone()[0]))
        elif qtype == "REVENUE_MONTH":
            cur.execute("SELECT SUM(TongThanhToan) FROM don_hang WHERE ThoiGianLap LIKE ? AND TinhTrang = ?", (f"{date_param}%", status_param))
            t1 = int(round(cur.fetchone()[0]))
        elif qtype == "REVENUE_Q2_2025":
            cur.execute("SELECT SUM(TongThanhToan) FROM don_hang WHERE (ThoiGianLap LIKE '2025-04%' OR ThoiGianLap LIKE '2025-05%' OR ThoiGianLap LIKE '2025-06%') AND TinhTrang = 'completed'")
            t1 = int(round(cur.fetchone()[0]))

    elif bid == "dev_010":
        if qtype == "COUNT":
            t1 = sum(1 for o in d10_orders if o["Date"].startswith(date_param) and o["Xử lý"] == status_param)
        elif qtype == "ORDER_COUNT_DAY":
            t1 = sum(1 for o in d10_orders if o["Date"] == date_param and o["Xử lý"] == status_param)
        elif qtype == "ORDER_COUNT_Q3_2025":
            t1 = sum(1 for o in d10_orders if any(o["Date"].startswith(f"2025-{m:02d}") for m in (7, 8, 9)) and o["Xử lý"] == status_param)
        elif qtype == "ORDER_COUNT_Q2_2026":
            t1 = sum(1 for o in d10_orders if any(o["Date"].startswith(f"2026-{m:02d}") for m in (4, 5, 6)) and o["Xử lý"] == status_param)
        elif qtype == "REVENUE_DAY":
            t1 = int(round(sum(parse_val(o["Thành tiền"]) for o in d10_orders if o["Date"] == date_param and o["Xử lý"] == status_param)))
        elif qtype == "REVENUE_MONTH":
            t1 = int(round(sum(parse_val(o["Thành tiền"]) for o in d10_orders if o["Date"].startswith(date_param) and o["Xử lý"] == status_param)))
        elif qtype == "REVENUE_Q4_2025":
            t1 = int(round(sum(parse_val(o["Thành tiền"]) for o in d10_orders if any(o["Date"].startswith(f"2025-{m:02d}") for m in (10, 11, 12)) and o["Xử lý"] == status_param)))
        elif qtype == "REVENUE_Q1_2026":
            t1 = int(round(sum(parse_val(o["Thành tiền"]) for o in d10_orders if any(o["Date"].startswith(f"2026-{m:02d}") for m in (1, 2, 3)) and o["Xử lý"] == status_param)))
        elif qtype == "PRODUCT_REVENUE":
            comp_orders = {o["Số CT"] for o in d10_orders if o["Date"].startswith(date_param) and o["Xử lý"] == "completed"}
            t1 = int(round(sum(parse_val(r["Cộng"]) for r in d10_details if r.get("Mã bill") in comp_orders and r.get("Mã H.hóa") == status_param)))

    # --- TRACK 2: COMPLETELY DECOUPLED INDEPENDENT ENGINE ---
    if bid == "dev_006":
        # Stream raw sqlite table directly without SQL aggregation functions
        cur.execute("SELECT MaHoaDon, ThoiGianLap, TinhTrang, TongThanhToan FROM don_hang")
        raw_rows = cur.fetchall()
        t2_val = 0
        for mhd, tgl, tt, ttt in raw_rows:
            if not tgl: continue
            if qtype == "COUNT":
                if tgl.startswith(date_param) and tt == status_param:
                    t2_val += 1
            elif qtype == "REVENUE_DAY":
                if tgl.startswith(date_param) and tt == status_param:
                    t2_val += int(round(ttt))
            elif qtype == "REVENUE_MONTH":
                if tgl.startswith(date_param) and tt == status_param:
                    t2_val += int(round(ttt))
            elif qtype == "REVENUE_Q2_2025":
                if (tgl.startswith("2025-04") or tgl.startswith("2025-05") or tgl.startswith("2025-06")) and tt == "completed":
                    t2_val += int(round(ttt))
        t2 = t2_val

    elif bid == "dev_010":
        # Decoupled pass reading raw CSV file directly
        with open(DATA_DIR / "dev_010" / "don_hang.csv", encoding="utf-8-sig") as f:
            reader = csv.reader(f)
            hdr = next(reader)
            # Find indices
            idx_so_ct = hdr.index("Số CT")
            idx_date = hdr.index("Date")
            idx_status = hdr.index("Xử lý")
            idx_rev = hdr.index("Thành tiền")

            t2_val = 0
            comp_set = set()
            for row in reader:
                if len(row) <= max(idx_so_ct, idx_date, idx_status, idx_rev): continue
                so_ct = row[idx_so_ct].strip()
                if not so_ct.startswith("ORD"): continue # Skip summaries
                dt = row[idx_date].strip()
                st = row[idx_status].strip()
                rev = parse_val(row[idx_rev])

                if st == "completed":
                    comp_set.add((so_ct, dt))

                if qtype == "COUNT":
                    if dt.startswith(date_param) and st == status_param:
                        t2_val += 1
                elif qtype == "ORDER_COUNT_DAY":
                    if dt == date_param and st == status_param:
                        t2_val += 1
                elif qtype == "ORDER_COUNT_Q3_2025":
                    if any(dt.startswith(f"2025-{m:02d}") for m in (7, 8, 9)) and st == status_param:
                        t2_val += 1
                elif qtype == "ORDER_COUNT_Q2_2026":
                    if any(dt.startswith(f"2026-{m:02d}") for m in (4, 5, 6)) and st == status_param:
                        t2_val += 1
                elif qtype == "REVENUE_DAY":
                    if dt == date_param and st == status_param:
                        t2_val += int(round(rev))
                elif qtype == "REVENUE_MONTH":
                    if dt.startswith(date_param) and st == status_param:
                        t2_val += int(round(rev))
                elif qtype == "REVENUE_Q4_2025":
                    if any(dt.startswith(f"2025-{m:02d}") for m in (10, 11, 12)) and st == status_param:
                        t2_val += int(round(rev))
                elif qtype == "REVENUE_Q1_2026":
                    if any(dt.startswith(f"2026-{m:02d}") for m in (1, 2, 3)) and st == status_param:
                        t2_val += int(round(rev))
            
            if qtype == "PRODUCT_REVENUE":
                # Raw pass over chi_tiet_don.csv
                target_ords = {s for s, d in comp_set if d.startswith(date_param)}
                with open(DATA_DIR / "dev_010" / "chi_tiet_don.csv", encoding="utf-8-sig") as f_det:
                    r_det = csv.reader(f_det)
                    hdr_det = next(r_det)
                    idx_bill = hdr_det.index("Mã bill")
                    idx_pcode = hdr_det.index("Mã H.hóa")
                    idx_cong = hdr_det.index("Cộng")
                    for r_d in r_det:
                        if len(r_d) <= max(idx_bill, idx_pcode, idx_cong): continue
                        if r_d[idx_bill].strip() in target_ords and r_d[idx_pcode].strip() == status_param:
                            t2_val += int(round(parse_val(r_d[idx_cong])))

            t2 = t2_val

    match = (t1 == t2)
    if not match: mismatches += 1
    status_str = "MATCH" if match else "MISMATCH"
    results.append({
        "question_id": qid,
        "business_id": bid,
        "question": qtext,
        "track1_value": t1,
        "track2_value": t2,
        "validation_status": status_str
    })
    print(f"[{qid}] {bid} | T1={t1:<12} | T2={t2:<12} | {status_str}")

print(f"\nTotal validated: {len(results)}, Mismatches: {mismatches}")
