# Inspection script for entity resolution audit
import os
import sys
import pandas as pd

sys.stdout.reconfigure(encoding="utf-8")

ROOT_DIR = r"D:\Github\Zalo AI Challenge"

def inspect_entities():
    print("=== INSPECTING DEV_002 (Coffee) ===")
    d2_file = os.path.join(ROOT_DIR, "public_test", "public_test", "data", "dev_002", "BanHang_T1_2025.xlsx")
    if os.path.exists(d2_file):
        df_d2 = pd.read_excel(d2_file)
        print("dev_002 columns:", df_d2.columns.tolist())
        # find item column
        item_cols = [c for c in df_d2.columns if any(k in str(c).lower() for k in ["mon", "mat hang", "ten", "san pham"])]
        if item_cols:
            col = item_cols[0]
            items = df_d2[col].dropna().unique()
            latte_items = [it for it in items if "latte" in str(it).lower()]
            print("Latte variants found in dev_002:", latte_items)

    print("\n=== INSPECTING DEV_004 (PVC Pipes) ===")
    d4_cat = os.path.join(ROOT_DIR, "public_test", "public_test", "data", "dev_004", "DanhMuc.xlsx")
    if os.path.exists(d4_cat):
        df_d4 = pd.read_excel(d4_cat)
        print("dev_004 DanhMuc columns:", df_d4.columns.tolist())
        name_cols = [c for c in df_d4.columns if any(k in str(c).lower() for k in ["ten", "san pham", "mat hang"])]
        if name_cols:
            col = name_cols[0]
            pvc_items = [it for it in df_d4[col].dropna().unique() if any(k in str(it).lower() for k in ["21", "32", "pvc", "d21", "phi"])]
            print("dev_004 sample 21 vs 32 items (first 10):", pvc_items[:10])

    print("\n=== INSPECTING DEV_007 (Restaurant Dishes) ===")
    d7_csv = os.path.join(ROOT_DIR, "public_test", "public_test", "data", "dev_007", "chi_tiet_hoa_don.csv")
    if os.path.exists(d7_csv):
        df_d7 = pd.read_csv(d7_csv, nrows=50000, low_memory=False)
        items_d7 = df_d7["Mặt hàng"].dropna().unique()
        print("dev_007 total unique items in 50k rows:", len(items_d7))
        print("dev_007 sample items:", items_d7[:10])

if __name__ == "__main__":
    inspect_entities()
