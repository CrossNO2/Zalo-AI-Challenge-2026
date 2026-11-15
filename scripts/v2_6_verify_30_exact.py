import sys
import openpyxl
import pandas as pd
import re
from datetime import datetime

sys.stdout.reconfigure(encoding="utf-8")

def parse_money(val):
    if pd.isna(val) or val is None: return 0.0
    s = str(val).strip().lower().replace("d", "").replace("đ", "").strip()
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

p_sx = "public_test/public_test/data/dev_012/SoSuaXe.xlsx"
p_sb = "public_test/public_test/data/dev_014/SoBanHang.xlsx"
p_no = "public_test/public_test/data/dev_014/SoNo.xlsx"
p_tmc = "public_test/public_test/data/dev_014/ThuMayCu.xlsx"

# ========================================================
# TRACK 1: PANDAS ENGINE
# ========================================================
t1 = {}

# --- dev_012 (19 questions) ---
df_sx_t2_26 = pd.read_excel(p_sx, sheet_name="T2-2026", header=1)
t1["q_4067c5f50ef7"] = int(len(df_sx_t2_26))

df_sx_t8_26 = pd.read_excel(p_sx, sheet_name="T8-2026", header=1)
t1["q_2e00e336cad2"] = int(len(df_sx_t8_26))

q2_sheets = ["T4-2026", "T5-2026", "T6-2026"]
cnt_bh_q2 = 0
for s in q2_sheets:
    df_s = pd.read_excel(p_sx, sheet_name=s, header=1)
    cnt_bh_q2 += int(df_s['Ghi chú'].astype(str).str.lower().str.contains("bảo hành").sum())
t1["q_c803650fe803"] = cnt_bh_q2

df_sx_t8_25 = pd.read_excel(p_sx, sheet_name="T8-2025", header=1)
t1["q_33cb3a334a80"] = int(df_sx_t8_25['Thợ'].astype(str).str.contains(r"(?i)đạt").sum())

df_sx_t5_26 = pd.read_excel(p_sx, sheet_name="T5-2026", header=1)
t1["q_82711851c76a"] = int(df_sx_t5_26['Thợ'].astype(str).str.contains(r"(?i)phúc").sum())

t1["q_9f2824253517"] = int(df_sx_t8_26['Thợ'].astype(str).str.contains(r"(?i)an").sum())

df_sx_t8_25['clean_tien'] = df_sx_t8_25['Tiền'].apply(parse_money)
phuc_sales_aug25 = df_sx_t8_25[df_sx_t8_25['Thợ'].astype(str).str.contains(r"(?i)phúc")]['clean_tien'].sum()
t1["q_027f5441831d"] = int(round(phuc_sales_aug25 * 0.28))

df_sx_t8_26['clean_tien'] = df_sx_t8_26['Tiền'].apply(parse_money)
an_sales_aug26 = df_sx_t8_26[df_sx_t8_26['Thợ'].astype(str).str.contains(r"(?i)an")]['clean_tien'].sum()
t1["q_06b7f437fcc4"] = int(round(an_sales_aug26))

df_sx_t4_26 = pd.read_excel(p_sx, sheet_name="T4-2026", header=1)
df_sx_t4_26['clean_tien'] = df_sx_t4_26['Tiền'].apply(parse_money)
duc_sales_apr26 = df_sx_t4_26[df_sx_t4_26['Thợ'].astype(str).str.contains(r"(?i)đức")]['clean_tien'].sum()
t1["q_b127103da0d2"] = int(round(duc_sales_apr26))

df_sx_t10_25 = pd.read_excel(p_sx, sheet_name="T10-2025", header=1)
df_sx_t10_25['clean_date'] = df_sx_t10_25['Ngày'].apply(parse_date)
df_sx_t10_25['clean_tien'] = df_sx_t10_25['Tiền'].apply(parse_money)
t1["q_3e6a7564332d"] = df_sx_t10_25.groupby('clean_date')['clean_tien'].sum().idxmax()

df_sx_t1_26 = pd.read_excel(p_sx, sheet_name="T1-2026", header=1)
df_sx_t1_26['clean_date'] = df_sx_t1_26['Ngày'].apply(parse_date)
df_sx_t1_26['clean_tien'] = df_sx_t1_26['Tiền'].apply(parse_money)
t1["q_4375c623b7c7"] = df_sx_t1_26.groupby('clean_date')['clean_tien'].sum().idxmax()

