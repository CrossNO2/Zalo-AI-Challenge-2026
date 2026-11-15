# DATAMATE V2.2 — INDEPENDENT VALIDATION DESIGN
## Verification Architecture, Formula Specifications, and Negative Test Protocols

**Execution Mode:** STRICT READ-ONLY ARCHITECTURAL DESIGN  
**Repository:** `D:\Github\Zalo AI Challenge`  
**Purpose:** Ensure zero false positives when expanding answer coverage in future phases.

---

## 1. Architectural Philosophy: The Dual-Track Principle

To prevent data drift, logic errors, and scoring regressions, DataMate enforces the **Dual-Track Verification Principle**:

> **Rule**: An answer is eligible for submission **if and only if** the production Semantic Engine output and an independent, decoupled Python/SQL Auditor produce identical results from raw data without shared state.

```
       ┌────────────────────────┐         ┌─────────────────────────┐
       │   Raw Source Files     │         │    Raw Source Files     │
       │ (CSV, SQLite, Excel)   │         │  (CSV, SQLite, Excel)   │
       └───────────┬────────────┘         └────────────┬────────────┘
                   │                                   │
                   ▼ (Medallion Pipeline)              ▼ (Zero-Dependency Script)
       ┌────────────────────────┐         ┌─────────────────────────┐
       │ Silver Canonical DB    │         │ Raw Independent Reader  │
       │  (canonical_v2_1.db)   │         │ (Pandas / Openpyxl /    │
       └───────────┬────────────┘         │  Native SQLite)         │
                   │                      └────────────┬────────────┘
                   ▼                                   ▼
       ┌────────────────────────┐         ┌─────────────────────────┐
       │  Production Semantic   │         │  Independent Ground-    │
       │   Engine (Text2SQL)    │         │  Truth Engine           │
       └───────────┬────────────┘         └────────────┬────────────┘
                   │                                   │
                   │ Result A                          │ Result B
                   └───────────────┬───────────────────┘
                                   │
                                   ▼
                   ┌───────────────────────────────┐
                   │     Is Result A == Result B?  │
                   │  AND Pass Negative Filters?   │
                   └───────┬───────────────┬───────┘
                           │ YES           │ NO
                           ▼               ▼
                   ┌───────────────┐ ┌─────────────┐
                   │ Submit Answer │ │   ABSTAIN   │
                   └───────────────┘ └─────────────┘
```

---

## 2. Independent Validation Specifications by Candidate Work Package

### 2.1 Work Package 1: Existing Silver Expansion (`WP-EXISTING-EXP`)
Covers `dev_001`, `dev_002`, `dev_004`, `dev_005`.

#### Metric A: Distinct Order Count
- **Target Question Types**: "Bao nhiêu đơn hàng", "quán có bao nhiêu bill", "có mấy phiếu bán lẻ".
- **Independent Formula**:
  $$\text{OrderCount}(M) = \left| \{ \text{order\_id} \in \text{RawOrders} \mid \text{date}(\text{order\_date}) \in M \land \text{status} \neq \text{'CANCELLED'} \} \right|$$
- **Raw Independent Extraction (Python)**:
  ```python
  # Independent check directly on raw Excel (e.g. dev_004 SoBanHang.xlsx)
  import openpyxl
  wb = openpyxl.load_workbook("public_test/public_test/data/dev_004/SoBanHang.xlsx", data_only=True)
  ws = wb["DonHang"]
  order_ids = set()
  for r in ws.iter_rows(min_row=2, values_only=True):
      oid, dt, status = r[0], r[1], r[4]
      if dt and dt.startswith("2025-08") and status != "Đã huỷ":
          order_ids.add(oid)
  print(len(order_ids))
  ```

#### Metric B: Specific Item Unit Volume
- **Target Question Types**: "Bao nhiêu cây Ống PVC Bình Minh D50 cây 4m" (`dev_004`), "bán được bao nhiêu ly trà đào" (`dev_002`).
- **Independent Formula**:
  $$\text{UnitsSold}(P, M) = \sum_{i \in \text{LineItems}} i.\text{quantity} \quad [\text{where } i.\text{product\_name} = P \land \text{month}(i.\text{date}) = M \land i.\text{order\_status} \neq \text{'CANCELLED'}]$$
- **Mandatory Filter**: Match on normalized product code or exact string, excluding returned/cancelled order items.

---

### 2.2 Work Package 2: Clean Relational Integration (`WP-RELATIONAL-CLEAN`)
Covers `dev_006` (`pos.sqlite`) and `dev_010` (CSV relational).

