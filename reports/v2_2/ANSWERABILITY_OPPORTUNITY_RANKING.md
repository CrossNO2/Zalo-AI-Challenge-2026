# DATAMATE V2.2 — ANSWERABILITY OPPORTUNITY RANKING
## Multi-Criteria Decision Framework for V3.0 / Future Expansion

**Execution Mode:** STRICT READ-ONLY ANALYSIS  
**Repository:** `D:\Github\Zalo AI Challenge`  
**Target:** Maximize Verified Public Accuracy ($PA$) while strictly avoiding wrong answers ($PA = (N_{\text{correct}} - N_{\text{incorrect}}) / N_{\text{total}}$).

---

## 1. Evaluation Methodology

To maximize leaderboard performance safely, potential work packages are evaluated across five objective scoring dimensions (Scale 1–5, where 5 is best/easiest/safest):

1. **Volume Potential (Weight: 25%)**: Number of abstained questions that can be unlocked.
   - 5: >100 questions | 4: 75–100 | 3: 50–74 | 2: 25–49 | 1: <25
2. **Schema & ETL Simplicity (Weight: 25%)**: Cleanliness and normalization of raw data.
   - 5: Existing Silver table / clean SQLite | 4: Clean CSV relational | 3: Multi-month standard Excel | 2: Complex multi-header Excel | 1: Unstructured / ambiguous
3. **Data Quality & Summary Risk Safety (Weight: 25%)**: Freedom from hidden summary rows (`Cộng ngày`, `Tổng ngày`, `Tổng cộng`).
   - 5: Verified zero summary rows or already segregated | 4: Summary rows easily detectable via regex | 3: Summary rows mixed across multiple sheets | 2: Ambiguous row grains | 1: High risk of subtle double-counting
4. **Business Rule Clarity (Weight: 15%)**: Unambiguous definitions of metrics in Rulebook.
   - 5: Standard sum/count (revenue, order count, unit volume) | 4: Basic filtering (cancelled status, shift) | 3: AOV & percentages | 2: Complex debt/aging | 1: Subjective or missing definitions
5. **Validation Feasibility (Weight: 10%)**: Ease of establishing independent ground-truth verification scripts.
   - 5: Deterministic single-table sum/count | 4: Relational 2-table join | 3: Multi-file union with date alignment | 2: Complex financial logic | 1: Hard to audit independently

**Composite Priority Score (CPS)**:
$$\text{CPS} = 0.25 \times \text{Vol} + 0.25 \times \text{Schema} + 0.25 \times \text{Safety} + 0.15 \times \text{Clarity} + 0.10 \times \text{Val}$$

---

## 2. Work Package Prioritization Ranking [VERIFIED]

| Rank | Work Package Code | Scope / Target Domain | Question Volume | Vol (25%) | Schema (25%) | Safety (25%) | Clarity (15%) | Val (10%) | Composite Priority Score | Readiness Tier |
|:---:|:---|:---|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---|
| **1** | **WP-EXISTING-EXP** | Existing Silver Stores (`dev_001`, `dev_002`, `dev_004`, `dev_005`) | **108** | 5 (108 q) | 5 (Silver) | 5 (Segregated) | 5 (Counts/Items) | 5 (Direct SQL) | **5.00** | **TIER 1 (Immediate)** |
| **2** | **WP-RELATIONAL-CLEAN**| Clean Relational Stores (`dev_010` CSV, `dev_006` SQLite) | **170** | 5 (170 q) | 4.5 (DB/CSV) | 5 (No summaries) | 4.5 (Standard) | 5 (Relational) | **4.75** | **TIER 1 (Immediate)** |
| **3** | **WP-RETAIL-SUMMARY** | Retail Stores with Summary Filtering (`dev_007`, `dev_008`) | **159** | 5 (159 q) | 3.5 (CSV/XLSX) | 4 (Known `Tổng ngày`)| 4 (Standard sales) | 4 (Audit regex)| **4.10** | **TIER 2 (High Potential)** |
| **4** | **WP-SPECIALIZED-OPS** | Specialized Domain Workbooks (`dev_012` Repair, `dev_014` Installment)| **113** | 4 (113 q) | 3 (XLSX) | 3.5 (Sheet totals) | 3.5 (Commissions) | 3.5 (Cross-sheet)| **3.50** | **TIER 2 (High Potential)** |
| **5** | **WP-MULTI-STORE-FB** | High-Volume F&B and Multi-sheet (`dev_003` F&B, `dev_011` Phone, `dev_013` Baby)| **226** | 5 (226 q) | 2.5 (Complex) | 3.5 (Varied) | 3 (COGS/shifts) | 3 (Multi-sheet) | **3.35** | **TIER 3 (Medium Priority)**|
| **6** | **WP-FINANCIAL-RULES** | Complex Financial Queries (Profit/COGS, Debt Aging across all stores) | **52** | 3 (52 q) | 3 (Mixed) | 3 (Boundary risk) | 2 (Unclear rules) | 2 (Edge cases) | **2.65** | **TIER 4 (Needs Spec)** |
| **7** | **WP-MISSING-DATA** | Guaranteed Missing Data & Subjective Questions | **13** | 1 (13 q) | 1 (N/A) | 5 (Keep abstain)| 1 (Missing data) | 5 (Trivial) | **2.30** | **EXCLUDE (Keep Abstain)** |

