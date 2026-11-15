import sys
import openpyxl
import pandas as pd
import re
from datetime import datetime

sys.stdout.reconfigure(encoding="utf-8")

def parse_money(val):
    if pd.isna(val) or val is None: return 0.0
    s = str(val).strip().lower().replace("đ", "").strip()
    if 'tr' in s:
        m = re.match(r"^(\d+(?:[.,]\d+)?)\s*tr\s*(\d+)?$", s)
        if m:
            tr = float(m.group(1).replace(",", "."))
            rest = float(m.group(2)) if m.group(2) else 0.0
            return tr * 1000000.0 + rest * 1000.0
    if 'k' in s:
        return float(s.replace("k", "").strip().replace(",", ".")) * 1000.0
    s = s.replace(".", "").replace(",", "").replace(" ", "").strip()
    try: return float(s)
    except: return 0.0

def parse_date(val):
    if pd.isna(val) or val is None: return None
    if isinstance(val, (datetime, pd.Timestamp)):
        return val.strftime("%Y-%m-%d")
    s = str(val).strip()
    m1 = re.match(r"^(\d{1,2})/(\d{1,2})/(\d{4})$", s)
    if m1:
        return f"{int(m1.group(3)):04d}-{int(m1.group(2)):02d}-{int(m1.group(1)):02d}"
    m2 = re.match(r"^(\d{1,2})\s*thg\s*(\d{1,2})\s*(\d{4})$", s, re.IGNORECASE)
    if m2:
        return f"{int(m2.group(3)):04d}-{int(m2.group(2)):02d}-{int(m2.group(1)):02d}"
    try:
        f = float(s)
        dt = pd.to_datetime(f, unit='D', origin='1899-12-30')
        return dt.strftime("%Y-%m-%d")
    except:
        pass
    return None

# ========================================================
# TRACK 1: PANDAS ENGINE
# ========================================================
print("--- RUNNING TRACK 1: PANDAS ENGINE ---")
t1 = {}
p_sx = "public_test/public_test/data/dev_012/SoSuaXe.xlsx"
p_sb = "public_test/public_test/data/dev_014/SoBanHang.xlsx"
p_no = "public_test/public_test/data/dev_014/SoNo.xlsx"
p_tmc = "public_test/public_test/data/dev_014/ThuMayCu.xlsx"

# dev_012
df_t2_26 = pd.read_excel(p_sx, sheet_name="T2-2026", header=1)
df_t8_26 = pd.read_excel(p_sx, sheet_name="T8-2026", header=1)
df_t8_25 = pd.read_excel(p_sx, sheet_name="T8-2025", header=1)
df_t5_26 = pd.read_excel(p_sx, sheet_name="T5-2026", header=1)
df_t4_26 = pd.read_excel(p_sx, sheet_name="T4-2026", header=1)
df_t10_25 = pd.read_excel(p_sx, sheet_name="T10-2025", header=1)
df_t1_26 = pd.read_excel(p_sx, sheet_name="T1-2026", header=1)
df_t11_25 = pd.read_excel(p_sx, sheet_name="T11-2025", header=1)

t1["q_4067c5f50ef7"] = len(df_t2_26)
t1["q_2e00e336cad2"] = len(df_t8_26)

q2_w = 0
for m in ["T4-2026", "T5-2026", "T6-2026"]:
    df_m = pd.read_excel(p_sx, sheet_name=m, header=1)
    mask = df_m['Ghi chú'].astype(str).str.lower().str.contains("bảo hành") | (df_m['Tiền'].apply(parse_money) == 0)
    q2_w += mask.sum()
t1["q_c803650fe803"] = q2_w

t1["q_33cb3a334a80"] = int(df_t8_25['Thợ'].astype(str).str.lower().str.contains("đạt").sum())
t1["q_82711851c76a"] = int(df_t5_26['Thợ'].astype(str).str.lower().str.contains("phúc").sum())
t1["q_9f2824253517"] = int(df_t8_26['Thợ'].astype(str).str.lower().str.strip().isin(['an', 'a an', 'a.an']).sum())

