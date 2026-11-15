import sys
import pandas as pd
sys.stdout.reconfigure(encoding="utf-8")

df_tmc = pd.read_excel("public_test/public_test/data/dev_014/ThuMayCu.xlsx")
# Parse date
def parse_date_d14(val):
    if pd.isna(val) or val is None: return None
    import re, datetime
    if isinstance(val, (datetime.datetime, pd.Timestamp)): return val.strftime("%Y-%m-%d")
    s = str(val).strip()
    m = re.match(r"^(\d{1,2})/(\d{1,2})/(\d{4})$", s)
    if m: return f"{int(m.group(3)):04d}-{int(m.group(2)):02d}-{int(m.group(1)):02d}"
    try:
        f = float(s)
        dt = pd.to_datetime(f, unit='D', origin='1899-12-30')
        return dt.strftime("%Y-%m-%d")
    except: pass
    return None

df_tmc['clean_date'] = df_tmc['Ngày'].apply(parse_date_d14)
df_tmc['dt'] = pd.to_datetime(df_tmc['clean_date'])
sep_tmc = df_tmc[(df_tmc['dt'].dt.year == 2025) & (df_tmc['dt'].dt.month == 9)]
stt_list = sep_tmc['Trừ vào (STT sổ bán)'].dropna().unique().tolist()
print(f"Sep 2025 trade-in linked STTs: {stt_list}")

df_sb_t9 = pd.read_excel("public_test/public_test/data/dev_014/SoBanHang.xlsx", sheet_name="T9-2025", header=1)
ret_t9 = df_sb_t9[df_sb_t9['Ghi chú'].astype(str).str.lower().str.contains("khách trả lại")]
print(f"Total returned rows in T9-2025: {len(ret_t9)}")
if len(ret_t9) > 0:
    print("Returned STTs:", ret_t9['STT'].tolist())
    overlap = set(stt_list).intersection(set(ret_t9['STT'].tolist()))
    print("Overlap with trade-in STTs:", overlap)
