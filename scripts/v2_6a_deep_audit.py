import sys
import openpyxl
import pandas as pd
import re
from datetime import datetime

sys.stdout.reconfigure(encoding="utf-8")

p_sb = "public_test/public_test/data/dev_014/SoBanHang.xlsx"
p_no = "public_test/public_test/data/dev_014/SoNo.xlsx"
p_tmc = "public_test/public_test/data/dev_014/ThuMayCu.xlsx"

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

print("=== DEEP AUDIT FOR DEV_014 QUESTIONS ===")

# --- Q1: q_0b854610073b ---
print("\n--- 1. q_0b854610073b: 9/2025 cộng các khoản tiền thu máy cũ trừ vào đơn, hết nhiêu tiền z? ---")
df_tmc = pd.read_excel(p_tmc)
df_tmc['clean_date'] = df_tmc['Ngày'].apply(parse_date)
df_tmc['clean_gia'] = df_tmc['Giá thu'].apply(parse_money)
df_tmc['dt'] = pd.to_datetime(df_tmc['clean_date'])
tmc_sep25 = df_tmc[(df_tmc['dt'].dt.year == 2025) & (df_tmc['dt'].dt.month == 9)]
print(f"ThuMayCu Sep 2025 row count: {len(tmc_sep25)}")
print(f"ThuMayCu Sep 2025 total Gia thu: {int(round(tmc_sep25['clean_gia'].sum()))}")
print("Trừ vào (STT sổ bán) non-null count:", tmc_sep25['Trừ vào (STT sổ bán)'].notna().sum())

# Cross-check with SoBanHang T9-2025
df_sb_t9_25 = pd.read_excel(p_sb, sheet_name="T9-2025", header=1)
print(f"SoBanHang T9-2025 rows: {len(df_sb_t9_25)}, distinct STT: {df_sb_t9_25['STT'].nunique()}")

# --- Q2: q_1019063a351e ---
print("\n--- 2. q_1019063a351e: Tổng tiền thu máy cũ của khách 02/2026? ---")
tmc_feb26 = df_tmc[(df_tmc['dt'].dt.year == 2026) & (df_tmc['dt'].dt.month == 2)]
print(f"ThuMayCu Feb 2026 row count: {len(tmc_feb26)}")
print(f"ThuMayCu Feb 2026 total Gia thu: {int(round(tmc_feb26['clean_gia'].sum()))}")

# --- Q3: q_86a32a09633a ---
print("\n--- 3. q_86a32a09633a: 8-2025 cộng tiền thu máy cũ của khách được bnhiu? ---")
tmc_aug25 = df_tmc[(df_tmc['dt'].dt.year == 2025) & (df_tmc['dt'].dt.month == 8)]
print(f"ThuMayCu Aug 2025 row count: {len(tmc_aug25)}")
print(f"ThuMayCu Aug 2025 total Gia thu: {int(round(tmc_aug25['clean_gia'].sum()))}")

# --- Q4: q_5a9e0b8dce13 ---
print("\n--- 4. q_5a9e0b8dce13: Quý 1/2026 tiệm nhận bảo hành bnhiu lượt máy hả? ---")
df_bh = pd.read_excel(p_no, sheet_name="Bảo hành")
df_bh['clean_date'] = df_bh['Ngày nhận'].apply(parse_date)
df_bh['dt'] = pd.to_datetime(df_bh['clean_date'])
bh_q1_26 = df_bh[(df_bh['dt'].dt.year == 2026) & (df_bh['dt'].dt.month.isin([1, 2, 3]))]
print(f"SoNo Bao hanh Q1 2026 count: {len(bh_q1_26)}")

# --- Q5: q_a883b37bc197 ---
print("\n--- 5. q_a883b37bc197: Quý 4/2025 có mấy lượt khách đem máy tới bảo hành z? ---")
bh_q4_25 = df_bh[(df_bh['dt'].dt.year == 2025) & (df_bh['dt'].dt.month.isin([10, 11, 12]))]
print(f"SoNo Bao hanh Q4 2025 count: {len(bh_q4_25)}")

# --- Q6: q_32b653051a42 & Q7: q_3fb7bbc8ec8a ---
print("\n--- 6 & 7. q_32b653051a42 & q_3fb7bbc8ec8a: Aug 2025 phone counts ---")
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
ret_t8 = df_sb_t8_25['Ghi chú'].astype(str).str.lower().str.contains("khách trả lại")
print(f"T8-2025 returned rows: {ret_t8.sum()}")
print("T8-2025 breakdown by loai:")
print(df_sb_t8_25.groupby('loai')['clean_sl'].sum())

