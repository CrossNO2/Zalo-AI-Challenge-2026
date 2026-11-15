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

def parse_date_d12(val, default_year=None, default_month=None):
    if pd.isna(val) or val is None: return None
    s = str(val).strip()
    # Check if Timestamp
    if isinstance(val, (datetime, pd.Timestamp)):
        return val.strftime("%Y-%m-%d")
    # '01/07/2025'
    m1 = re.match(r"^(\d{1,2})/(\d{1,2})/(\d{4})$", s)
    if m1:
        return f"{int(m1.group(3)):04d}-{int(m1.group(2)):02d}-{int(m1.group(1)):02d}"
    # '1 thg 7 2025' or '01 thg 07 2025'
    m2 = re.match(r"^(\d{1,2})\s*thg\s*(\d{1,2})\s*(\d{4})$", s, re.IGNORECASE)
    if m2:
        return f"{int(m2.group(3)):04d}-{int(m2.group(2)):02d}-{int(m2.group(1)):02d}"
    # Excel serial number
    try:
        f = float(s)
        dt = pd.to_datetime(f, unit='D', origin='1899-12-30')
        return dt.strftime("%Y-%m-%d")
    except:
        pass
    return None

print("=== TESTING DEV_012 QUERIES ===")
p_sx = "public_test/public_test/data/dev_012/SoSuaXe.xlsx"

# 1. q_4067c5f50ef7: "Th2/2026 tiệm lên bnhiu phiếu sửa xe?"
df_t2_26 = pd.read_excel(p_sx, sheet_name="T2-2026", header=1)
print("q_4067c5f50ef7 (dev_012 slips Feb 2026):", len(df_t2_26))

# 2. q_2e00e336cad2: "Tháng ni đếm phiếu sửa xe được mấy phiếu?" (as_of: 2026-08-31)
df_t8_26 = pd.read_excel(p_sx, sheet_name="T8-2026", header=1)
print("q_2e00e336cad2 (dev_012 slips Aug 2026):", len(df_t8_26))

# 3. q_c803650fe803: "Quý 2/2026 bnhiu nượt xe quay lại bảo hành?"
# Q2 2026 = T4-2026, T5-2026, T6-2026
q2_26_warranty = 0
for m in ["T4-2026", "T5-2026", "T6-2026"]:
    df_m = pd.read_excel(p_sx, sheet_name=m, header=1)
    mask = df_m['Ghi chú'].astype(str).str.lower().str.contains("bảo hành") | (df_m['Tiền'].apply(parse_money) == 0)
    q2_26_warranty += mask.sum()
print("q_c803650fe803 (dev_012 warranty slips Q2 2026):", q2_26_warranty)

# 4. q_33cb3a334a80: "Tháng 8/2025 thợ Hà Loan Đạt mần được bao nhiêu lượt xe?"
df_t8_25 = pd.read_excel(p_sx, sheet_name="T8-2025", header=1)
mask_dat = df_t8_25['Thợ'].astype(str).str.lower().str.contains("đạt")
print("q_33cb3a334a80 (dev_012 slips by Đạt Aug 2025):", mask_dat.sum())

# 5. q_82711851c76a: "Tháng 5 năm 2026 thợ Đoàn Bảo Phúc sửa được nhiêu lượt xe hè?"
df_t5_26 = pd.read_excel(p_sx, sheet_name="T5-2026", header=1)
mask_phuc = df_t5_26['Thợ'].astype(str).str.lower().str.contains("phúc")
print("q_82711851c76a (dev_012 slips by Phúc May 2026):", mask_phuc.sum())

# 6. q_9f2824253517: "tháng này thợ Đàm Lan An làm đc mí phiếu sửa xe hen" (as_of: 2026-08-31)
mask_an = df_t8_26['Thợ'].astype(str).str.lower().str.strip().isin(['an', 'a an', 'a.an'])
print("q_9f2824253517 (dev_012 slips by An Aug 2026):", mask_an.sum())

# 7. q_027f5441831d: "Tháng 8/2025 thợ Đoàn Bảo Phúc lãnh bao nhiêu tiền huê hồng?"
# Phúc commission = 28%
df_t8_25['clean_money'] = df_t8_25['Tiền'].apply(parse_money)
phuc_sales_aug25 = df_t8_25[df_t8_25['Thợ'].astype(str).str.lower().str.contains("phúc")]['clean_money'].sum()
phuc_comm_aug25 = phuc_sales_aug25 * 0.28
print(f"q_027f5441831d (dev_012 Phúc commission Aug 2025): sales={phuc_sales_aug25:,.0f} * 28% = {phuc_comm_aug25:,.0f} -> int: {int(round(phuc_comm_aug25))}")

# 8. q_06b7f437fcc4: "Tho Dam Lan An thang nay lam duoc tong bao nhieu tien roi?" (as_of: 2026-08-31)
df_t8_26['clean_money'] = df_t8_26['Tiền'].apply(parse_money)
an_sales_aug26 = df_t8_26[df_t8_26['Thợ'].astype(str).str.lower().str.strip().isin(['an', 'a an', 'a.an'])]['clean_money'].sum()
print(f"q_06b7f437fcc4 (dev_012 An sales Aug 2026): {int(round(an_sales_aug26))}")

# 9. q_b127103da0d2: "Luong Chi Duc thang 4/26 ban tong cong bnhiu tien?"
df_t4_26 = pd.read_excel(p_sx, sheet_name="T4-2026", header=1)
df_t4_26['clean_money'] = df_t4_26['Tiền'].apply(parse_money)
duc_sales_apr26 = df_t4_26[df_t4_26['Thợ'].astype(str).str.lower().str.contains("đức")]['clean_money'].sum()
print(f"q_b127103da0d2 (dev_012 Đức sales Apr 2026): {int(round(duc_sales_apr26))}")

