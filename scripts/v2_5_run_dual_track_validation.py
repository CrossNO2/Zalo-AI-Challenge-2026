import sys
import csv
import json
import re
from datetime import datetime
import pandas as pd
import openpyxl

sys.stdout.reconfigure(encoding="utf-8")

def parse_money_d7(val):
    if not val or pd.isna(val): return 0.0
    s = str(val).strip().lower().replace("đ", "").strip()
    if 'k' in s: return float(s.replace("k", "").strip().replace(",", ".")) * 1000.0
    s = s.replace(".", "").replace(",", "").replace(" ", "").strip()
    try: return float(s)
    except: return 0.0

def parse_money_d8(val):
    if not val or pd.isna(val): return 0.0
    s = str(val).replace("đ", "").replace(".", "").replace(",", "").replace(" ", "").strip()
    try: return float(s)
    except: return 0.0

# ========================================================
# TRACK 1: PANDAS ENGINE
# ========================================================
print("--- RUNNING TRACK 1: PANDAS ENGINE ---")
t1_results = {}

# dev_007
df_d7 = pd.read_csv("public_test/public_test/data/dev_007/chi_tiet_hoa_don.csv", low_memory=False)
clean7 = df_d7[df_d7['Mã bill'].notna() & df_d7['Mã bill'].astype(str).str.startswith("ORD")].copy()
clean7['clean_money'] = clean7['Thành tiền'].apply(parse_money_d7)
clean7['dt'] = pd.to_datetime(clean7['Ngày giao dịch'], format="%d/%m/%Y", errors='coerce')
clean7['norm_item'] = clean7['Mặt hàng'].astype(str).apply(lambda x: re.sub(r'\s+', ' ', x).strip())
clean7['norm_cat'] = clean7['Phân loại'].astype(str).apply(lambda x: re.sub(r'\s+', ' ', x).strip().lower())
clean7_comp = clean7[clean7['Tiến độ'] == 'Xong']
clean7_canc = clean7[clean7['Tiến độ'] == 'Đã hủy đơn']

# Inventory 7
df_dm7 = pd.read_csv("public_test/public_test/data/dev_007/danh_muc_hang.csv")
df_dm7['gv'] = df_dm7['Giá vốn'].apply(parse_money_d8)
df_dm7['tc'] = pd.to_numeric(df_dm7['Tồn cuối'], errors='coerce').fillna(0)
t1_results["q_77085d36e011"] = int(round((df_dm7['gv'] * df_dm7['tc']).sum()))

# Cancellations 7
t1_results["q_39f9f14db2a0"] = int(clean7_canc[(clean7_canc['dt'].dt.year == 2026) & (clean7_canc['dt'].dt.month == 2)]['Mã bill'].nunique())
t1_results["q_3cd196c4dc4d"] = int(clean7_canc[(clean7_canc['dt'].dt.year == 2026) & (clean7_canc['dt'].dt.month == 7)]['Mã bill'].nunique())
t1_results["q_4bb10819b3a3"] = int(clean7_canc[(clean7_canc['dt'].dt.year == 2025) & (clean7_canc['dt'].dt.month == 3)]['Mã bill'].nunique())

# Completed orders 7
t1_results["q_0f7d15097a8c"] = int(clean7_comp[(clean7_comp['dt'].dt.year == 2025) & (clean7_comp['dt'].dt.month.isin([7, 8, 9]))]['Mã bill'].nunique())
t1_results["q_3d519482d665"] = int(clean7_comp[clean7_comp['dt'] == '2026-04-10']['Mã bill'].nunique())

# Item/category 7
t1_results["q_d0c41c37777e"] = int(round(pd.to_numeric(clean7_comp[(clean7_comp['dt'].dt.year == 2026) & (clean7_comp['dt'].dt.month == 1) & (clean7_comp['norm_cat'] == 'chiên xào')]['Số lượng lẻ'], errors='coerce').sum()))
t1_results["q_6a52cddced60"] = int(round(clean7_comp[(clean7_comp['dt'].dt.year == 2026) & (clean7_comp['dt'].dt.month == 8) & (clean7_comp['norm_item'] == 'Sụn gà rang muối')]['clean_money'].sum()))
t1_results["q_6b6025944b9d"] = int(round(clean7_comp[(clean7_comp['dt'].dt.year == 2025) & (clean7_comp['dt'].dt.month == 7) & (clean7_comp['norm_item'] == 'Trứng chiên thịt bằm')]['clean_money'].sum()))

# Dates 7
jul26_daily7 = clean7_comp[(clean7_comp['dt'].dt.year == 2026) & (clean7_comp['dt'].dt.month == 7)].groupby('dt')['clean_money'].sum()
t1_results["q_99e67ed05dd8"] = jul26_daily7.idxmax().strftime("%Y-%m-%d")

