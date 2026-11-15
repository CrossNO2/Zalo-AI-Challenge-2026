import pandas as pd
import sys
sys.stdout.reconfigure(encoding="utf-8")

df9 = pd.read_csv("public_test/public_test/data/dev_009/danh_sach_hoa_don.csv")
df9 = df9[df9['Trạng thái đơn'].isin(['Xong', 'Đang giao dịch'])].copy()
df9 = df9[~df9['Đối tác'].astype(str).str.startswith('Tổng ngày')].copy()

def p_clean(val):
    if pd.isna(val): return 0.0
    s = str(val).replace(",", "").replace(".", "").replace("đ", "").strip()
    try: return float(s)
    except: return 0.0

df9['tt'] = df9['TongTien'].apply(p_clean)
df9['gth'] = df9['Giá trị hàng'].apply(p_clean)

print("dev_009 clean rows:", len(df9))
diff = df9[df9['tt'] != df9['gth']]
print("Rows where TongTien != Giá trị hàng:", len(diff))
print("Sample differences:")
print(diff[['Ngày tháng', 'Mã hóa đơn', 'TongTien', 'Giá trị hàng']].head(5))
