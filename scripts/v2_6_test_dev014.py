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

def parse_date_d14(val):
    if pd.isna(val) or val is None: return None
    if isinstance(val, (datetime, pd.Timestamp)):
        return val.strftime("%Y-%m-%d")
    s = str(val).strip()
    m1 = re.match(r"^(\d{1,2})/(\d{1,2})/(\d{4})$", s)
    if m1:
        return f"{int(m1.group(3)):04d}-{int(m1.group(2)):02d}-{int(m1.group(1)):02d}"
    try:
        f = float(s)
        dt = pd.to_datetime(f, unit='D', origin='1899-12-30')
        return dt.strftime("%Y-%m-%d")
    except:
        pass
    return None

print("=== TESTING DEV_014 QUERIES ===")

# 1. q_47d5196ca74e: "th3/2026 wan mik ban ra tat ca bnhiu don z"
df_t3_26 = pd.read_excel("public_test/public_test/data/dev_014/SoBanHang.xlsx", sheet_name="T3-2026", header=1)
# Each order has STT
# Exclude returned orders if Ghi chú contains "khách trả lại"
# Let's check Ghi chú in T3-2026
print("T3-2026 Ghi chú values:", df_t3_26['Ghi chú'].value_counts(dropna=False))
# Distinct STT
stt_all_t3 = df_t3_26['STT'].dropna().nunique()
stt_not_returned = df_t3_26[~df_t3_26['Ghi chú'].astype(str).str.lower().str.contains("khách trả lại")]['STT'].dropna().nunique()
print(f"q_47d5196ca74e (dev_014 orders Mar 2026): all STT = {stt_all_t3}, not returned = {stt_not_returned}")

# 2. q_152e008ba858: "Tháng 8/2025 tiệm bán ra bao nhiêu đơn?"
df_t8_25 = pd.read_excel("public_test/public_test/data/dev_014/SoBanHang.xlsx", sheet_name="T8-2025", header=1)
stt_all_t8 = df_t8_25['STT'].dropna().nunique()
stt_not_returned_t8 = df_t8_25[~df_t8_25['Ghi chú'].astype(str).str.lower().str.contains("khách trả lại")]['STT'].dropna().nunique()
print(f"q_152e008ba858 (dev_014 orders Aug 2025): all STT = {stt_all_t8}, not returned = {stt_not_returned_t8}")

# 3. Warranty queries from SoNo.xlsx sheet Bảo hành
df_bh = pd.read_excel("public_test/public_test/data/dev_014/SoNo.xlsx", sheet_name="Bảo hành")
df_bh['clean_date'] = df_bh['Ngày nhận'].apply(parse_date_d14)
df_bh['dt'] = pd.to_datetime(df_bh['clean_date'], errors='coerce')

# q_5a9e0b8dce13: "Quý 1/2026 tiệm nhận bảo hành bnhiu lượt máy hả?"
q1_26_bh = df_bh[(df_bh['dt'].dt.year == 2026) & (df_bh['dt'].dt.month.isin([1, 2, 3]))]
print("q_5a9e0b8dce13 (dev_014 warranty Q1 2026):", len(q1_26_bh))

# q_a883b37bc197: "Quý 4/2025 có mấy lượt khách đem máy tới bảo hành z?"
q4_25_bh = df_bh[(df_bh['dt'].dt.year == 2025) & (df_bh['dt'].dt.month.isin([10, 11, 12]))]
print("q_a883b37bc197 (dev_014 warranty Q4 2025):", len(q4_25_bh))

# 4. Trade-in queries from ThuMayCu.xlsx
df_tmc = pd.read_excel("public_test/public_test/data/dev_014/ThuMayCu.xlsx")
df_tmc['clean_date'] = df_tmc['Ngày'].apply(parse_date_d14)
df_tmc['dt'] = pd.to_datetime(df_tmc['clean_date'], errors='coerce')
df_tmc['clean_gia_thu'] = df_tmc['Giá thu'].apply(parse_money)

# q_1876e6be12ef: "thang 4/2026 quan thu lai bao nhieu may cu?"
tmc_apr26 = df_tmc[(df_tmc['dt'].dt.year == 2026) & (df_tmc['dt'].dt.month == 4)]
print("q_1876e6be12ef (dev_014 trade-in count Apr 2026):", len(tmc_apr26))