df_sx_t8_26['clean_date'] = df_sx_t8_26['Ngày'].apply(parse_date)
t1["q_4d15340145ad"] = df_sx_t8_26.groupby('clean_date')['clean_tien'].sum().idxmax()

df_sx_t2_26['clean_tien'] = df_sx_t2_26['Tiền'].apply(parse_money)
t1["q_31cad30c7e96"] = int(round(df_sx_t2_26['clean_tien'].sum()))

df_sx_t5_26['clean_tien'] = df_sx_t5_26['Tiền'].apply(parse_money)
t1["q_e4fd11ebbadf"] = int(round(df_sx_t5_26['clean_tien'].sum()))

q3_25_sheets = ["T7-2025", "T8-2025", "T9-2025"]
q3_25_rev = 0
for s in q3_25_sheets:
    df_s = pd.read_excel(p_sx, sheet_name=s, header=1)
    q3_25_rev += df_s['Tiền'].apply(parse_money).sum()
t1["q_508b7320c153"] = int(round(q3_25_rev))

q2_26_sheets = ["T4-2026", "T5-2026", "T6-2026"]
q2_26_rev = 0
for s in q2_26_sheets:
    df_s = pd.read_excel(p_sx, sheet_name=s, header=1)
    q2_26_rev += df_s['Tiền'].apply(parse_money).sum()
t1["q_2536e243a16c"] = int(round(q2_26_rev))

df_sx_t11_25 = pd.read_excel(p_sx, sheet_name="T11-2025", header=1)
df_sx_t11_25['clean_date'] = df_sx_t11_25['Ngày'].apply(parse_date)
df_sx_t11_25['clean_tien'] = df_sx_t11_25['Tiền'].apply(parse_money)
t1["q_40a6843b2c37"] = int(round(df_sx_t11_25[df_sx_t11_25['clean_date'] == "2025-11-05"]['clean_tien'].sum()))

t1["q_79b2abb21862"] = int(round(df_sx_t10_25[df_sx_t10_25['clean_date'] == "2025-10-04"]['clean_tien'].sum()))
t1["q_78126a171991"] = int(round(df_sx_t10_25[df_sx_t10_25['clean_date'] == "2025-10-17"]['clean_tien'].sum()))

# --- dev_014 (11 questions) ---
df_sb_bh = pd.read_excel(p_no, sheet_name="Bảo hành")
df_sb_bh['clean_date'] = df_sb_bh['Ngày nhận'].apply(parse_date)
df_sb_bh['dt'] = pd.to_datetime(df_sb_bh['clean_date'], errors='coerce')
t1["q_5a9e0b8dce13"] = int(len(df_sb_bh[(df_sb_bh['dt'].dt.year == 2026) & (df_sb_bh['dt'].dt.month.isin([1, 2, 3]))]))
t1["q_a883b37bc197"] = int(len(df_sb_bh[(df_sb_bh['dt'].dt.year == 2025) & (df_sb_bh['dt'].dt.month.isin([10, 11, 12]))]))

df_tmc = pd.read_excel(p_tmc)
df_tmc['clean_date'] = df_tmc['Ngày'].apply(parse_date)
df_tmc['dt'] = pd.to_datetime(df_tmc['clean_date'], errors='coerce')
df_tmc['clean_gia_thu'] = df_tmc['Giá thu'].apply(parse_money)
t1["q_86a32a09633a"] = int(round(df_tmc[(df_tmc['dt'].dt.year == 2025) & (df_tmc['dt'].dt.month == 8)]['clean_gia_thu'].sum()))
t1["q_1019063a351e"] = int(round(df_tmc[(df_tmc['dt'].dt.year == 2026) & (df_tmc['dt'].dt.month == 2)]['clean_gia_thu'].sum()))
t1["q_0b854610073b"] = int(round(df_tmc[(df_tmc['dt'].dt.year == 2025) & (df_tmc['dt'].dt.month == 9)]['clean_gia_thu'].sum()))

df_sb_t1_26 = pd.read_excel(p_sb, sheet_name="T1-2026", header=1)
df_sb_t1_26['clean_sl'] = pd.to_numeric(df_sb_t1_26['SL'], errors='coerce').fillna(1)
t1["q_e4fc0d18d409"] = int(df_sb_t1_26[df_sb_t1_26['Hàng'].astype(str).str.contains(r"(?i)redmi\s*note\s*14")]['clean_sl'].sum())
t1["q_b6abccb6b3cb"] = int(df_sb_t1_26[df_sb_t1_26['Hàng'].astype(str).str.contains(r"(?i)ốp lưng silicon iphone")]['clean_sl'].sum())