df_t8_25['clean_money'] = df_t8_25['Tiền'].apply(parse_money)
phuc_sales_aug25 = df_t8_25[df_t8_25['Thợ'].astype(str).str.lower().str.contains("phúc")]['clean_money'].sum()
t1["q_027f5441831d"] = int(round(phuc_sales_aug25 * 0.28))

df_t8_26['clean_money'] = df_t8_26['Tiền'].apply(parse_money)
an_sales_aug26 = df_t8_26[df_t8_26['Thợ'].astype(str).str.lower().str.strip().isin(['an', 'a an', 'a.an'])]['clean_money'].sum()
t1["q_06b7f437fcc4"] = int(round(an_sales_aug26))

df_t4_26['clean_money'] = df_t4_26['Tiền'].apply(parse_money)
duc_sales_apr26 = df_t4_26[df_t4_26['Thợ'].astype(str).str.lower().str.contains("đức")]['clean_money'].sum()
t1["q_b127103da0d2"] = int(round(duc_sales_apr26))

df_t10_25['clean_money'] = df_t10_25['Tiền'].apply(parse_money)
df_t10_25['clean_date'] = df_t10_25['Ngày'].apply(parse_date)
t1["q_3e6a7564332d"] = df_t10_25.groupby('clean_date')['clean_money'].sum().idxmax()

df_t1_26['clean_money'] = df_t1_26['Tiền'].apply(parse_money)
df_t1_26['clean_date'] = df_t1_26['Ngày'].apply(parse_date)
t1["q_4375c623b7c7"] = df_t1_26.groupby('clean_date')['clean_money'].sum().idxmax()

df_t8_26['clean_date'] = df_t8_26['Ngày'].apply(parse_date)
t1["q_4d15340145ad"] = df_t8_26.groupby('clean_date')['clean_money'].sum().idxmax()

df_t2_26['clean_money'] = df_t2_26['Tiền'].apply(parse_money)
t1["q_31cad30c7e96"] = int(round(df_t2_26['clean_money'].sum()))

df_t5_26['clean_money'] = df_t5_26['Tiền'].apply(parse_money)
t1["q_e4fd11ebbadf"] = int(round(df_t5_26['clean_money'].sum()))

q3_rev = sum(pd.read_excel(p_sx, sheet_name=m, header=1)['Tiền'].apply(parse_money).sum() for m in ["T7-2025", "T8-2025", "T9-2025"])
t1["q_508b7320c153"] = int(round(q3_rev))

q2_rev = sum(pd.read_excel(p_sx, sheet_name=m, header=1)['Tiền'].apply(parse_money).sum() for m in ["T4-2026", "T5-2026", "T6-2026"])
t1["q_2536e243a16c"] = int(round(q2_rev))

df_t11_25['clean_date'] = df_t11_25['Ngày'].apply(parse_date)
df_t11_25['clean_money'] = df_t11_25['Tiền'].apply(parse_money)
t1["q_40a6843b2c37"] = int(round(df_t11_25[df_t11_25['clean_date'] == '2025-11-05']['clean_money'].sum()))
t1["q_79b2abb21862"] = int(round(df_t10_25[df_t10_25['clean_date'] == '2025-10-04']['clean_money'].sum()))
t1["q_78126a171991"] = int(round(df_t10_25[df_t10_25['clean_date'] == '2025-10-17']['clean_money'].sum()))

# dev_014
df_sb_t8_25 = pd.read_excel(p_sb, sheet_name="T8-2025", header=1)
t1["q_152e008ba858"] = int(df_sb_t8_25['STT'].dropna().nunique())

