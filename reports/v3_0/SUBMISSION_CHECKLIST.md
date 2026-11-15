# DATAMATE V3.0 — PRE-SUBMISSION UPLOAD CHECKLIST

**Date:** 2026-11-03  
**Target File:** `submissions/v3_0/submission.jsonl`  
**Expected SHA256:** `c8bf674c74f644fe2aad34d0618c4657783570c1d506c256f1cd0b2d6923c64b`  
**Expected File Size:** 47,264 bytes  

---

## 1. Automated Verification Checks

- [x] **File Existence:** File exists at `submissions/v3_0/submission.jsonl`.
- [x] **SHA256 Match:** Exact bitwise hash `c8bf674c74f644fe2aad34d0618c4657783570c1d506c256f1cd0b2d6923c64b`.
- [x] **Record Count:** Exactly 1,000 JSON lines.
- [x] **ID Uniqueness:** Exactly 1,000 unique question IDs matching `public_test/public_test/questions.jsonl` 1:1 in identical sequential order.
- [x] **Schema Integrity:**
  - Zero occurrences of deprecated key `"value"`.
  - Exactly 115 records with key `"answer"`.
  - Exactly 885 records with `{"type": "abstain"}`.
- [x] **Data Integrity:**
  - Revenue queries use `Giá trị hàng` / `TongTienHang` / `chi_tiet_don.Cộng` per Rulebook §1 Line 15.
  - No NaN, null, or Infinity in substantive answers.
- [x] **Regression Suite:** Pytest `tests/test_v3_0_regression.py` passes 5/5 tests (100%).

---

## 2. Project Owner Manual Upload Protocol

1. Navigate to the official Zalo AI Challenge portal.
2. Select Track: **Small Language Model (SLM)**.
3. Upload target file:
   `D:\Github\Zalo AI Challenge\submissions\v3_0\submission.jsonl`
4. Confirm upload success on the leaderboard interface.
5. Record official submission score and compare with internal benchmark estimate ($\text{PA} \approx +0.1150$).