jan26_daily7 = clean7_comp[(clean7_comp['dt'].dt.year == 2026) & (clean7_comp['dt'].dt.month == 1)].groupby('dt')['clean_money'].sum()
t1_results["q_e6ccb4744594"] = jan26_daily7.idxmax().strftime("%Y-%m-%d")

# dev_008
df_dm8 = pd.read_excel("public_test/public_test/data/dev_008/DanhMucHang.xlsx")
df_dm8['gv'] = df_dm8['Giá vốn'].apply(parse_money_d8)
df_dm8['tt'] = pd.to_numeric(df_dm8['Tồn thực'], errors='coerce').fillna(0)
t1_results["q_78b932b4a560"] = int(round((df_dm8['gv'] * df_dm8['tt']).sum()))

df_h1 = pd.read_excel("public_test/public_test/data/dev_008/ChiTietHoaDon_1.xlsx")
clean8_1 = df_h1[df_h1['Bill'].notna() & df_h1['Bill'].astype(str).str.startswith("ORD")].copy()
clean8_1['dt'] = pd.to_datetime(clean8_1['Ngày xuất'], format="%d/%m/%Y", errors='coerce')
clean8_1['clean_tong_tien'] = clean8_1['Tong tien'].apply(parse_money_d8)
comp_statuses = ['đã lấy', 'Thành công', 'đã xong']
clean8_1_comp = clean8_1[clean8_1['TT đơn'].isin(comp_statuses)]

df_h2 = pd.read_excel("public_test/public_test/data/dev_008/ChiTietHoaDon_2.xlsx")
clean8_2 = df_h2[df_h2['Bill'].notna() & df_h2['Bill'].astype(str).str.startswith("ORD")].copy()
clean8_2['dt'] = pd.to_datetime(clean8_2['Ngày xuất'], format="%d/%m/%Y", errors='coerce')
clean8_2['clean_tong_tien'] = clean8_2['Tong tien'].apply(parse_money_d8)
clean8_2_comp = clean8_2[clean8_2['TT đơn'].isin(comp_statuses)]

t1_results["q_4df5a9b089cd"] = int(clean8_1_comp[(clean8_1_comp['dt'] >= '2025-01-01') & (clean8_1_comp['dt'] <= '2025-04-27')]['Bill'].nunique())
t1_results["q_16ec75d6c8a4"] = int(clean8_2_comp[(clean8_2_comp['dt'] >= '2026-01-01') & (clean8_2_comp['dt'] <= '2026-06-01')]['Bill'].nunique())

jan25_d8 = clean8_1_comp[(clean8_1_comp['dt'].dt.year == 2025) & (clean8_1_comp['dt'].dt.month == 1)].drop_duplicates(subset=['Bill'])
t1_results["q_4df64734eb4d"] = int((jan25_d8['clean_tong_tien'] >= 410000).sum())

jul25_d8 = clean8_1_comp[(clean8_1_comp['dt'].dt.year == 2025) & (clean8_1_comp['dt'].dt.month == 7)].drop_duplicates(subset=['Bill'])
t1_results["q_ffc8757f6b7d"] = int((jul25_d8['clean_tong_tien'] >= 1000000).sum())

may26_d8 = clean8_2_comp[(clean8_2_comp['dt'].dt.year == 2026) & (clean8_2_comp['dt'].dt.month == 5)].drop_duplicates(subset=['Bill'])
t1_results["q_0e72ff8aa98e"] = int((may26_d8['clean_tong_tien'] >= 1100000).sum())

apr25_daily8 = clean8_1_comp[(clean8_1_comp['dt'].dt.year == 2025) & (clean8_1_comp['dt'].dt.month == 4)].groupby('dt')['Thành tiền'].sum()
t1_results["q_5217c0d650c8"] = apr25_daily8.idxmax().strftime("%Y-%m-%d")

oct25_daily8 = clean8_1_comp[(clean8_1_comp['dt'].dt.year == 2025) & (clean8_1_comp['dt'].dt.month == 10)].groupby('dt')['Thành tiền'].sum()
t1_results["q_fa29edc5f8ab"] = oct25_daily8.idxmax().strftime("%Y-%m-%d")

print("Track 1 completed. Total computed:", len(t1_results))

# ========================================================
# TRACK 2: DECOUPLED STREAM TRACK
# ========================================================
print("\n--- RUNNING TRACK 2: DECOUPLED STREAM ITERATOR ---")
t2_results = {}

# 1. dev_007 Inventory via csv.DictReader
with open("public_test/public_test/data/dev_007/danh_muc_hang.csv", "r", encoding="utf-8") as f:
    reader = csv.DictReader(f)
    val_inv = 0.0
    for r in reader:
        gv = parse_money_d8(r.get("Giá vốn", 0))
        tc = float(r.get("Tồn cuối", 0) or 0)
        val_inv += gv * tc
    t2_results["q_77085d36e011"] = int(round(val_inv))