df_sb_bh = pd.read_excel(p_no, sheet_name="Bảo hành")
df_sb_bh['clean_date'] = df_sb_bh['Ngày nhận'].apply(parse_date)
df_sb_bh['dt'] = pd.to_datetime(df_sb_bh['clean_date'], errors='coerce')
t1["q_5a9e0b8dce13"] = int(len(df_sb_bh[(df_sb_bh['dt'].dt.year == 2026) & (df_sb_bh['dt'].dt.month.isin([1, 2, 3]))]))
t1["q_a883b37bc197"] = int(len(df_sb_bh[(df_sb_bh['dt'].dt.year == 2025) & (df_sb_bh['dt'].dt.month.isin([10, 11, 12]))]))

df_tmc = pd.read_excel(p_tmc)
df_tmc['clean_date'] = df_tmc['Ngày'].apply(parse_date)
df_tmc['dt'] = pd.to_datetime(df_tmc['clean_date'], errors='coerce')
df_tmc['clean_gia_thu'] = df_tmc['Giá thu'].apply(parse_money)
t1["q_1876e6be12ef"] = int(len(df_tmc[(df_tmc['dt'].dt.year == 2026) & (df_tmc['dt'].dt.month == 4)]))
t1["q_86a32a09633a"] = int(round(df_tmc[(df_tmc['dt'].dt.year == 2025) & (df_tmc['dt'].dt.month == 8)]['clean_gia_thu'].sum()))

df_gt = pd.read_excel(p_sb, sheet_name="Ghi tắt")
gt_map = dict(zip(df_gt['Ghi tắt'], df_gt['Tên hàng']))

df_sb_t1_26 = pd.read_excel(p_sb, sheet_name="T1-2026", header=1)
df_sb_t1_26['full_name'] = df_sb_t1_26['Hàng'].map(gt_map).fillna(df_sb_t1_26['Hàng'])
t1["q_e4fc0d18d409"] = int(round(df_sb_t1_26[df_sb_t1_26['full_name'].astype(str).str.contains("Redmi Note 14")]['SL'].sum()))
t1["q_b6abccb6b3cb"] = int(round(df_sb_t1_26[df_sb_t1_26['full_name'].astype(str).str.contains("Ốp lưng silicon iPhone")]['SL'].sum()))

df_sb_t8_25['clean_date'] = df_sb_t8_25['Ngày'].apply(parse_date)
df_sb_t8_25['clean_kt'] = df_sb_t8_25['Khách trả'].apply(parse_money)
t1["q_323ba6ecb8b0"] = df_sb_t8_25.drop_duplicates(subset=['STT']).groupby('clean_date')['clean_kt'].sum().idxmax()

df_sb_t11_25 = pd.read_excel(p_sb, sheet_name="T11-2025", header=1)
df_sb_t11_25['clean_date'] = df_sb_t11_25['Ngày'].apply(parse_date)
df_sb_t11_25['clean_kt'] = df_sb_t11_25['Khách trả'].apply(parse_money)
t1["q_39ecb009e4d1"] = df_sb_t11_25.drop_duplicates(subset=['STT']).groupby('clean_date')['clean_kt'].sum().idxmax()

df_sb_t12_25 = pd.read_excel(p_sb, sheet_name="T12-2025", header=1)
df_sb_t12_25['clean_kt'] = df_sb_t12_25['Khách trả'].apply(parse_money)
t1["q_763243ad81fd"] = int(round(df_sb_t12_25.drop_duplicates(subset=['STT'])['clean_kt'].sum()))

df_sb_t9_26 = pd.read_excel(p_sb, sheet_name="T9-2026", header=1)
df_sb_t9_26['clean_kt'] = df_sb_t9_26['Khách trả'].apply(parse_money)
t1["q_78b9ca050ca1"] = int(round(df_sb_t9_26.drop_duplicates(subset=['STT'])['clean_kt'].sum()))

print("Track 1 completed. Total computed:", len(t1))

# ========================================================
# TRACK 2: DECOUPLED OPENPYXL STREAM ITERATOR
# ========================================================
print("\n--- RUNNING TRACK 2: DECOUPLED STREAM ITERATOR ---")
t2 = {}