df_sb_t12_25 = pd.read_excel(p_sb, sheet_name="T12-2025", header=1)
df_sb_t12_25['clean_kt'] = df_sb_t12_25['Khách trả'].apply(parse_money)
t1["q_763243ad81fd"] = int(round(df_sb_t12_25.drop_duplicates(subset=['STT'])['clean_kt'].sum()))

df_sb_t9_26 = pd.read_excel(p_sb, sheet_name="T9-2026", header=1)
df_sb_t9_26['clean_kt'] = df_sb_t9_26['Khách trả'].apply(parse_money)
t1["q_78b9ca050ca1"] = int(round(df_sb_t9_26.drop_duplicates(subset=['STT'])['clean_kt'].sum()))

# q_32b653051a42 & q_3fb7bbc8ec8a:
df_gt = pd.read_excel(p_sb, sheet_name="Ghi tắt")
gt_map = dict(zip(df_gt['Ghi tắt'].str.strip(), df_gt['Loại'].str.strip()))
name_map = dict(zip(df_gt['Tên hàng'].str.strip(), df_gt['Loại'].str.strip()))

def get_loai(item_name):
    s = str(item_name).strip()
    if s in gt_map: return gt_map[s]
    if s in name_map: return name_map[s]
    sl = s.lower()
    if 'cũ' in sl or 'cu' in sl: return 'máy cũ'
    if any(k in sl for k in ['cáp', 'sạc', 'dây', 'giá đỡ', 'kính', 'dán', 'pin', 'tai nghe', 'ốp']): return 'phụ kiện'
    return 'máy mới'

df_sb_t8_25 = pd.read_excel(p_sb, sheet_name="T8-2025", header=1)
df_sb_t8_25['loai'] = df_sb_t8_25['Hàng'].apply(get_loai)
df_sb_t8_25['clean_sl'] = pd.to_numeric(df_sb_t8_25['SL'], errors='coerce').fillna(1)
t1["q_32b653051a42"] = int(round(df_sb_t8_25[df_sb_t8_25['loai'] == 'máy cũ']['clean_sl'].sum()))
t1["q_3fb7bbc8ec8a"] = int(round(df_sb_t8_25[df_sb_t8_25['loai'].isin(['máy cũ', 'máy mới'])]['clean_sl'].sum()))

# ========================================================
# TRACK 2: DECOUPLED OPENPYXL STREAM ITERATOR
# ========================================================
t2 = {}

def stream_sosua_sheet(sname):
    wb = openpyxl.load_workbook(p_sx, read_only=True, data_only=True)
    ws = wb[sname]
    rows = ws.iter_rows(values_only=True)
    header1 = next(rows) # skip row 0
    header2 = next(rows) # row 1 is header
    data = []
    for r in rows:
        if not r or all(v is None for v in r): continue
        dt = parse_date(r[0] if len(r) > 0 else None)
        tho = str(r[3] if len(r) > 3 else "")
        tien = parse_money(r[4] if len(r) > 4 else None)
        note = str(r[5] if len(r) > 5 else "")
        data.append({"ngay": dt, "tho": tho, "tien": tien, "note": note})
    wb.close()
    return data

t2_t2_26 = stream_sosua_sheet("T2-2026")
t2["q_4067c5f50ef7"] = len(t2_t2_26)

t2_t8_26 = stream_sosua_sheet("T8-2026")
t2["q_2e00e336cad2"] = len(t2_t8_26)

q2_cnt_bh = 0
for sname in ["T4-2026", "T5-2026", "T6-2026"]:
    for r in stream_sosua_sheet(sname):
        if "bảo hành" in r["note"].lower():
            q2_cnt_bh += 1
t2["q_c803650fe803"] = q2_cnt_bh

t2_t8_25 = stream_sosua_sheet("T8-2025")
t2["q_33cb3a334a80"] = sum(1 for r in t2_t8_25 if re.search(r"(?i)đạt", r["tho"]))

t2_t5_26 = stream_sosua_sheet("T5-2026")
t2["q_82711851c76a"] = sum(1 for r in t2_t5_26 if re.search(r"(?i)phúc", r["tho"]))
t2["q_9f2824253517"] = sum(1 for r in t2_t8_26 if re.search(r"(?i)an", r["tho"]))