# --- Q8: q_b6abccb6b3cb & Q9: q_e4fc0d18d409 ---
print("\n--- 8 & 9. q_b6abccb6b3cb & q_e4fc0d18d409: Jan 2026 item counts ---")
df_sb_t1_26 = pd.read_excel(p_sb, sheet_name="T1-2026", header=1)
df_sb_t1_26['clean_sl'] = pd.to_numeric(df_sb_t1_26['SL'], errors='coerce').fillna(1)
ret_t1_26 = df_sb_t1_26['Ghi chú'].astype(str).str.lower().str.contains("khách trả lại")
print(f"T1-2026 returned rows: {ret_t1_26.sum()}")
redmi_rows = df_sb_t1_26[df_sb_t1_26['Hàng'].astype(str).str.contains(r"(?i)redmi\s*note\s*14")]
print("Redmi Note 14 rows in T1-2026:")
print(redmi_rows[['Ngày', 'STT', 'Hàng', 'SL', 'Ghi chú']])
op_rows = df_sb_t1_26[df_sb_t1_26['Hàng'].astype(str).str.contains(r"(?i)ốp lưng silicon iphone")]
print("Op lung silicon iPhone rows in T1-2026:")
print(op_rows[['Ngày', 'STT', 'Hàng', 'SL', 'Ghi chú']])

# --- Q10: q_763243ad81fd ---
print("\n--- 10. q_763243ad81fd: thang 12/25 cac don ban ra tru tien bot va tien may cu thu lai thi khach phai tra tong cong bao nhieu ---")
df_sb_t12_25 = pd.read_excel(p_sb, sheet_name="T12-2025", header=1)
df_sb_t12_25['clean_kt'] = df_sb_t12_25['Khách trả'].apply(parse_money)
df_sb_t12_25['clean_tt'] = df_sb_t12_25['Thành tiền'].apply(parse_money)
df_sb_t12_25['clean_bot'] = df_sb_t12_25['Bớt'].apply(parse_money)
ret_t12_25 = df_sb_t12_25['Ghi chú'].astype(str).str.lower().str.contains("khách trả lại")
print(f"T12-2025 returned rows: {ret_t12_25.sum()}")
orders_t12_25 = df_sb_t12_25.drop_duplicates(subset=['STT'])
print(f"T12-2025 distinct orders: {len(orders_t12_25)}")
print(f"Sum of Khach tra (all orders): {int(round(orders_t12_25['clean_kt'].sum()))}")
# If excluding returned orders:
orders_t12_not_ret = df_sb_t12_25[~ret_t12_25].drop_duplicates(subset=['STT'])
print(f"Sum of Khach tra (excluding returned orders): {int(round(orders_t12_not_ret['clean_kt'].sum()))}")
# Sum of Thanh tien (Rulebook revenue):
print(f"Sum of Thanh tien (all): {int(round(df_sb_t12_25['clean_tt'].sum()))}")
print(f"Sum of Thanh tien (excluding returned): {int(round(df_sb_t12_25[~ret_t12_25]['clean_tt'].sum()))}")

# --- Q11: q_78b9ca050ca1 ---
print("\n--- 11. q_78b9ca050ca1: Th này khách phải trả tiệm tổng cộng bnhiu, xau khi trừ tiền bớt và tiền thu máy cũ? ---")
df_sb_t9_26 = pd.read_excel(p_sb, sheet_name="T9-2026", header=1)
df_sb_t9_26['clean_kt'] = df_sb_t9_26['Khách trả'].apply(parse_money)
df_sb_t9_26['clean_tt'] = df_sb_t9_26['Thành tiền'].apply(parse_money)
df_sb_t9_26['clean_bot'] = df_sb_t9_26['Bớt'].apply(parse_money)
ret_t9_26 = df_sb_t9_26['Ghi chú'].astype(str).str.lower().str.contains("khách trả lại")
print(f"T9-2026 returned rows: {ret_t9_26.sum()}")
orders_t9_26 = df_sb_t9_26.drop_duplicates(subset=['STT'])
print(f"T9-2026 distinct orders: {len(orders_t9_26)}")
print(f"Sum of Khach tra (all orders): {int(round(orders_t9_26['clean_kt'].sum()))}")
orders_t9_not_ret = df_sb_t9_26[~ret_t9_26].drop_duplicates(subset=['STT'])
print(f"Sum of Khach tra (excluding returned orders): {int(round(orders_t9_not_ret['clean_kt'].sum()))}")
print(f"Sum of Thanh tien (all): {int(round(df_sb_t9_26['clean_tt'].sum()))}")
print(f"Sum of Thanh tien (excluding returned): {int(round(df_sb_t9_26[~ret_t9_26]['clean_tt'].sum()))}")