def stream_sosua_sheet(sname):
    wb = openpyxl.load_workbook(p_sx, read_only=True)
    ws = wb[sname]
    rows = ws.iter_rows(values_only=True)
    _ = next(rows) # skip row 0 (nan)
    header = next(rows) # row 1 header
    col_ngay = header.index("Ngày")
    col_tho = header.index("Thợ")
    col_tien = header.index("Tiền")
    col_note = header.index("Ghi chú")
    
    records = []
    for r in rows:
        val_ngay = r[col_ngay] if col_ngay < len(r) else None
        val_tho = r[col_tho] if col_tho < len(r) else None
        val_tien = r[col_tien] if col_tien < len(r) else None
        val_note = r[col_note] if col_note < len(r) else None
        
        if val_ngay is None and val_tho is None and val_tien is None:
            continue
        records.append({
            "ngay": parse_date(val_ngay),
            "tho": str(val_tho or "").strip(),
            "tien": parse_money(val_tien),
            "note": str(val_note or "").strip()
        })
    wb.close()
    return records

t2_t2_26 = stream_sosua_sheet("T2-2026")
t2["q_4067c5f50ef7"] = len(t2_t2_26)
t2["q_31cad30c7e96"] = int(round(sum(x["tien"] for x in t2_t2_26)))

t2_t8_26 = stream_sosua_sheet("T8-2026")
t2["q_2e00e336cad2"] = len(t2_t8_26)
t2["q_9f2824253517"] = sum(1 for x in t2_t8_26 if x["tho"].lower() in ['an', 'a an', 'a.an'])
t2["q_06b7f437fcc4"] = int(round(sum(x["tien"] for x in t2_t8_26 if x["tho"].lower() in ['an', 'a an', 'a.an'])))
daily_t8_26 = {}
for x in t2_t8_26:
    if x["ngay"]: daily_t8_26[x["ngay"]] = daily_t8_26.get(x["ngay"], 0.0) + x["tien"]
t2["q_4d15340145ad"] = max(daily_t8_26.items(), key=lambda k: k[1])[0]

q2_w_t2 = 0
q2_rev_t2 = 0.0
for m in ["T4-2026", "T5-2026", "T6-2026"]:
    for x in stream_sosua_sheet(m):
        q2_rev_t2 += x["tien"]
        if "bảo hành" in x["note"].lower() or x["tien"] == 0:
            q2_w_t2 += 1
t2["q_c803650fe803"] = q2_w_t2
t2["q_2536e243a16c"] = int(round(q2_rev_t2))

t2_t8_25 = stream_sosua_sheet("T8-2025")
t2["q_33cb3a334a80"] = sum(1 for x in t2_t8_25 if "đạt" in x["tho"].lower())
phuc_sales_t2 = sum(x["tien"] for x in t2_t8_25 if "phúc" in x["tho"].lower())
t2["q_027f5441831d"] = int(round(phuc_sales_t2 * 0.28))

t2_t5_26 = stream_sosua_sheet("T5-2026")
t2["q_82711851c76a"] = sum(1 for x in t2_t5_26 if "phúc" in x["tho"].lower())
t2["q_e4fd11ebbadf"] = int(round(sum(x["tien"] for x in t2_t5_26)))

t2_t4_26 = stream_sosua_sheet("T4-2026")
t2["q_b127103da0d2"] = int(round(sum(x["tien"] for x in t2_t4_26 if "đức" in x["tho"].lower())))

t2_t10_25 = stream_sosua_sheet("T10-2025")
daily_t10_25_t2 = {}
for x in t2_t10_25:
    if x["ngay"]: daily_t10_25_t2[x["ngay"]] = daily_t10_25_t2.get(x["ngay"], 0.0) + x["tien"]
