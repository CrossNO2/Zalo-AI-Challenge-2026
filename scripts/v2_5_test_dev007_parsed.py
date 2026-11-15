import sys
import pandas as pd
import re

sys.stdout.reconfigure(encoding="utf-8")

def parse_money(val):
    if pd.isna(val): return 0.0
    s = str(val).strip().lower()
    if not s: return 0.0
    # Remove 'đ'
    s = s.replace("đ", "").strip()
    if 'tr' in s:
        # e.g. 13,645tr or 38tr705
        m = re.match(r"^(\d+(?:[.,]\d+)?)\s*tr\s*(\d+)?$", s)
        if m:
            tr = float(m.group(1).replace(",", "."))
            rest = float(m.group(2)) if m.group(2) else 0.0
            return tr * 1000000.0 + rest * 1000.0
    if 'k' in s:
        s = s.replace("k", "").strip().replace(",", ".")
        try:
            return float(s) * 1000.0
        except:
            return 0.0
    # Plain number with dots as thousand separators
    s = s.replace(".", "").replace(",", "").replace(" ", "").strip()
    try:
        return float(s)
    except:
        return 0.0

df_d7 = pd.read_csv("public_test/public_test/data/dev_007/chi_tiet_hoa_don.csv", low_memory=False)
clean = df_d7[df_d7['Mã bill'].notna() & df_d7['Mã bill'].astype(str).str.startswith("ORD")].copy()
clean['clean_money'] = clean['Thành tiền'].apply(parse_money)
clean['dt'] = pd.to_datetime(clean['Ngày giao dịch'], format="%d/%m/%Y", errors='coerce')
clean['norm_item'] = clean['Mặt hàng'].astype(str).apply(lambda x: re.sub(r'\s+', ' ', x).strip())
clean['norm_cat'] = clean['Phân loại'].astype(str).apply(lambda x: re.sub(r'\s+', ' ', x).strip().lower())

print("Money parsed non-zero count:", (clean['clean_money'] > 0).sum(), "out of", len(clean))
print("Sample parsed money:\n", clean[['Mặt hàng', 'Thành tiền', 'clean_money']].head(10))

# 7. q_6a52cddced60: "Doanh thu của Sụn gà rang muối trong tháng 8 năm 2026 là bao nhiêu?"
aug26_comp = clean[(clean['dt'].dt.year == 2026) & (clean['dt'].dt.month == 8) & (clean['Tiến độ'] == 'Xong')]
sun_ga = aug26_comp[aug26_comp['norm_item'] == 'Sụn gà rang muối']
print("q_6a52cddced60 (dev_007 Sụn gà rang muối Aug 2026):", int(round(sun_ga['clean_money'].sum())))

# 8. q_6b6025944b9d: "Doanh thu của Trứng chiên thịt bằm trong tháng 7 năm 2025 là bao nhiêu?"
jul25_comp = clean[(clean['dt'].dt.year == 2025) & (clean['dt'].dt.month == 7) & (clean['Tiến độ'] == 'Xong')]
trung_chien = jul25_comp[jul25_comp['norm_item'] == 'Trứng chiên thịt bằm']
print("q_6b6025944b9d (dev_007 Trứng chiên thịt bằm Jul 2025):", int(round(trung_chien['clean_money'].sum())))

# 9. q_5e195033ee9d: "Doanh thu của Bia Sài Gòn Special lon trong tháng 8 năm 2025 là bao nhiêu?"
aug25_comp = clean[(clean['dt'].dt.year == 2025) & (clean['dt'].dt.month == 8) & (clean['Tiến độ'] == 'Xong')]
bia_sg = aug25_comp[aug25_comp['norm_item'] == 'Bia Sài Gòn Special lon']
print("q_5e195033ee9d (dev_007 Bia Sài Gòn Special lon Aug 2025):", int(round(bia_sg['clean_money'].sum())))

# 10. q_3f807c338eb9: "Nhóm gỏi T12/2025 bán được tổng cộng bnhiu tiền?"
dec25_comp = clean[(clean['dt'].dt.year == 2025) & (clean['dt'].dt.month == 12) & (clean['Tiến độ'] == 'Xong')]
goi = dec25_comp[dec25_comp['norm_cat'] == 'gỏi']
print("q_3f807c338eb9 (dev_007 group gỏi Dec 2025):", int(round(goi['clean_money'].sum())))

