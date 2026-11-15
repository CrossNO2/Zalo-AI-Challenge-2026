# DATAMATE V2.2 — ABSTAIN DISTRIBUTION REPORT
## Comprehensive Census and Taxonomy of 976 Abstained Public Test Questions

**Execution Mode:** STRICT READ-ONLY ANALYSIS  
**Benchmark Target:** Zalo AI Challenge 2026 (DataMate V2.1 Baseline)  
**Baseline Submission:** `submissions/v2_1/submission.jsonl` (SHA256: `4c27e704c1cf281d97d53b603e52bb9471269674b126234c55abbe7db0266705`)  
**Total Questions in Evaluation:** 1,000  
**Answered Questions in V2.1:** 24 (24 verified correct, 0 verified incorrect, PA = +0.0240)  
**Abstained Questions Analyzed:** 976 (100.0% census completed)

---

## 1. Executive Summary

In DataMate V2.1, 24 questions were submitted with substantive answers (yielding a 100% verified accuracy on submitted answers and Public Accuracy $PA = +0.0240$), while 976 questions were safely abstained to prevent false positives and severe scoring penalties ($PA = (N_{\text{correct}} - N_{\text{incorrect}}) / N_{\text{total}}$).

This discovery report provides an exhaustive, read-only census and classification of all **976 abstained questions**. Every single question has been evaluated across five orthogonal dimensions:
1. **Business ID**: Source store and business domain (13 stores).
2. **Business Intent**: Underlying query goal (revenue, order counts, product ranking, commissions, AOV, percentage changes, etc.).
3. **Metric & Aggregation Type**: Mathematical operation required (SUM, COUNT_DISTINCT, RATIO, RANK, ARGMAX).
4. **Time Window**: Temporal framing (DAY, WEEK, MONTH, QUARTER, YEAR, or STATIC).
5. **Feasibility Tier**: Feasibility based on available schema, clean registers, and business rules.

All claims in this report are tagged with epistemic markers: `[VERIFIED]`, `[REPORTED]`, `[INFERRED]`, or `[UNKNOWN]`.

---

## 2. Global Distribution Breakdowns

### 2.1 Feasibility Tier Distribution [VERIFIED]

Every question is assigned to one of four feasibility tiers:
- **`FEASIBLE_EXISTING_SCHEMA`** (108 questions, 11.1%): The business already has Silver tables ingested into `canonical_v2_1.db` (`dev_001`, `dev_002`, `dev_004`, `dev_005`). Answering these requires adding query templates/SQL operators for order counts, product rankings, and item units.
- **`FEASIBLE_WITH_SCHEMA_MAPPING`** (803 questions, 82.3%): Raw tabular data exists in clean CSV, SQLite, or Excel workbooks. Answering requires Bronze-to-Silver ETL mapping and summary-row isolation where applicable.
- **`FEASIBLE_WITH_BUSINESS_RULE_CLARIFICATION`** (52 questions, 5.3%): Questions involving complex profit accounting (COGS formulas) or cumulative debt/installment aging boundaries requiring formal specification.
- **`MISSING_SOURCE_DATA`** (13 questions, 1.3%): Intrinsically unanswerable questions due to missing demographic attributes (gender in `dev_001`, `dev_005`, `dev_013`; customer group in `dev_003`; address in `dev_001`) or subjective qualitative questions ("thân thiện nhất"). Must remain strictly `abstain`.

| Feasibility Tier | Question Count | Percentage | Primary Action Required |
|:---|:---:|:---:|:---|
| `FEASIBLE_WITH_SCHEMA_MAPPING` | 803 | 82.27% | Build Silver tables & query handlers for unmapped stores |
| `FEASIBLE_EXISTING_SCHEMA` | 108 | 11.07% | Expand SQL semantic patterns on existing Silver models |
| `FEASIBLE_WITH_BUSINESS_RULE_CLARIFICATION` | 52 | 5.33% | Formalize debt/profit business rules before enabling |
| `MISSING_SOURCE_DATA` | 13 | 1.33% | Permanently abstain (guarantees 0 penalty) |
| **Total** | **976** | **100.00%** | |