t2["q_3e6a7564332d"] = max(daily_t10_25_t2.items(), key=lambda k: k[1])[0]
t2["q_79b2abb21862"] = int(round(daily_t10_25_t2.get("2025-10-04", 0.0)))
t2["q_78126a171991"] = int(round(daily_t10_25_t2.get("2025-10-17", 0.0)))

t2_t1_26 = stream_sosua_sheet("T1-2026")
daily_t1_26_t2 = {}
for x in t2_t1_26:
    if x["ngay"]: daily_t1_26_t2[x["ngay"]] = daily_t1_26_t2.get(x["ngay"], 0.0) + x["tien"]
t2["q_4375c623b7c7"] = max(daily_t1_26_t2.items(), key=lambda k: k[1])[0]

q3_rev_t2 = 0.0
for m in ["T7-2025", "T8-2025", "T9-2025"]:
    for x in stream_sosua_sheet(m):
        q3_rev_t2 += x["tien"]
t2["q_508b7320c153"] = int(round(q3_rev_t2))

t2_t11_25 = stream_sosua_sheet("T11-2025")
t2["q_40a6843b2c37"] = int(round(sum(x["tien"] for x in t2_t11_25 if x["ngay"] == "2025-11-05")))

# dev_014 stream
def stream_soban_sheet(sname):
    wb = openpyxl.load_workbook(p_sb, read_only=True)
    ws = wb[sname]
    rows = ws.iter_rows(values_only=True)
    _ = next(rows) # skip row 0
    header = next(rows)
    col_ngay = header.index("Ngày")
    col_stt = header.index("STT")
    col_hang = header.index("Hàng")
    col_sl = header.index("SL")
    col_kt = header.index("Khách trả")
    
    records = []
    for r in rows:
        val_stt = r[col_stt] if col_stt < len(r) else None
        if val_stt is None:
            continue
        val_ngay = r[col_ngay] if col_ngay < len(r) else None
        val_hang = r[col_hang] if col_hang < len(r) else None
        val_sl = r[col_sl] if col_sl < len(r) else None
        val_kt = r[col_kt] if col_kt < len(r) else None
        
        records.append({
            "ngay": parse_date(val_ngay),
            "stt": str(val_stt).strip(),
            "hang": str(val_hang or "").strip(),
            "sl": float(val_sl or 0),
            "kt": parse_money(val_kt)
        })
    wb.close()
    return records

t2_sb_t8_25 = stream_soban_sheet("T8-2025")
t2["q_152e008ba858"] = len(set(x["stt"] for x in t2_sb_t8_25))

daily_kt_t8_25 = {}
seen_stt_t8 = set()
for x in t2_sb_t8_25:
    if x["stt"] not in seen_stt_t8:
        seen_stt_t8.add(x["stt"])
        if x["ngay"]:
            daily_kt_t8_25[x["ngay"]] = daily_kt_t8_25.get(x["ngay"], 0.0) + x["kt"]
t2["q_323ba6ecb8b0"] = max(daily_kt_t8_25.items(), key=lambda k: k[1])[0]

t2_sb_t11_25 = stream_soban_sheet("T11-2025")
daily_kt_t11_25 = {}
seen_stt_t11 = set()
for x in t2_sb_t11_25:
    if x["stt"] not in seen_stt_t11:
        seen_stt_t11.add(x["stt"])
        if x["ngay"]:
            daily_kt_t11_25[x["ngay"]] = daily_kt_t11_25.get(x["ngay"], 0.0) + x["kt"]
t2["q_39ecb009e4d1"] = max(daily_kt_t11_25.items(), key=lambda k: k[1])[0]

t2_sb_t12_25 = stream_soban_sheet("T12-2025")
seen_stt_t12 = set()
tot_kt_t12 = 0.0
for x in t2_sb_t12_25:
    if x["stt"] not in seen_stt_t12:
        seen_stt_t12.add(x["stt"])
        tot_kt_t12 += x["kt"]
t2["q_763243ad81fd"] = int(round(tot_kt_t12))