# 2. dev_007 Transactions via csv.DictReader
feb26_canc_bills = set()
jul26_canc_bills = set()
mar25_canc_bills = set()
q3_25_comp_bills = set()
day_2026_04_10_bills = set()
chien_xao_qty = 0.0
sun_ga_sales = 0.0
trung_chien_sales = 0.0
daily_jul26_sales = {}
daily_jan26_sales = {}

with open("public_test/public_test/data/dev_007/chi_tiet_hoa_don.csv", "r", encoding="utf-8") as f:
    reader = csv.DictReader(f)
    for r in reader:
        bill = (r.get("Mã bill") or "").strip()
        if not bill or not bill.startswith("ORD"):
            continue
        
        raw_date = (r.get("Ngày giao dịch") or "").strip()
        if not raw_date:
            continue
        parts = raw_date.split("/")
        if len(parts) != 3:
            continue
        day, month, year = int(parts[0]), int(parts[1]), int(parts[2])
        iso_date = f"{year:04d}-{month:02d}-{day:02d}"
        
        status = (r.get("Tiến độ") or "").strip()
        item = re.sub(r'\s+', ' ', (r.get("Mặt hàng") or "").strip())
        cat = re.sub(r'\s+', ' ', (r.get("Phân loại") or "").strip().lower())
        money = parse_money_d7(r.get("Thành tiền"))
        qty = float(r.get("Số lượng lẻ") or 0) if r.get("Số lượng lẻ") else 0.0
        
        # Cancellations
        if status == "Đã hủy đơn":
            if year == 2026 and month == 2:
                feb26_canc_bills.add(bill)
            elif year == 2026 and month == 7:
                jul26_canc_bills.add(bill)
            elif year == 2025 and month == 3:
                mar25_canc_bills.add(bill)
                
        # Completed
        elif status == "Xong":
            if year == 2025 and month in [7, 8, 9]:
                q3_25_comp_bills.add(bill)
            if iso_date == "2026-04-10":
                day_2026_04_10_bills.add(bill)
            if year == 2026 and month == 1 and cat == "chiên xào":
                chien_xao_qty += qty
            if year == 2026 and month == 8 and item == "Sụn gà rang muối":
                sun_ga_sales += money
            if year == 2025 and month == 7 and item == "Trứng chiên thịt bằm":
                trung_chien_sales += money
            if year == 2026 and month == 7:
                daily_jul26_sales[iso_date] = daily_jul26_sales.get(iso_date, 0.0) + money
            if year == 2026 and month == 1:
                daily_jan26_sales[iso_date] = daily_jan26_sales.get(iso_date, 0.0) + money

t2_results["q_39f9f14db2a0"] = len(feb26_canc_bills)
t2_results["q_3cd196c4dc4d"] = len(jul26_canc_bills)
t2_results["q_4bb10819b3a3"] = len(mar25_canc_bills)
t2_results["q_0f7d15097a8c"] = len(q3_25_comp_bills)
t2_results["q_3d519482d665"] = len(day_2026_04_10_bills)
t2_results["q_d0c41c37777e"] = int(round(chien_xao_qty))
t2_results["q_6a52cddced60"] = int(round(sun_ga_sales))
t2_results["q_6b6025944b9d"] = int(round(trung_chien_sales))
t2_results["q_99e67ed05dd8"] = max(daily_jul26_sales.items(), key=lambda x: x[1])[0]
t2_results["q_e6ccb4744594"] = max(daily_jan26_sales.items(), key=lambda x: x[1])[0]

# 3. dev_008 via openpyxl read_only stream
wb_dm = openpyxl.load_workbook("public_test/public_test/data/dev_008/DanhMucHang.xlsx", read_only=True)
ws_dm = wb_dm.active
rows_dm = ws_dm.iter_rows(values_only=True)
header_dm = next(rows_dm)
col_gv = header_dm.index("Giá vốn")
col_tt = header_dm.index("Tồn thực")
val_inv_d8 = 0.0
for row in rows_dm:
    gv = parse_money_d8(row[col_gv])
    tt = float(row[col_tt] or 0)
    val_inv_d8 += gv * tt
wb_dm.close()
t2_results["q_78b932b4a560"] = int(round(val_inv_d8))

# H1 openpyxl stream
wb1 = openpyxl.load_workbook("public_test/public_test/data/dev_008/ChiTietHoaDon_1.xlsx", read_only=True)
ws1 = wb1.active
rows1 = ws1.iter_rows(values_only=True)
header1 = next(rows1)
col_bill = header1.index("Bill")
col_status = header1.index("TT đơn")
col_date = header1.index("Ngày xuất")
col_money = header1.index("Thành tiền")
col_tong = header1.index("Tong tien")