---

### 2.2 Distribution by Business ID [VERIFIED]

The 976 abstained questions span 13 distinct candidate businesses (`dev_009` has 0 abstains as it was 100% answered in V2.0/V2.1).

| Business ID | Business Type | Source Files / Format | Total Abstains | Existing Silver | Schema Mapping | Rule Clarification | Missing Data |
|:---|:---|:---|:---:|:---:|:---:|:---:|:---:|
| `dev_001` | Pharmacy / Retail | Excel (So_chi_tiet, DanhMuc) | 84 | 31 | 49 | 0 | 4 |
| `dev_002` | Beverage / Coffee | Excel (17 monthly BanHang) | 41 | 17 | 24 | 0 | 0 |
| `dev_003` | F&B / Restaurant | Excel (BanHang, BaoCaoCa, ton_kho) | 129 | 0 | 111 | 18 | 0 |
| `dev_004` | Construction / Pipes | Excel (SoBanHang, BangGia, TonKho) | 96 | 33 | 63 | 0 | 0 |
| `dev_005` | Pharmacy / Medicine | Excel (17 monthly BanHang, Thuoc) | 87 | 27 | 56 | 0 | 4 |
| `dev_006` | Grocery / POS | SQLite (`pos.sqlite`) | 111 | 0 | 97 | 14 | 0 |
| `dev_007` | Fashion / Clothes | CSV (chi_tiet_hoa_don, nhap_hang) | 60 | 0 | 59 | 0 | 1 |
| `dev_008` | Restaurant / Food | Excel (ChiTietHoaDon, NhapHang) | 99 | 0 | 93 | 5 | 1 |
| `dev_010` | Retail / Multi-category| CSV (don_hang, chi_tiet, khach) | 59 | 0 | 54 | 4 | 1 |
| `dev_011` | Mobile Phones | Excel (`SoBanHang.xlsx`) | 40 | 0 | 40 | 0 | 0 |
| `dev_012` | Motorcycle Repair | Excel (SoSuaXe, DanhSachTho) | 50 | 0 | 49 | 0 | 1 |
| `dev_013` | Mom & Baby Retail | Excel (BanHang 2025/2026, QuanLy) | 57 | 0 | 56 | 0 | 1 |
| `dev_014` | Electronics / Install | Excel (SoBanHang, SoNo, ThuMayCu) | 63 | 0 | 52 | 11 | 0 |
| **Total** | | | **976** | **108** | **803** | **52** | **13** |

---

### 2.3 Distribution by Business Intent [VERIFIED]

| Business Intent | Count | % of Abstains | Description & Examples |
|:---|:---:|:---:|:---|
| `GENERAL_ANALYTICS` | 366 | 37.50% | Multi-dimensional queries, item category sales, filtered counts |
| `COMPARISON_PERCENTAGE`| 183 | 18.75% | Period-over-period percentage growth, channel share, ratio |
| `REVENUE` | 126 | 12.91% | Monthly, daily, or specific shift revenue totals |
| `ORDER_COUNT` | 62 | 6.35% | Total orders, completed vs cancelled order counts |
| `PRODUCT_RANKING` | 44 | 4.51% | Top/bottom selling products, most popular dishes/items |
| `DEBT_RECEIVABLES` | 41 | 4.20% | Customer debt ledger, remaining installment debt, overdue fees |
| `GENDER_DEMOGRAPHICS` | 34 | 3.48% | Customer gender breakdown (partially unanswerable per Rulebook) |
| `SERVICE_COMMISSION` | 23 | 2.36% | Motorcycle mechanic commission ("huê hồng") and repair counts |
| `QUANTITY_SOLD` | 19 | 1.95% | Specific item volume (e.g. number of PVC pipes, packs, cans) |
| `SHIFT_SALES` | 14 | 1.43% | Shift sales comparisons (ca sáng vs ca chiều) |
| `CUSTOMER_COUNT` | 14 | 1.43% | Unique customers, repeat buyers (>= 4 orders) |
| `AOV` | 12 | 1.23% | Average order value ("trung bình mỗi đơn", "bình quân 1 phiếu") |
| `PROFIT` | 11 | 1.13% | Gross/net profit, margins ("lợi nhuận", "lãi gộp", "lãi ròng") |
| `PURCHASE_COST` | 10 | 1.02% | Procurement expenditure, top suppliers, import costs |
| `DATE_LOOKUP` | 6 | 0.61% | Specific date with highest sales or first transaction |
| `INVENTORY` | 4 | 0.41% | Current stock level, out-of-stock count |
| `UNANSWERABLE_SUBJECTIVE`| 4 | 0.41% | Subjective qualities ("nhân viên thân thiện nhất") |
| `CUSTOMER_GROUP` | 2 | 0.20% | VIP customer segmentation (unanswerable for `dev_003`) |
| `PAYMENT_METHOD` | 1 | 0.10% | Cash vs bank transfer split |
| **Total** | **976** | **100.00%** | |