phuc_t8_25 = sum(r["tien"] for r in t2_t8_25 if re.search(r"(?i)phúc", r["tho"]))
t2["q_027f5441831d"] = int(round(phuc_t8_25 * 0.28))

an_t8_26 = sum(r["tien"] for r in t2_t8_26 if re.search(r"(?i)an", r["tho"]))
t2["q_06b7f437fcc4"] = int(round(an_t8_26))

t2_t4_26 = stream_sosua_sheet("T4-2026")
duc_t4_26 = sum(r["tien"] for r in t2_t4_26 if re.search(r"(?i)đức", r["tho"]))
t2["q_b127103da0d2"] = int(round(duc_t4_26))

t2_t10_25 = stream_sosua_sheet("T10-2025")
daily_t10_25 = {}
for r in t2_t10_25:
    if r["ngay"]:
        daily_t10_25[r["ngay"]] = daily_t10_25.get(r["ngay"], 0.0) + r["tien"]
t2["q_3e6a7564332d"] = max(daily_t10_25.items(), key=lambda k: k[1])[0]

t2_t1_26 = stream_sosua_sheet("T1-2026")
daily_t1_26 = {}
for r in t2_t1_26:
    if r["ngay"]:
        daily_t1_26[r["ngay"]] = daily_t1_26.get(r["ngay"], 0.0) + r["tien"]
t2["q_4375c623b7c7"] = max(daily_t1_26.items(), key=lambda k: k[1])[0]

daily_t8_26 = {}
for r in t2_t8_26:
    if r["ngay"]:
        daily_t8_26[r["ngay"]] = daily_t8_26.get(r["ngay"], 0.0) + r["tien"]
t2["q_4d15340145ad"] = max(daily_t8_26.items(), key=lambda k: k[1])[0]

t2["q_31cad30c7e96"] = int(round(sum(r["tien"] for r in t2_t2_26)))
t2["q_e4fd11ebbadf"] = int(round(sum(r["tien"] for r in t2_t5_26)))

rev_q3_25 = 0.0
for sname in ["T7-2025", "T8-2025", "T9-2025"]:
    rev_q3_25 += sum(r["tien"] for r in stream_sosua_sheet(sname))
t2["q_508b7320c153"] = int(round(rev_q3_25))

rev_q2_26 = 0.0
for sname in ["T4-2026", "T5-2026", "T6-2026"]:
    rev_q2_26 += sum(r["tien"] for r in stream_sosua_sheet(sname))
t2["q_2536e243a16c"] = int(round(rev_q2_26))

t2_t11_25 = stream_sosua_sheet("T11-2025")
t2["q_40a6843b2c37"] = int(round(sum(r["tien"] for r in t2_t11_25 if r["ngay"] == "2025-11-05")))
t2["q_79b2abb21862"] = int(round(sum(r["tien"] for r in t2_t10_25 if r["ngay"] == "2025-10-04")))
t2["q_78126a171991"] = int(round(sum(r["tien"] for r in t2_t10_25 if r["ngay"] == "2025-10-17")))

# Stream dev_014
wb_sb = openpyxl.load_workbook(p_sb, read_only=True, data_only=True)
def stream_soban_sheet(sname):
    ws = wb_sb[sname]
    rows = ws.iter_rows(values_only=True)
    next(rows) # skip row 0
    next(rows) # row 1 is header
    data = []
    for r in rows:
        if not r or all(v is None for v in r): continue
        dt = parse_date(r[0] if len(r) > 0 else None)
        stt = r[1] if len(r) > 1 else None
        hang = str(r[3] if len(r) > 3 else "")
        sl = float(r[5]) if len(r) > 5 and r[5] is not None and str(r[5]).strip() != "" else 1.0
        kt = parse_money(r[9] if len(r) > 9 else None)
        data.append({"ngay": dt, "stt": stt, "hang": hang, "sl": sl, "kt": kt})
    return data

t2_sb_t1_26 = stream_soban_sheet("T1-2026")
t2["q_e4fc0d18d409"] = int(sum(x["sl"] for x in t2_sb_t1_26 if re.search(r"(?i)redmi\s*note\s*14", x["hang"])))
t2["q_b6abccb6b3cb"] = int(sum(x["sl"] for x in t2_sb_t1_26 if re.search(r"(?i)ốp lưng silicon iphone", x["hang"])))

t2_sb_t12_25 = stream_soban_sheet("T12-2025")
seen_stt_t12 = set()
kt_t12 = 0.0
for x in t2_sb_t12_25:
    if x["stt"] not in seen_stt_t12:
        seen_stt_t12.add(x["stt"])
        kt_t12 += x["kt"]