ytd25_bills = set()
jan25_bills_410k = {}
jul25_bills_1m = {}
daily_apr25_sales = {}
daily_oct25_sales = {}

for row in rows1:
    bill = str(row[col_bill] or "").strip()
    if not bill or not bill.startswith("ORD"):
        continue
    status = str(row[col_status] or "").strip()
    if status not in comp_statuses:
        continue
    raw_date = str(row[col_date] or "").strip()
    if not raw_date:
        continue
    parts = raw_date.split("/")
    if len(parts) != 3:
        continue
    day, month, year = int(parts[0]), int(parts[1]), int(parts[2])
    iso_date = f"{year:04d}-{month:02d}-{day:02d}"
    
    money = float(row[col_money] or 0)
    tong_tien = parse_money_d8(row[col_tong])
    
    if "2025-01-01" <= iso_date <= "2025-04-27":
        ytd25_bills.add(bill)
    if year == 2025 and month == 1:
        jan25_bills_410k[bill] = tong_tien
    if year == 2025 and month == 7:
        jul25_bills_1m[bill] = tong_tien
    if year == 2025 and month == 4:
        daily_apr25_sales[iso_date] = daily_apr25_sales.get(iso_date, 0.0) + money
    if year == 2025 and month == 10:
        daily_oct25_sales[iso_date] = daily_oct25_sales.get(iso_date, 0.0) + money
wb1.close()

t2_results["q_4df5a9b089cd"] = len(ytd25_bills)
t2_results["q_4df64734eb4d"] = sum(1 for v in jan25_bills_410k.values() if v >= 410000)
t2_results["q_ffc8757f6b7d"] = sum(1 for v in jul25_bills_1m.values() if v >= 1000000)
t2_results["q_5217c0d650c8"] = max(daily_apr25_sales.items(), key=lambda x: x[1])[0]
t2_results["q_fa29edc5f8ab"] = max(daily_oct25_sales.items(), key=lambda x: x[1])[0]

# H2 openpyxl stream
wb2 = openpyxl.load_workbook("public_test/public_test/data/dev_008/ChiTietHoaDon_2.xlsx", read_only=True)
ws2 = wb2.active
rows2 = ws2.iter_rows(values_only=True)
header2 = next(rows2)
col_bill2 = header2.index("Bill")
col_status2 = header2.index("TT đơn")
col_date2 = header2.index("Ngày xuất")
col_tong2 = header2.index("Tong tien")

ytd26_bills = set()
may26_bills_1m1 = {}

for row in rows2:
    bill = str(row[col_bill2] or "").strip()
    if not bill or not bill.startswith("ORD"):
        continue
    status = str(row[col_status2] or "").strip()
    if status not in comp_statuses:
        continue
    raw_date = str(row[col_date2] or "").strip()
    if not raw_date:
        continue
    parts = raw_date.split("/")
    if len(parts) != 3:
        continue
    day, month, year = int(parts[0]), int(parts[1]), int(parts[2])
    iso_date = f"{year:04d}-{month:02d}-{day:02d}"
    tong_tien = parse_money_d8(row[col_tong2])
    
    if "2026-01-01" <= iso_date <= "2026-06-01":
        ytd26_bills.add(bill)
    if year == 2026 and month == 5:
        may26_bills_1m1[bill] = tong_tien
wb2.close()

t2_results["q_16ec75d6c8a4"] = len(ytd26_bills)
t2_results["q_0e72ff8aa98e"] = sum(1 for v in may26_bills_1m1.values() if v >= 1100000)

print("Track 2 completed. Total computed:", len(t2_results))

# ========================================================
# COMPARISON & VALIDATION REPORT
# ========================================================
print("\n=== COMPARISON BETWEEN TRACK 1 AND TRACK 2 ===")
validation_records = []
all_matched = True

for q_id in sorted(t1_results.keys()):
    v1 = t1_results[q_id]
    v2 = t2_results.get(q_id)
    match = (v1 == v2)
    if not match:
        all_matched = False
    print(f"[{q_id}]: Track 1 = {v1} | Track 2 = {v2} | Match: {match}")
    validation_records.append({
        "question_id": q_id,
        "track1_pandas": str(v1),
        "track2_stream": str(v2),
        "agreement": match,
        "verified_answer": str(v1) if match else "DISCREPANCY"
    })

pd.DataFrame(validation_records).to_csv("reports/v2_5/INDEPENDENT_VALIDATION.csv", index=False, encoding="utf-8")
print("\nOverall Dual-Track Verification:", "PERFECT 100% AGREEMENT" if all_matched else "FAILED")