# 10. Date lookups in dev_012:
# q_3e6a7564332d: max sales day Oct 2025
df_t10_25 = pd.read_excel(p_sx, sheet_name="T10-2025", header=1)
df_t10_25['clean_money'] = df_t10_25['Tiền'].apply(parse_money)
df_t10_25['clean_date'] = df_t10_25['Ngày'].apply(parse_date_d12)
daily_t10_25 = df_t10_25.groupby('clean_date')['clean_money'].sum()
print("q_3e6a7564332d (dev_012 max day Oct 2025):", daily_t10_25.idxmax())

# q_4375c623b7c7: max sales day Jan 2026
df_t1_26 = pd.read_excel(p_sx, sheet_name="T1-2026", header=1)
df_t1_26['clean_money'] = df_t1_26['Tiền'].apply(parse_money)
df_t1_26['clean_date'] = df_t1_26['Ngày'].apply(parse_date_d12)
daily_t1_26 = df_t1_26.groupby('clean_date')['clean_money'].sum()
print("q_4375c623b7c7 (dev_012 max day Jan 2026):", daily_t1_26.idxmax())

# q_4d15340145ad: max sales day Aug 2026
df_t8_26['clean_date'] = df_t8_26['Ngày'].apply(parse_date_d12)
daily_t8_26 = df_t8_26.groupby('clean_date')['clean_money'].sum()
print("q_4d15340145ad (dev_012 max day Aug 2026):", daily_t8_26.idxmax())

# 11. Monthly / Period store revenues in dev_012:
# q_31cad30c7e96: Feb 2026 revenue
df_t2_26['clean_money'] = df_t2_26['Tiền'].apply(parse_money)
print("q_31cad30c7e96 (dev_012 Feb 2026 revenue):", int(round(df_t2_26['clean_money'].sum())))

# q_e4fd11ebbadf: May 2026 revenue
df_t5_26['clean_money'] = df_t5_26['Tiền'].apply(parse_money)
print("q_e4fd11ebbadf (dev_012 May 2026 revenue):", int(round(df_t5_26['clean_money'].sum())))

# q_508b7320c153: Q3 2025 revenue (T7, T8, T9 2025)
q3_25_rev = 0
for m in ["T7-2025", "T8-2025", "T9-2025"]:
    df_m = pd.read_excel(p_sx, sheet_name=m, header=1)
    q3_25_rev += df_m['Tiền'].apply(parse_money).sum()
print("q_508b7320c153 (dev_012 Q3 2025 revenue):", int(round(q3_25_rev)))

# q_2536e243a16c: Q2 2026 revenue (T4, T5, T6 2026)
q2_26_rev = 0
for m in ["T4-2026", "T5-2026", "T6-2026"]:
    df_m = pd.read_excel(p_sx, sheet_name=m, header=1)
    q2_26_rev += df_m['Tiền'].apply(parse_money).sum()
print("q_2536e243a16c (dev_012 Q2 2026 revenue):", int(round(q2_26_rev)))

# 12. Daily revenues:
# q_40a6843b2c37: as_of 2025-11-06 -> yesterday = 2025-11-05
df_t11_25 = pd.read_excel(p_sx, sheet_name="T11-2025", header=1)
df_t11_25['clean_date'] = df_t11_25['Ngày'].apply(parse_date_d12)
df_t11_25['clean_money'] = df_t11_25['Tiền'].apply(parse_money)
day_11_05 = df_t11_25[df_t11_25['clean_date'] == '2025-11-05']['clean_money'].sum()
print("q_40a6843b2c37 (dev_012 revenue 2025-11-05):", int(round(day_11_05)))

# q_79b2abb21862: as_of 2025-10-05 -> yesterday = 2025-10-04
day_10_04 = df_t10_25[df_t10_25['clean_date'] == '2025-10-04']['clean_money'].sum()
print("q_79b2abb21862 (dev_012 revenue 2025-10-04):", int(round(day_10_04)))

# q_78126a171991: as_of 2025-10-17 -> today = 2025-10-17
day_10_17 = df_t10_25[df_t10_25['clean_date'] == '2025-10-17']['clean_money'].sum()
print("q_78126a171991 (dev_012 revenue 2025-10-17):", int(round(day_10_17)))

# 13. Distinct bikes:
# q_5ec7806c7f29: distinct Air Blade in Jan 2026
ab_jan26 = df_t1_26[df_t1_26['Xe'].astype(str).str.lower().str.contains("air blade|airblade|ab ")]
# How to extract bike identity?
# Look at sample Xe strings: 'air blade 59B1-123.45'
# The license plate or entire string:
print("Sample Air Blade Xe in Jan 2026:\n", ab_jan26['Xe'].head(5))
print("q_5ec7806c7f29 unique Air Blade Xe in Jan 2026:", ab_jan26['Xe'].str.strip().str.lower().nunique())

# q_b6d750b9ba50: distinct Wave Alpha in Dec 2025
df_t12_25 = pd.read_excel(p_sx, sheet_name="T12-2025", header=1)
wa_dec25 = df_t12_25[df_t12_25['Xe'].astype(str).str.lower().str.contains("wave alpha|wave anpha")]
print("q_b6d750b9ba50 unique Wave Alpha Xe in Dec 2025:", wa_dec25['Xe'].str.strip().str.lower().nunique())

# q_07e2508ad671: distinct SH Mode in Aug 2026
shm_aug26 = df_t8_26[df_t8_26['Xe'].astype(str).str.lower().str.contains("sh mode|shmode")]
print("q_07e2508ad671 unique SH Mode Xe in Aug 2026:", shm_aug26['Xe'].str.strip().str.lower().nunique())

