# Task 10 Phase A Verification Report: Engine Fixes & Normalization Check

**Date:** 2026-11-07  
**Executed By:** `backend-engineer`  
**Repository:** `D:\Github\Zalo AI Challenge\`  

---

## 1. Summary of Changes Implemented

### Fix 1: SQLite Schema & Persistence (`normalize.py` & `build_sql_sft.py`)
- **`engine_v5/dm/normalize.py`**:
  - Added `note TEXT` as the 10th column in `CREATE TABLE lines(...)` and persisted `ln.note` in `INSERT INTO lines VALUES (?,?,?,?,?,?,?,?,?,?)`.
  - Added `CREATE TABLE extras(kind TEXT, date TEXT, money REAL);` and populated all trade-in records (`kind='tradein'`, `money=float(r['money'])`) and warranty records (`kind='warranty'`, `money=0.0`).
- **`engine_v5/dm/build_sql_sft.py`**:
  - Updated `dataset_from_db()` to read `note` column (`r[9]` if present) and populate `Line(..., note=note)`.
  - Added automatic check for `extras` table, loading records into `extra = {'tradein': [...], 'warranty': [...]}` and passing them to `StoreDataset(...)`.

### Fix 2: Summary Row Filtering, Deduplication & Detail Line Revenues (`dataset.py`, `archetype.py`, `infer.py`)
- **`engine_v5/dm/dataset.py`**:
  - Implemented `_is_summary_item(item_raw, oid_raw, qty)` using accented prefixes `("tổng", "cộng", "tc ")` and folded regex matching summary labels (`tong|cong|tc \s+ ngay|thang|nam|cong|ket|thu|chi|tien|doanh thu|don|bill|so`).
  - Applied summary filtering before order attachment in both line-grain (`t.rows`) and order-grain (`item_source`) loops.
  - **Critical Root-Cause Discovery & Fix**: In line-grain tables with empty order IDs in continuation rows (e.g. `biz_121`, `biz_105`, `dev_005`), `seen.add(tuple(str(x) for x in raw))` was dropping identical item purchases in separate orders as duplicates. Fixed line deduplication key to `key = (oid, tuple(str(x) for x in raw))`, restoring **35,380 dropped rows in `biz_121`** (from 47,540 to 82,920), **11,347 dropped rows in `dev_005`** (from 64,623 to 75,970), and **11,728 dropped rows in `biz_103`**.
  - Added `"khong giao duoc"`, `"that bai"`, `"that_bai"`, `"khong thanh cong"` to `CANCEL` statuses, fixing undelivered orders inflating completed revenue.
  - For order-grained stores with `item_source` (e.g. `biz_129`), updated `o.revenue` to use the sum of detail item revenues (`detail_pos = sum(ln.money for ln in detail_lines)`).
- **`engine_v5/dm/archetype.py`**:
  - Added `"phải thu"`, `"thực thu"`, `"cần thu"`, `"thanh toán"` to `ALIASES["money"]`.
  - Added `"ngày đặt"`, `"ngày mua"`, `"ngày bán"`, `"ngày tạo"` to `ALIASES["date"]`.
- **`engine_v5/dm/infer.py`**:
  - Added penalty `score -= 10.0` for customer/staff/product/catalog auxiliary tables (`khach_hang|nhan_vien|san_pham|bang_gia|danh_muc|ton_kho`) so `don_hang.csv` is correctly chosen over `khach_hang.csv` in `biz_129`.

### Fix 3: Typo/Synonym Coverage & Strict Slot Gating (`engine.py`)
- **`engine_v5/dm/engine.py`**:
  - Added `"bìn quân"`, `"bin quan"` to `AVG_WORDS` and `"nượt xe"` to `ORDER_WORDS`.
  - Guarded the bottom `ORDER_COUNT` fallback at line 622 so it requires explicit count-asking phrases (`bao nhieu|may|tong so|so luong|so don...`) and strictly blocks product/staff/unhandled modifier terms.
  - Implemented `is_clean_slot_contract(q, fq, metric, ev, ds)` with:
    - Fixed item matching using canonical key deduplication `len({canonical_key(i) for i in items}) == 1`.
    - Fixed unhandled modifier regexes (removed bare `"chua tra"` that falsely hit `"sữa chua trà xanh"`, bare `"moi thu"`, and bare `"thue"`).

---

## 2. Target Store Revenue Verification

All target stores now produce exact matches with gold revenue numbers:

| Store | Question ID | Question Text | Engine Pred | Gold Answer | Status | Notes |
|---|---|---|---|---|---|---|
| `biz_107` | `q_18833548c734` | Doanh thu tháng 3/2025 | 133,482,500 | 133,482,500 | **MATCH** | 9/9 (100%) on clean revenue/AOV |
| `biz_107` | `q_13ff20df10e5` | Doanh thu quý 3/2025 | 417,375,400 | 417,375,400 | **MATCH** | Undelivered status cancelled |
| `biz_121` | `q_17b17408d4cc` | Doanh thu tháng 6/2026 | 257,202,500 | 257,202,500 | **MATCH** | Dedup key with `oid` restored 35k lines |
| `biz_121` | `q_10e64d599cf5` | Doanh thu 30 ngày gần nhất | 267,957,700 | 267,957,700 | **MATCH** | Exact match |
| `biz_129` | `q_07f86ff2d62b` | Doanh thu tháng 3/2026 | 1,016,912,500 | 1,016,912,500 | **MATCH** | Detail lines from `chi_tiet_don.csv` |
| `biz_129` | `q_0eebfe5b43c4` | Doanh thu quý 1/2025 | 3,028,063,000 | 3,028,063,000 | **MATCH** | Exact match |
| `biz_130` | `q_01bba93199de` | Doanh thu tháng 4/2026 | 1,380,833,500 | 1,380,833,500 | **MATCH** | Summary items excluded |
| `biz_130` | `q_064d58d5530f` | Doanh thu tháng 6/2025 | 1,189,045,500 | 1,189,045,500 | **MATCH** | Exact match |

---

## 3. Train Set Evaluation (3,000 Questions)

Comparison between **Raw Engine** and **v6 Gated Engine** across all 3,000 train questions:

```
Metric           Raw Ans   Raw Cor   Raw Prc   | Gated Ans  Gated Cor  Gated Prc  Wilson95  Net PA   
------------------------------------------------------------------------------------------
AOV              123       72        58.5%     | 88         51         58.0%      47.5%     +0.0047
CANCEL_COUNT     101       98        97.0%     | 101        98         97.0%      91.6%     +0.0317
DAYS_ABOVE       17        17        100.0%    | 13         13         100.0%     77.2%     +0.0043
ITEM_QTY         143       96        67.1%     | 2          0          0.0%       0.0%      -0.0007
ITEM_REVENUE     38        31        81.6%     | 3          2          66.7%      20.8%     +0.0003
LIST             62        19        30.6%     | 62         19         30.6%      20.6%     -0.0080
ORDERS_ABOVE     22        11        50.0%     | 9          4          44.4%      18.9%     -0.0003
ORDER_COUNT      155       135       87.1%     | 77         64         83.1%      73.2%     +0.0170
PEAK_DAY         121       114       94.2%     | 121        114        94.2%      88.5%     +0.0357
PERCENT          137       132       96.4%     | 137        132        96.4%      91.7%     +0.0423
RETURN_COUNT     1         0         0.0%      | 1          0          0.0%       0.0%      -0.0003
REVENUE          652       340       52.1%     | 488        333        68.2%      64.0%     +0.0593
USED_PHONE_QTY   1         0         0.0%      | 1          0          0.0%       0.0%      -0.0003
------------------------------------------------------------------------------------------
TOTAL            1573      1065      67.7%     | 1103       830        75.2%      72.6%     +0.1857
```

### 5-Fold Store Breakdown (Gated Engine)

```
Fold     Stores            Answered   Correct    Precision  Net Points (2C - A)
---------------------------------------------------------------------------
Fold 0   biz_101..biz_106  234        176        75.2%      +118
Fold 1   biz_107..biz_112  192        166        86.5%      +140
Fold 2   biz_113..biz_118  238        185        77.7%      +132
Fold 3   biz_119..biz_124  176        120        68.2%      +64
Fold 4   biz_125..biz_130  263        183        69.6%      +103
```
- **All 5 store folds are strongly positive** (+64 to +140 net points).
- Overall gated precision increased from 70.6% to **75.2%**, with **+57 additional correct answers** (830 vs 773).

---

## 4. Public Test & Audit Verification

- **Total Public Questions answered by Gated Engine:** 310
- **Breakdown by metric:** `REVENUE: 144`, `ORDER_COUNT: 34`, `AOV: 15`, `PERCENT: 18`, `PEAK_DAY: 23`, `CANCEL_COUNT: 42`, `DAYS_ABOVE: 8`, `WARRANTY_COUNT: 10`, `TRADEIN_SUM: 8`, `USED_PHONE_QTY: 5`, `ITEM_REVENUE: 1`.
- **Baseline 071 Recovery:**
  - Matches against `baseline_071_audit.csv`: **50 verified matches**
  - Recovered answers (present in baseline 071 audit, previously abstained in v4b): **63 answers**
- **v5 Bug Leakage Check:**
  - Tested 22 known false-positive questions from `SUBMIT_v5_tier1.jsonl` (e.g., `"bao nhiêu mặt hàng có trong ít nhất X đơn"`, `"ai mua nhiều đơn nhất"`, `"thợ mô..."`, `"thu máy cũ trừ vào đơn"`, `"chiếm mấy %"`, `"bán chịu"`, `"Bìn quân"`).
  - **Result: 0 of 22 leaked into `ORDER_COUNT`! (PASS)**