# q_86a32a09633a: "8-2025 cộng tiền thu máy cũ của khách được bnhiu?"
tmc_aug25 = df_tmc[(df_tmc['dt'].dt.year == 2025) & (df_tmc['dt'].dt.month == 8)]
print(f"q_86a32a09633a (dev_014 trade-in total Aug 2025): {int(round(tmc_aug25['clean_gia_thu'].sum()))}")

# 5. Item sales count
# q_e4fc0d18d409: "1-2026 bán được bao nhiêu chiếc Xiaomi Redmi Note 14?"
df_t1_26 = pd.read_excel("public_test/public_test/data/dev_014/SoBanHang.xlsx", sheet_name="T1-2026", header=1)
# Look at Hàng in T1-2026
print("Items with 'Redmi' in T1-2026:", [x for x in df_t1_26['Hàng'].dropna().unique() if 'redmi' in str(x).lower()])
# Ghi tắt mapping
df_gt = pd.read_excel("public_test/public_test/data/dev_014/SoBanHang.xlsx", sheet_name="Ghi tắt")
print("Ghi tắt for Redmi:\n", df_gt[df_gt['Tên hàng'].str.contains("Redmi Note 14", na=False)])

# q_b6abccb6b3cb: "Th1/2026 Ốp lưng silicon iPhone bán roa tổng cộng bnhiu cái?"
print("Ghi tắt for Ốp lưng silicon:\n", df_gt[df_gt['Tên hàng'].str.contains("Ốp lưng", na=False)])

# 6. Date lookups
# q_323ba6ecb8b0: "Trong tháng 8/2025 ngày nào tiệm thu được nhiều tiền nhất từ khách?"
# Revenue from customers: sum of Khách trả across distinct STT
df_t8_25['clean_date'] = df_t8_25['Ngày'].apply(parse_date_d14)
df_t8_25['clean_kt'] = df_t8_25['Khách trả'].apply(parse_money)
# Each order STT has Khách trả repeated
orders_t8_25 = df_t8_25.drop_duplicates(subset=['STT'])
daily_t8_25 = orders_t8_25.groupby('clean_date')['clean_kt'].sum()
print("q_323ba6ecb8b0 (dev_014 max day Aug 2025):", daily_t8_25.idxmax())

# q_39ecb009e4d1: "Th11/2025 hom nao ban dc nhieu tien nhat z?"
df_t11_25 = pd.read_excel("public_test/public_test/data/dev_014/SoBanHang.xlsx", sheet_name="T11-2025", header=1)
df_t11_25['clean_date'] = df_t11_25['Ngày'].apply(parse_date_d14)
df_t11_25['clean_kt'] = df_t11_25['Khách trả'].apply(parse_money)
orders_t11_25 = df_t11_25.drop_duplicates(subset=['STT'])
daily_t11_25 = orders_t11_25.groupby('clean_date')['clean_kt'].sum()
print("q_39ecb009e4d1 (dev_014 max day Nov 2025):", daily_t11_25.idxmax())

# 7. Customer payment after discounts and trade-in:
# q_763243ad81fd: "thang 12/25 cac don ban ra tru tien bot va tien may cu thu lai thi khach phai tra tong cong bao nhieu"
df_t12_25 = pd.read_excel("public_test/public_test/data/dev_014/SoBanHang.xlsx", sheet_name="T12-2025", header=1)
df_t12_25['clean_kt'] = df_t12_25['Khách trả'].apply(parse_money)
orders_t12_25 = df_t12_25.drop_duplicates(subset=['STT'])
print("q_763243ad81fd (dev_014 total Khách trả Dec 2025):", int(round(orders_t12_25['clean_kt'].sum())))

# q_78b9ca050ca1: "Th này khách phải trả tiệm tổng cộng bnhiu, xau khi trừ tiền bớt và tiền thu máy cũ?" (as_of: 2026-09-30)
df_t9_26 = pd.read_excel("public_test/public_test/data/dev_014/SoBanHang.xlsx", sheet_name="T9-2026", header=1)
df_t9_26['clean_kt'] = df_t9_26['Khách trả'].apply(parse_money)
orders_t9_26 = df_t9_26.drop_duplicates(subset=['STT'])
print("q_78b9ca050ca1 (dev_014 total Khách trả Sep 2026):", int(round(orders_t9_26['clean_kt'].sum())))