---

## 3. Deep-Dive on Top Work Packages

### 3.1 Work Package 1: Existing Silver Expansion (`WP-EXISTING-EXP`)
- **Scope**: 108 questions across `dev_001`, `dev_002`, `dev_004`, `dev_005`.
- **Why Rank #1**:
  - The tables are already clean, normalized, and partitioned in `canonical_v2_1.db`.
  - Daily summary rows in `dev_001` are already quarantined (`quarantine_records`).
  - No new data pipelines or ETL code required.
  - Covers order count questions (`COUNT(DISTINCT order_id)`), item sales volume (e.g. PVC pipe types in `dev_004`), and top product queries.
- **Estimated PA Impact**: Up to $+0.108$ if all 108 questions are unlocked.
- **Risk Level**: **EXTREMELY LOW** (Safe execution, immediate return).

### 3.2 Work Package 2: Clean Relational Integration (`WP-RELATIONAL-CLEAN`)
- **Scope**: 170 questions across `dev_006` (111 questions) and `dev_010` (59 questions).
- **Why Rank #2**:
  - `dev_006`: Stored in a single, well-structured SQLite database (`pos.sqlite`).
  - `dev_010`: Pristine, normalized CSV files (`don_hang.csv`, `chi_tiet_don.csv`, `khach_hang.csv`, `san_pham.csv`, `thanh_toan.csv`).
  - V2.1 census confirmed **zero embedded summary rows** (`VERIFIED_ABSENT`).
  - Clean relational joins between orders and line items.
- **Estimated PA Impact**: Up to $+0.170$.
- **Risk Level**: **VERY LOW** (Standard relational ETL, zero summary pollution).

### 3.3 Work Package 3: Retail with Known Summary Segregation (`WP-RETAIL-SUMMARY`)
- **Scope**: 159 questions across `dev_007` (60 questions) and `dev_008` (99 questions).
- **Why Rank #3**:
  - High question volume.
  - V2.1 audit explicitly located and verified summary patterns: `Tổng ngày` rows in `chi_tiet_hoa_don.csv` (`dev_007`) and `ChiTietHoaDon_1 & 2` (`dev_008`).
  - Quarantine pattern established in V2.1 for `dev_001` and `dev_009` can be reused directly to isolate summary rows into quarantine tables before Silver loading.
- **Estimated PA Impact**: Up to $+0.159$.
- **Risk Level**: **LOW TO MEDIUM** (Requires summary quarantine pattern enforcement).

### 3.4 Work Package 4: Specialized Domain Workbooks (`WP-SPECIALIZED-OPS`)
- **Scope**: 113 questions across `dev_012` (50 questions) and `dev_014` (63 questions).
- **Domain Specifics**:
  - `dev_012` (Motorcycle repair): Queries on mechanic commission ("huê hồng") in `DanhSachTho.xlsx` and vehicle repair log in `SoSuaXe.xlsx` (filtering out warranty returns "bảo hành").
  - `dev_014` (Electronics & Installments): Queries on trade-in machine buybacks (`ThuMayCu.xlsx`), installment contracts (`SoNo.xlsx`), and sales (`SoBanHang.xlsx`).
- **Estimated PA Impact**: Up to $+0.113$.
- **Risk Level**: **MEDIUM** (Domain-specific formulas must be strictly validated).

---

## 4. Cumulative Roadmap Projection

| Phase / Milestones | Work Packages Included | Potential Unlocked Questions | Cumulative Verified Answers | Projected Public Accuracy ($PA$) |
|:---|:---|:---:|:---:|:---:|
| **Baseline (V2.1)**| `dev_001` & `dev_009` Monthly Revenue | 24 | 24 | **+0.0240** |
| **Phase A** | + WP-EXISTING-EXP (`dev_001, 002, 004, 005` expand)| 108 | 132 | **+0.1320** |
| **Phase B** | + WP-RELATIONAL-CLEAN (`dev_006, dev_010`) | 170 | 302 | **+0.3020** |
| **Phase C** | + WP-RETAIL-SUMMARY (`dev_007, dev_008`) | 159 | 461 | **+0.4610** |
| **Phase D** | + WP-SPECIALIZED-OPS (`dev_012, dev_014`) | 113 | 574 | **+0.5740** |
| **Phase E** | + WP-MULTI-STORE-FB (`dev_003, dev_011, dev_013`) | 226 | 800 | **+0.8000** |
| **Guaranteed Abstains**| `MISSING_SOURCE_DATA` + Unclarified Rules | 65 | Abstain (0 penalty) | Safe Boundary |

*Note: Projections assume 100% precision through strict independent validation gates before promotion.*