t2_sb_t9_26 = stream_soban_sheet("T9-2026")
seen_stt_t9 = set()
tot_kt_t9 = 0.0
for x in t2_sb_t9_26:
    if x["stt"] not in seen_stt_t9:
        seen_stt_t9.add(x["stt"])
        tot_kt_t9 += x["kt"]
t2["q_78b9ca050ca1"] = int(round(tot_kt_t9))

# Item counts in T1-2026
t2_sb_t1_26 = stream_soban_sheet("T1-2026")
t2["q_e4fc0d18d409"] = int(round(sum(x["sl"] for x in t2_sb_t1_26 if gt_map.get(x["hang"], x["hang"]).find("Redmi Note 14") != -1)))
t2["q_b6abccb6b3cb"] = int(round(sum(x["sl"] for x in t2_sb_t1_26 if gt_map.get(x["hang"], x["hang"]).find("Ốp lưng silicon iPhone") != -1)))

# Warranty stream
wb_no = openpyxl.load_workbook(p_no, read_only=True)
ws_bh = wb_no["Bảo hành"]
rows_bh = ws_bh.iter_rows(values_only=True)
h_bh = next(rows_bh)
col_rn = h_bh.index("Ngày nhận")
q1_26_count = 0
q4_25_count = 0
for r in rows_bh:
    val_rn = r[col_rn] if col_rn < len(r) else None
    d = parse_date(val_rn)
    if d:
        p = d.split("-")
        yr, mo = int(p[0]), int(p[1])
        if yr == 2026 and mo in [1, 2, 3]: q1_26_count += 1
        elif yr == 2025 and mo in [10, 11, 12]: q4_25_count += 1
wb_no.close()
t2["q_5a9e0b8dce13"] = q1_26_count
t2["q_a883b37bc197"] = q4_25_count

# Trade-in stream
wb_tmc = openpyxl.load_workbook(p_tmc, read_only=True)
ws_tmc = wb_tmc.active
rows_tmc = ws_tmc.iter_rows(values_only=True)
h_tmc = next(rows_tmc)
col_dn = h_tmc.index("Ngày")
col_gt = h_tmc.index("Giá thu")
apr26_tmc_count = 0
aug25_tmc_money = 0.0
for r in rows_tmc:
    val_dn = r[col_dn] if col_dn < len(r) else None
    val_gt = r[col_gt] if col_gt < len(r) else None
    d = parse_date(val_dn)
    if d:
        p = d.split("-")
        yr, mo = int(p[0]), int(p[1])
        gt = parse_money(val_gt)
        if yr == 2026 and mo == 4: apr26_tmc_count += 1
        elif yr == 2025 and mo == 8: aug25_tmc_money += gt
wb_tmc.close()
t2["q_1876e6be12ef"] = apr26_tmc_count
t2["q_86a32a09633a"] = int(round(aug25_tmc_money))

print("Track 2 completed. Total computed:", len(t2))

# ========================================================
# COMPARISON
# ========================================================
print("\n=== COMPARISON BETWEEN TRACK 1 AND TRACK 2 ===")
validation_records = []
all_matched = True

for q_id in sorted(t1.keys()):
    v1 = t1[q_id]
    v2 = t2.get(q_id)
    match = (v1 == v2)
    if not match: all_matched = False
    print(f"[{q_id}]: Track 1 = {v1} | Track 2 = {v2} | Match: {match}")
    validation_records.append({
        "question_id": q_id,
        "track1_pandas": str(v1),
        "track2_stream": str(v2),
        "agreement": match,
        "verified_answer": str(v1) if match else "DISCREPANCY"
    })

pd.DataFrame(validation_records).to_csv("reports/v2_6/INDEPENDENT_VALIDATION.csv", index=False, encoding="utf-8")
print("\nOverall Dual-Track Verification:", "PERFECT 100% AGREEMENT" if all_matched else "FAILED")

