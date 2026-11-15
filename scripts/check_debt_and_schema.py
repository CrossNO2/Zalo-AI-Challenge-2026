import sys, os, collections
sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, r"D:\Github\Zalo AI Challenge\scripts")
import engine_v1 as E

def get_public_dir(sid):
    p1 = os.path.join(r"D:\Github\Zalo AI Challenge\public_test\public_test\data", sid)
    p2 = os.path.join(r"D:\Github\Zalo AI Challenge\data\public_test\data", sid)
    if os.path.exists(p1): return p1
    if os.path.exists(p2): return p2
    return os.path.join(r"D:\Github\Zalo AI Challenge\public_test\data", sid)

def get_train_dir(sid):
    p1 = os.path.join(r"D:\Github\Zalo AI Challenge\train\train\data", sid)
    if os.path.exists(p1): return p1
    return os.path.join(E.DATA, sid)

print("=== PHẦN 1: KIỂM TOÁN PHƯƠNG TRÌNH CÔNG NỢ (biz_106, biz_128) ===")
for sid in ["biz_106", "biz_128"]:
    dpath = get_train_dir(sid)
    if not os.path.exists(dpath):
        print(f"{sid}: Không tìm thấy thư mục {dpath}"); continue
    
    try:
        store_data = E.merge_sources(E.read_store(dpath))
        P = next((s for s in store_data if s["file"] == "DanhSachNhapHang.xlsx"), None)
        if not P:
            print(f"{sid}: Không tìm thấy DanhSachNhapHang.xlsx"); continue
            
        cols = P["raw"]
        print(f"\n[{sid}] Cột trong Header Nhập hàng: {cols}")
        
        total_col = "Cần trả NCC"
        paid_col = next((c for c in cols if "đã trả" in c.lower() or "tien tra" in stripacc(c.lower())), None)
        debt_col = next((c for c in cols if "còn nợ" in c.lower() or "con no" in stripacc(c.lower())), None)
        
        print(f"  -> Định vị cột: Total='{total_col}', Paid='{paid_col}', Debt='{debt_col}'")
        if paid_col and debt_col and total_col in cols:
            ti, pi, di = cols.index(total_col), cols.index(paid_col), cols.index(debt_col)
            diffs = []
            for r in P["data"]:
                if max(ti, pi, di) < len(r):
                    t = E.money(r[ti]) or 0
                    p = E.money(r[pi]) or 0
                    d = E.money(r[di]) or 0
                    if abs(t - p - d) > 1:
                        diffs.append((t, p, d))
            print(f"  -> Số phiếu lệch (Total - Paid != Debt): {len(diffs)} / {len(P['data'])}")
    except Exception as e:
        print(f"Lỗi đọc {sid}: {e}")

print("\n=== PHẦN 2: TRÍCH XUẤT SCHEMA 10 STORES PUBLIC (.XLSX) ===")
public_stores = ["dev_001", "dev_002", "dev_003", "dev_004", "dev_005", "dev_008", "dev_011", "dev_012", "dev_013", "dev_014"]
for sid in public_stores:
    dpath = get_public_dir(sid)
    if not os.path.exists(dpath):
        print(f"\n[{sid}] Không tìm thấy thư mục: {dpath}")
        continue
    try:
        store_data = E.merge_sources(E.read_store(dpath))
        print(f"\n[{sid}]")
        for S in store_data:
            print(f"  - File: {S['file']}")
            print(f"    Cột : {S['raw']}")
    except Exception as e:
        print(f"\n[{sid}] Lỗi đọc schema: {e}")
