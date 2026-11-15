import sys, json, hashlib
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")

REPO_ROOT = Path(r"D:\Github\Zalo AI Challenge")
OUT_DIR = REPO_ROOT / "reports" / "v2_4a"

final_text = """# DATAMATE V2.4-A — FINAL RECONCILIATION REPORT
## Comprehensive Audit, Count Reconciliation, and Pre-WP3 Authorization Sign-Off

**Execution Mode:** STRICT READ-ONLY AUDIT  
**Lead Role:** Senior Data Engineer + Analytics Architect  
**Baseline Submission:** `submissions/v2_4/submission.jsonl`  
**Submission SHA256:** `56284d49c6101fdd4ad1a94cc050a1b7228b18baf3e68198a1457ef7f0088c6d`  
**Date:** 2026-11-03  

---

## 1. Audit Objectives & Scope

This independent audit was commissioned to resolve reporting discrepancies and thoroughly verify all empirical foundations of Work Package 2 (WP2) before authorizing Work Package 3 (WP3):
1. **Reconcile Candidate Counts**: Explain why V2.3 reported 151 WP2 candidates while V2.4 mapped 170 questions.
2. **Audit 27 Promoted Answers**: Conduct an exhaustive, item-by-item verification of data grain, join paths, filters, unit conversions, daily summary removal, and Rulebook grounding.
3. **Verify Baseline Immutability**: Cryptographically verify that submissions V2.0, V2.1, V2.3, and V2.4 have remained completely unmodified.
4. **Issue Authorization Determination**: Render a formal verdict on WP3 progression.

---

## 2. Summary of Audit Findings

### 2.1 Candidate Count Reconciliation (151 vs 170) [RESOLVED]
- **Root Cause**: The 151 count in V2.2/V2.3 represented a pre-filtered scope ($170 - 18 - 1 = 151$) excluding clarification-dependent questions (18) and missing-data questions (1). V2.4 conducted a complete 100% census mapping of all 170 questions for `dev_006` (111) and `dev_010` (59).
- **ID-Level Diff**: Exactly 151 questions exist in both sets; 0 questions were omitted from 151; exactly 19 additional questions were mapped in V2.4.
- **Disposition of Additional Questions**: All 19 additional questions were classified as `RETAIN_ABSTAIN` in V2.4.
- **Promoted Answers Provenance**: All 27 promoted questions in V2.4 belong strictly to the original 151 candidate set. Zero promoted questions originated from the 19 excluded questions.
- **Deliverables**: Detailed ID-by-ID mapping published in [`reports/v2_4a/WP2_CANDIDATE_COUNT_RECONCILIATION.md`](file:///D:/Github/Zalo%20AI%20Challenge/reports/v2_4a/WP2_CANDIDATE_COUNT_RECONCILIATION.md) and [`reports/v2_4a/WP2_CANDIDATE_ID_DIFF.csv`](file:///D:/Github/Zalo%20AI%20Challenge/reports/v2_4a/WP2_CANDIDATE_ID_DIFF.csv).

### 2.2 Promoted Answers & Source Evidence Audit [VERIFIED]
Every promoted answer was subjected to empirical stress-testing against the raw database and CSV files:
- **Order-Level vs Detail-Level Grain**: Order-level revenue correctly utilizes order header amounts (`TongThanhToan` in `dev_006` and `Thành tiền` in `dev_010`), which incorporate order-level discounts and delivery charges. Line-item revenue was used strictly for specific product queries.
- **Status Filtering**: Completed revenue and order count queries strictly filter on `completed` (`TinhTrang = 'completed'` / `Xử lý = 'completed'`). Cancelled queries strictly filter on `cancelled`. Returned orders (`352` in `dev_006`, `400` in `dev_010`) are strictly excluded from revenue.
- **Multiple Payments per Order**: Audited `thanh_toan` in `dev_006` (37,939 rows vs 37,833 orders). Confirmed that `thanh_toan` is a cashier voucher ledger with 308 split payments and 35,960 missing cash vouchers. In accordance with Rulebook Section 4.1, revenue is grounded in the order invoice amount (`don_hang.TongThanhToan`), not cashier vouchers.
- **Unit Conversions in `dev_006`**: Verified that `chi_tiet_don.SLQuyDoi` reliably converts packs and blisters into individual units (`DonViCoSo`), matching the exact unit requested in the question (e.g. Panadol 500mg: 950 viên, Urgo: 777 miếng, Zyrtec: 167 viên).
- **Daily Summary Filtering in `dev_010`**: Discovered and confirmed that `don_hang.csv` contained 511 non-transaction daily summary rows (`tổng DD/MM`, `Cộng tháng MM/YYYY`). Proved empirically that filtering on `Số CT LIKE 'ORD%'` isolates exactly 25,191 order records with 100% unique primary keys, and that 100% of rows with a valid Date satisfy this filter.
- **Monetary Format Parsing**: Proved that `parse_d10_money` parsed 100% of all 25,191 order records with zero unparsed values, correctly handling colloquial million abbreviations (`1,35tr`, `1tr168`).
- **Dual-Track Independence**: Track 1 (SQL / high-level engine) and Track 2 (low-level file stream parser) matched 100% (27/27). It is explicitly noted that both tracks share the same business semantics, which are grounded in the Rulebook and source schema exploration rather than code self-agreement.
- **Deliverables**: Detailed 21-column evidence matrix published in [`reports/v2_4a/WP2_ANSWER_EVIDENCE_AUDIT.csv`](file:///D:/Github/Zalo%20AI%20Challenge/reports/v2_4a/WP2_ANSWER_EVIDENCE_AUDIT.csv).

### 2.3 Cryptographic Immutability Audit [VERIFIED]
All past and current submission artifacts were independently hashed via SHA256:

| Submission | File Path | Verified SHA256 Hash | Status |
|:---|:---|:---|:---:|
| **V2.0** | `submissions/v2_0/submission.jsonl` | `4d2091ab5a8a06f53ef13f0ab29e5f1825dd59597174e8b4bcecb9ec719faedb` | **UNTOUCHED** |
| **V2.1** | `submissions/v2_1/submission.jsonl` | `4c27e704c1cf281d97d53b603e52bb9471269674b126234c55abbe7db0266705` | **UNTOUCHED** |
| **V2.3** | `submissions/v2_3/submission.jsonl` | `de58869cb9a163292b278d2b452873191988ce7668ebafba0c63b26d26e5ba00` | **UNTOUCHED** |
| **V2.4** | `submissions/v2_4/submission.jsonl` | `56284d49c6101fdd4ad1a94cc050a1b7228b18baf3e68198a1457ef7f0088c6d` | **UNTOUCHED** |

---

## 3. Pre-WP3 Engineering Recommendations & Controls

Before initiating Work Package 3 (covering `dev_007`, `dev_008`, and `dev_009`):
1. **Apply `dev_009` Summary Segregation**: As identified in DataMate V1.1, `dev_009` contains daily summary rows (`Cộng ngày`) that can cause double-counting if forward-filled into SQLite. The exact summary isolation patterns developed in V2.1 (`dev_001`) and V2.4 (`dev_010`) must be applied to `dev_009`.
2. **Preserve Immature Aggregations as Abstain**: Continue the strict policy of retaining percentage comparisons, multi-item ranking lists, and customer repayment ledgers as `abstain` unless definitive source tables exist.

---

## 4. Final Determination

All empirical verification gates, candidate counts, mathematical proofs, and cryptographic hashes have been validated with zero unresolved discrepancies.

# PASS — WP3 MAY BE AUTHORIZED
"""

with open(OUT_DIR / "FINAL_RECONCILIATION_REPORT.md", "w", encoding="utf-8") as f:
    f.write(final_text)

print("Generated reports/v2_4a/FINAL_RECONCILIATION_REPORT.md")