#### Metric A: Store `dev_006` (SQLite)
- **Raw Independent Extraction**:
  ```python
  import sqlite3
  conn = sqlite3.connect("file:public_test/public_test/data/dev_006/pos.sqlite?mode=ro", uri=True)
  cur = conn.cursor()
  # E.g. Monthly Revenue October 2025
  cur.execute("""
      SELECT ROUND(SUM(total_amount), 0)
      FROM orders
      WHERE strftime('%Y-%m', order_date) = '2025-10'
        AND status = 'COMPLETED'
  """)
  raw_rev = cur.fetchone()[0]
  ```

#### Metric B: Store `dev_010` (Normalized CSV)
- **Files**: `don_hang.csv`, `chi_tiet_don.csv`.
- **Cancellation Filter**: Orders with `trang_thai = 'da_huy'` or `da_tra_hang` must be explicitly excluded unless the question specifically requests cancelled order counts (e.g., `q_17743de8e260`: "6-2026 bị huỷ mấy đơn nhỉ?").
- **Independent Validation Logic**:
  ```python
  import csv
  cancelled = 0
  with open("public_test/public_test/data/dev_010/don_hang.csv", encoding="utf-8-sig") as f:
      reader = csv.DictReader(f)
      for r in reader:
          if r["ngay_tao"].startswith("2026-06") and r["trang_thai"] == "da_huy":
              cancelled += 1
  print("Cancelled count:", cancelled)
  ```

---

### 2.3 Work Package 3: Retail with Summary Quarantine (`WP-RETAIL-SUMMARY`)
Covers `dev_007` (`chi_tiet_hoa_don.csv`) and `dev_008` (`ChiTietHoaDon_1.xlsx`, `ChiTietHoaDon_2.xlsx`).

#### Critical Negative Test: Summary Row Filtering
- **Summary Row Marker**:
  - Vietnamese text in invoice code or product name: `r"(?i)(cộng ngày|tổng ngày|tổng cộng|ngày\s+\d{1,2}/\d{1,2}/\d{4})"`
- **Independent Reconciliation Check**:
  $$\sum \text{Transaction Rows} \stackrel{?}{=} \sum \text{Summary Rows}$$
  If the sum of individual line transactions equals the sum of `Tổng ngày` summary rows, the filter is **100% mathematically proven**. If they do not match, the discrepancy must be investigated before answering any revenue questions.

---

### 2.4 Work Package 4: Specialized Domain Workbooks (`WP-SPECIALIZED-OPS`)
Covers `dev_012` (Motorcycle repair) and `dev_014` (Electronics installment).

#### Metric A: Motorcycle Repair Metrics (`dev_012`)
- **Raw Files**: `SoSuaXe.xlsx`, `DanhSachTho.xlsx`.
- **Warranty Exclusion Rule**: Questions requesting "không tính xe quay lại bảo hành" (e.g. `q_05cde771f4c3`) MUST filter:
  `WHERE loai_sua_chua NOT LIKE '%bảo hành%'`
- **Mechanic Commission Formula**:
  $$\text{Commission}(T, M) = \sum \text{tien\_huê\_hong} \quad [\text{for mechanic } T \text{ in month } M]$$

#### Metric B: Installment Remaining Debt (`dev_014`)
- **Raw File**: `SoNo.xlsx`.
- **Aging Rule**: Filter contracts by `as_of_date` or current status where `so_tien_con_lai > 0`.
- **Trade-in Deductions (`ThuMayCu.xlsx`)**: When a question asks "cộng các khoản tiền thu máy cũ trừ vào đơn", independent verification must sum column `tien_thu_may` in `ThuMayCu.xlsx`.

---

## 3. Automated Negative Test Suite Requirements

Prior to deploying any new query templates, the automated test suite must run the following negative controls:

1. **Unanswerable Attribute Invariant**:
   - Query requesting gender in `dev_001`, `dev_005`, `dev_013` MUST output `abstain`.
   - Query requesting customer group in `dev_003` MUST output `abstain`.
   - Query requesting subjective quality ("thân thiện nhất") MUST output `abstain`.
2. **Cancelled Orders Isolation Test**:
   - Compare revenue with and without `status = 'CANCELLED'`. In any test store with cancelled orders, inclusion of cancelled orders MUST trigger an immediate test failure.
3. **Daily Summary Non-Duplication Test**:
   - Run raw daily aggregation with regex filter vs without regex filter. If the ratio is $\approx 2.0$, verify that the segregated table yields the clean $1.0\times$ total.
4. **Anchor Date Invariant**:
   - Queries with relative terms ("hôm nay", "tuần này") must strictly resolve relative to the question's `as_of_date` (Rulebook §4), NOT runtime system time.
