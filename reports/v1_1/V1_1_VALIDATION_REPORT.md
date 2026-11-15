# DATAMATE V1.1 SUBMISSION VALIDATION REPORT

**Project:** DataMate — Zalo AI Challenge 2026  
**Artifact:** `submissions/v1_1/submission.jsonl`  
**Manifest:** `submissions/v1_1/manifest.json`  
**Execution Date:** 2026-11-02  
**Validation Verdict:** **PASS (12/12 CHECKS)**  

---

## 1. D1 — Historical Submission Invariance Verification

Prior submissions V0 and V1 were audited to ensure zero modifications occurred during V1.1 generation:

- `submissions/v0/submission.jsonl`: `f258da965b559919d8184b06ad25c00480c437702ac8d3f877cf01e78a9ae9bd` (MATCHES HISTORICAL)
- `submissions/v0/manifest.json`: `0e09910e3a4b46a64957881b85c53e6ccde008e5d0d0c0720b40ac373ecd81b4` (MATCHES HISTORICAL)
- `submissions/v1/submission.jsonl`: `390ded5e94206fa5b5d0eac56aaf5ea5d0e510fe3950db3ff44f6b200cbd849a` (MATCHES HISTORICAL)
- `submissions/v1/manifest.json`: `5099428a2ff682acb81e948ef6e72d6869a0ba89190057f0125ebe45f836b20c` (MATCHES HISTORICAL)

---

## 2. D2 — Verification of the 11 Modified Revenue Predictions

Every modified question was validated across dual independent execution engines:
1. SQLite query engine with `[Đối tác] NOT LIKE 'Tổng ngày%'` and `[Trạng thái đơn] NOT IN ('hủy đơn', 'trả hàng')`.
2. Pandas engine on raw CSV `danh_sach_hoa_don.csv` excluding `Đối tác.str.startswith('Tổng ngày')` and applying standard transaction deduplication (`drop_duplicates()`).

Both computation methods matched identically to the exact integer value for all 11 questions:

1. `q_0b0081426a17`: `12718000` (SQLite: 12,718,000 | CSV: 12,718,000 | Match: YES)
2. `q_0bac8c88238d`: `15375000` (SQLite: 15,375,000 | CSV: 15,375,000 | Match: YES)
3. `q_318e4b474262`: `15613000` (SQLite: 15,613,000 | CSV: 15,613,000 | Match: YES)
4. `q_5cb9576befc6`: `496397000` (SQLite: 496,397,000 | CSV: 496,397,000 | Match: YES)
5. `q_8620011d3670`: `605636000` (SQLite: 605,636,000 | CSV: 605,636,000 | Match: YES)
6. `q_88aeb2f7b1a7`: `17772000` (SQLite: 17,772,000 | CSV: 17,772,000 | Match: YES)
7. `q_a13017cca903`: `1989283000` (SQLite: 1,989,283,000 | CSV: 1,989,283,000 | Match: YES)
8. `q_acfd51bb9870`: `10601000` (SQLite: 10,601,000 | CSV: 10,601,000 | Match: YES)
9. `q_c04e8d3d46b0`: `553833500` (SQLite: 553,833,500 | CSV: 553,833,500 | Match: YES)
10. `q_c4b294bc0479`: `1467067000` (SQLite: 1,467,067,000 | CSV: 1,467,067,000 | Match: YES)
11. `q_d29c19d6d13e`: `1798595000` (SQLite: 1,798,595,000 | CSV: 1,798,595,000 | Match: YES)

---

## 3. D3 — Difference and Integrity Audit against V1

An automated comparison between `submissions/v1/submission.jsonl` and `submissions/v1_1/submission.jsonl` was executed:
- **Total records:** 1,000
- **Unchanged records:** Exactly 989 records
- **Changed records:** Exactly 11 records
- **Authorized Question IDs:** All 11 changed records matched the authorized change set:
  `['q_0b0081426a17', 'q_0bac8c88238d', 'q_318e4b474262', 'q_5cb9576befc6', 'q_8620011d3670', 'q_88aeb2f7b1a7', 'q_a13017cca903', 'q_acfd51bb9870', 'q_c04e8d3d46b0', 'q_c4b294bc0479', 'q_d29c19d6d13e']`
- **Unauthorized Changes:** 0

---

## 4. D4 — Official Competition Format Validation

Validation suite executed via `scripts/submission_validator.py`:

```
============================================================
SUBMISSION VALIDATION SUMMARY
============================================================
Total checks: 12
Passed: 12
Warnings: 0
Failed: 0
Errors: 0

Check Details:
[PASS] file_exists
[PASS] line_count_exact (1,000 lines)
[PASS] json_validity_all_lines
[PASS] required_keys_present (id, answer)
[PASS] valid_ids_match_test_set (1,000/1,000)
[PASS] id_ordering_exact (matches test order)
[PASS] answer_type_validity (int, float, str, list, null)
[PASS] no_nan_or_infinity
[PASS] unanswerable_format_valid
[PASS] utf8_encoding_clean
[PASS] no_forbidden_leakage_strings
[PASS] manifest_checksum_match

RESULT: ALL 12 CHECKS PASSED. Ready for submission.
```

---

## 5. Artifact Summary & Cryptographic Hashes

- **Submission File:** `submissions/v1_1/submission.jsonl`
  - **SHA256:** `5a850ca7ca7c93f8f8d7248d513f44a555a5844a3626cdbcf45857d4226e13cf`
  - **Size:** 31,480 bytes
  - **Record Count:** 1,000 lines (UTF-8, no BOM)
- **Manifest File:** `submissions/v1_1/manifest.json`
  - **SHA256:** `f0de6af67ac8b68e05664a095bb857f848cfbe3114979a891de3524aaa60f18f`
  - **Size:** 1,353 bytes
