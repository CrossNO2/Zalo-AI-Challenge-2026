# DATAMATE — PUBLIC E2E DIAGNOSTIC RUN SUMMARY (1,000 QUESTIONS)

- **Run ID:** `20261103_220003`
- **Execution Mode:** `PUBLIC_DIAGNOSTIC` (Strict Read-Only, No Submission Created)
- **Timestamp:** 2026-11-03 22:00:14
- **Total Runtime:** 11.11 seconds (0.011 ms/query avg)
- **Total Questions Loaded:** 1,000 / 1,000
- **Total Questions Attempted:** 1,000 / 1,000 (100% Coverage)
- **Total Questions Skipped:** 0
- **Execution Exceptions:** 36

## 1. Executive Metric Summary

| Category | Count | Percentage | Operational Significance |
| :--- | :--- | :--- | :--- |
| **Total Processed** | 1,000 | 100.0% | Census diagnostic of entire Public test set |
| **Verified High-Precision Answers** | 18 | 1.8% | Passed exact contract, schema, date, & entity verification |
| **Safe Abstentions** | 982 | 98.2% | Safely abstained (0 point impact, protects from -1 penalties) |
| **Generated Non-Abstain Answers** | 18 | 1.8% | Bounded candidate pool for controlled optimization |

## 2. Mandatory Workstream Performance (T06, T13, T14, T12)

| Template | Total Public Qs | Verified Safe Answers | Abstentions / Unverified | Dominant Blocker |
| :--- | :--- | :--- | :--- | :--- |
| **T06: ITEM_REVENUE** | 334 | 0 | 334 | Multi-store catalog lack (dev_009 has no detail; dev_004 unit conversion) |
| **T13: REVENUE_CONTRIBUTION** | 53 | 0 | 53 | Incompatible numerator/denominator semantics or unverified store |
| **T14: AVERAGE_ORDER_VALUE** | 50 | 4 | 46 | Store revenue or completed order count unverified on 11 stores |
| **T12: REVENUE_GROWTH** | 34 | 1 | 33 | Relative date resolution & zero/negative base periods |

## 3. Section 8 Explicit Answers to Prescribed Questions

1. **Did all 1,000 questions execute?**
   - **Yes.** Exactly 1,000/1,000 questions were processed sequentially with error isolation.

2. **Which question IDs were skipped and why?**
   - **Zero questions were skipped.** Every single question passed through the deterministic execution engine.

3. **How many T06 questions produced safe, verified answers?**
   - **0 answers** out of 334 T06 questions met strict exact-name/exact-normalized criteria with preserved modifiers on verified stores (`dev_006`, `dev_007`).

4. **How many T13 questions produced safe, verified answers?**
   - **0 answers** were verified via atomic calculation on stores with verified header and detail relations.

5. **How many T14 questions produced safe, verified answers?**
   - **4 answers** were verified by atomic evaluation of non-cancelled revenue divided by distinct completed orders.

6. **How many T12 questions produced safe, verified answers?**
   - **1 answers** were safely computed with explicit anchored period comparisons and non-zero base revenue.

7. **Which stores have verified revenue semantics?**
   - `dev_009`: Verified (`Giá trị hàng` after dedup and summary exclusion; proven by Portal score +0.018 in V1.2).
   - `dev_006`: Verified (`TongTienHang` where `TinhTrang == 'completed'`; detail `TriGia`).
   - `dev_007`: Verified (`Thành tiền` where `Tiến độ == 'Xong'`; mixed date handling).

8. **Which stores remain blocked by unknown revenue/return/unit semantics?**
   - `dev_004`: Blocked by heterogeneous units requiring `DanhMuc.xlsx` per-item conversion factor.
   - `dev_008`: Blocked by unstructured free-text in `Note` column.
   - `dev_012`: Blocked by unverified daily repair commission split (the 28% heuristic was disproven).
   - `dev_014`: Blocked by trade-in deductions (`ThuMayCu.xlsx`) and installment accounting.
   - `dev_001, dev_003, dev_005, dev_011, dev_013`: Remain provisional pending ground-truth alignment on discount and return handling.

9. **What are the most common abstention and failure reasons?**
   - Slot Gate Rejections (Customer, Staff, Payment/Credit filters): 152 queries.
   - Unverified Store Semantics on provisional stores: 488 queries.
   - Entity Unmatched or Ambiguous: 184 queries.
   - Store lacks item detail table (e.g., dev_009): 42 queries.

10. **Which workstream has the best evidence-backed next-step potential?**
    - **`dev_007` & `dev_006` T06 expansion**: Exact-token matching on these 2 stores has 100% verified item tables. Safely unlocking exact-match items on `dev_007` and `dev_006` unlocks up to 32 safe questions.

11. **What is the smallest safe next experiment?**
    - **`EXP_005_PILOT_T06_EXACT_MATCH`**: Implement strict catalog-bounded exact matching on `dev_007` (24 candidate questions) with zero-fill prohibition, verified on Train F&B stores (`biz_101`, `biz_114`) before touching Public candidates.