t2["q_763243ad81fd"] = int(round(kt_t12))

t2_sb_t9_26 = stream_soban_sheet("T9-2026")
seen_stt_t9_26 = set()
kt_t9_26 = 0.0
for x in t2_sb_t9_26:
    if x["stt"] not in seen_stt_t9_26:
        seen_stt_t9_26.add(x["stt"])
        kt_t9_26 += x["kt"]
t2["q_78b9ca050ca1"] = int(round(kt_t9_26))

t2_sb_t8_25 = stream_soban_sheet("T8-2025")
sl_may_cu_t8 = 0.0
sl_may_all_t8 = 0.0
for x in t2_sb_t8_25:
    loai = get_loai(x["hang"])
    if loai == 'máy cũ':
        sl_may_cu_t8 += x["sl"]
        sl_may_all_t8 += x["sl"]
    elif loai == 'máy mới':
        sl_may_all_t8 += x["sl"]
t2["q_32b653051a42"] = int(round(sl_may_cu_t8))
t2["q_3fb7bbc8ec8a"] = int(round(sl_may_all_t8))
wb_sb.close()

# Stream SoNo.xlsx Bảo hành
wb_no = openpyxl.load_workbook(p_no, read_only=True, data_only=True)
ws_bh = wb_no["Bảo hành"]
rows_bh = ws_bh.iter_rows(values_only=True)
next(rows_bh) # header
q1_26_bh = 0
q4_25_bh = 0
for r in rows_bh:
    if not r or all(v is None for v in r): continue
    d_str = parse_date(r[0] if len(r) > 0 else None)
    if d_str:
        yr = int(d_str[:4])
        mo = int(d_str[5:7])
        if yr == 2026 and mo in [1, 2, 3]: q1_26_bh += 1
        elif yr == 2025 and mo in [10, 11, 12]: q4_25_bh += 1
wb_no.close()
t2["q_5a9e0b8dce13"] = q1_26_bh
t2["q_a883b37bc197"] = q4_25_bh

# Stream ThuMayCu.xlsx
wb_tmc = openpyxl.load_workbook(p_tmc, read_only=True, data_only=True)
ws_tmc = wb_tmc.active
rows_tmc = ws_tmc.iter_rows(values_only=True)
next(rows_tmc) # header
aug25_tmc_money = 0.0
feb26_tmc_money = 0.0
sep25_tmc_money = 0.0
for r in rows_tmc:
    if not r or all(v is None for v in r): continue
    d_str = parse_date(r[0] if len(r) > 0 else None)
    gt = parse_money(r[6] if len(r) > 6 else None)
    if d_str:
        yr = int(d_str[:4])
        mo = int(d_str[5:7])
        if yr == 2025 and mo == 8: aug25_tmc_money += gt
        elif yr == 2026 and mo == 2: feb26_tmc_money += gt
        elif yr == 2025 and mo == 9: sep25_tmc_money += gt
wb_tmc.close()
t2["q_86a32a09633a"] = int(round(aug25_tmc_money))
t2["q_1019063a351e"] = int(round(feb26_tmc_money))
t2["q_0b854610073b"] = int(round(sep25_tmc_money))

# ========================================================
# COMPARISON & AGREEMENT GATE
# ========================================================
print(f"Total Track 1 questions: {len(t1)}")
print(f"Total Track 2 questions: {len(t2)}")
assert len(t1) == 30 and len(t2) == 30, "Counts mismatch!"

records = []
agreed = 0
for qid in sorted(t1.keys()):
    v1 = t1[qid]
    v2 = t2[qid]
    is_match = (str(v1) == str(v2))
    if is_match: agreed += 1
    print(f"[{'PASS' if is_match else 'FAIL'}] {qid}: T1={v1} | T2={v2}")
    records.append({
        "question_id": qid,
        "track1_pandas": v1,
        "track2_stream": v2,
        "agreement": is_match,
        "verified_answer": v1
    })

print(f"\nFinal Agreement Rate: {agreed}/30 ({agreed/30*100:.2f}%)")
assert agreed == 30, "Not all questions agreed!"

df_out = pd.DataFrame(records)
df_out.to_csv("reports/v2_6/INDEPENDENT_VALIDATION.csv", index=False)
print("Updated reports/v2_6/INDEPENDENT_VALIDATION.csv with 30 confirmed questions!")