---

### 2.4 Distribution by Time Window [VERIFIED]

| Time Window | Count | % of Abstains | Evaluation / Query Rules |
|:---|:---:|:---:|:---|
| `MONTH` | 339 | 34.73% | Monthly aggregations (`YYYY-MM`). Highly reliable. |
| `DAY` | 187 | 19.16% | Daily queries (specific dates or "hôm nay" via Rulebook anchor). |
| `WEEK` | 47 | 4.82% | Weekly queries ("tuần này", "tuần rồi"). Uses ISO week boundaries. |
| `QUARTER` | 22 | 2.25% | Quarterly queries (`Q1` to `Q4`). |
| `YEAR` | 10 | 1.02% | Full-year totals (2025, 2026). |
| `OTHER` / `STATIC` | 371 | 38.01% | Snapshot inventory, overall rankings, lifetime customer metrics. |
| **Total** | **976** | **100.00%** | |

---

## 3. High-Leverage Strategic Findings

1. **Low-Hanging Fruit in Existing Silver Stores (108 Questions) [VERIFIED]:**
   - Stores `dev_001`, `dev_002`, `dev_004`, and `dev_005` are already parsed into Bronze and Silver in `canonical_v2_1.db`.
   - V2.1 only executed SQL for high-confidence monthly revenue questions on these stores.
   - 108 questions asking for order counts (`COUNT(DISTINCT order_id)`), daily revenue, item quantities sold (e.g. PVC pipe types in `dev_004`), and top products can be served immediately with zero ETL overhead, using existing clean data models.

2. **Clean Relational Stores Ready for Direct Silver Ingestion (170 Questions) [VERIFIED]:**
   - `dev_010` (59 questions): Fully normalized, pristine CSV files (`don_hang.csv`, `chi_tiet_don.csv`, `khach_hang.csv`, `san_pham.csv`, `thanh_toan.csv`) with zero embedded summary rows.
   - `dev_006` (111 questions): Single clean SQLite database (`pos.sqlite`) with relational tables (`orders`, `order_details`, `products`, `customers`).
   - These two stores alone represent 170 potential high-accuracy answers with zero summary contamination risk.

3. **Guaranteed Abstains (13 Questions) [VERIFIED]:**
   - 4 subjective questions ("nhân viên thân thiện nhất", etc.) have no factual data field in any source file.
   - 9 questions query customer gender (`dev_001`, `dev_005`, `dev_013`), customer group (`dev_003`), or customer address (`dev_001`), which are explicitly confirmed missing per Rulebook §7 and §17.
   - Maintaining these 13 questions as strict `abstain` avoids a guaranteed score penalty of $-0.0130$.

---

## 4. Deliverables Index

- Full Question-by-Question Census: `reports/v2_2/ABSTAIN_QUESTION_TAXONOMY.csv` (976 rows)
- Source File and Schema Coverage Matrix: `reports/v2_2/SCHEMA_COVERAGE_MATRIX.csv` (163 rows)
- Prioritized Opportunity Ranking: `reports/v2_2/ANSWERABILITY_OPPORTUNITY_RANKING.md`
- Independent Verification Plan: `reports/v2_2/INDEPENDENT_VALIDATION_DESIGN.md`
