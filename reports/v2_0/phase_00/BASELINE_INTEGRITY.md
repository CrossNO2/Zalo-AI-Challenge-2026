# DATAMATE V2.0 — PHASE 0: BASELINE INTEGRITY & REPOSITORY PROVENANCE REPORT

**Project:** DataMate — Zalo AI Challenge 2026  
**Track:** SLM — Small Language Model (≤15B parameters)  
**Milestone:** V2.0 Discovery & Quality Profiling (Phase 0)  
**Execution Timestamp:** 2026-11-02T22:03:00+07:00  
**Verification Level:** STRICT READ-ONLY / FORENSIC PROVENANCE  

---

## 1. Executive Summary

This report establishes the baseline integrity audit for the local repository `D:\Github\Zalo AI Challenge` prior to any Phase 0 data engineering or V2.0 pipeline construction. In accordance with strict change control directives:
- Zero raw data files have been modified, normalized, or overwritten.
- All four historical submission versions (**V0**, **V1**, **V1.1**, **V1.2**) and their manifests have been cryptographically verified against their recorded checksums.
- Zero packages have been installed, zero models downloaded, and zero external APIs invoked.
- A pre-execution cryptographic catalog of **424 repository files** has been permanently recorded in [`reports/v2_0/phase_00/pre_hashes.json`](file:///D:/Github/Zalo%20AI%20Challenge/reports/v2_0/phase_00/pre_hashes.json).

---

## 2. Historical Submission Provenance & Integrity Table

All four submission iterations present in `submissions/` were audited for file presence, format validity, line count, and cryptographic hash invariance:

| Version | Artifact Path | Size (Bytes) | SHA256 Checksum | Validated Lines | Prediction Breakdown | Verified PA / Notes |
|:---|:---|---:|:---|:---:|:---|:---|
| **V0** | `submissions/v0/submission.jsonl` | 45,420 | `f258da965b559919d8184b06ad25c00480c437702ac8d3f877cf01e78a9ae9bd` | 1,000 | 980 abstain, 20 unanswerable | **-0.008** (14 false unanswerable penalties, net -8 pts) |
| **V0** | `submissions/v0/manifest.json` | 813 | `0e09910e3a4b46a64957881b85c53e6ccde008e5d0d0c0720b40ac373ecd81b4` | N/A | Manifest metadata | Matches submission hash |
| **V1** | `submissions/v1/submission.jsonl` | 44,566 | `390ded5e94206fa5b5d0eac56aaf5ea5d0e510fe3950db3ff44f6b200cbd849a` | 1,000 | 970 abstain, 21 number, 6 unanswerable, 3 date | **+0.008** (19 correct, 11 revenue double-counted, net +8 pts) |
| **V1** | `submissions/v1/manifest.json` | 571 | `5099428a2ff682acb81e948ef6e72d6869a0ba89190057f0125ebe45f836b20c` | N/A | Manifest metadata | Matches submission hash |
| **V1.1** | `submissions/v1_1/submission.jsonl` | 44,563 | `5a850ca7ca7c93f8f8d7248d513f44a555a5844a3626cdbcf45857d4226e13cf` | 1,000 | 970 abstain, 21 number, 6 unanswerable, 3 date | **+0.030** (11 dev_009 revenue queries corrected to `[TongTien]`, 0 penalties) |
| **V1.1** | `submissions/v1_1/manifest.json` | 893 | `f0de6af67ac8b68e05664a095bb857f848cfbe3114979a891de3524aaa60f18f` | N/A | Manifest metadata | Matches submission hash |
| **V1.2** | `submissions/v1_2/submission.jsonl` | 44,437 | `4d2091ab5a8a06f53ef13f0ab29e5f1825dd59597174e8b4bcecb9ec719faedb` | 1,000 | 976 abstain, 21 number, 3 date, 0 unanswerable | **+0.024 / +0.030** (Switched dev_009 to `[Giá trị hàng]` & converted 6 unanswerables to abstain) |
| **V1.2** | `submissions/v1_2/manifest.json` | 440 | `7f468e83014eefbd6fa68661f600a2ad2e68797b219dd68c43de399938eabf40` | N/A | Manifest metadata | Matches submission hash |

### Key Findings on Submission Progression:
1. **V0 -> V1:** Introduced 30 active predictions (24 substantive + 6 true unanswerable), reducing abstentions from 980 to 970. Public score shifted from -0.008 to +0.008.
2. **V1 -> V1.1:** Isolated and corrected the 11 `dev_009` revenue queries that suffered from double-counting due to POS daily summary rows (`Đối tác LIKE 'Tổng ngày%'`), preserving the other 989 predictions byte-identically. Expected PA rose to +0.030.
3. **V1.1 -> V1.2:** Evaluated an alternative business rule hypothesis on `dev_009`: whether revenue should be derived from `[Giá trị hàng]` (summing to ~12.8M on 2025-02-25) rather than `[TongTien]` (summing to ~12.7M), and converted all 6 unanswerable predictions to `abstain` to guard against potential strict unanswerable penalties on portal grading.

---

## 3. Raw Data Package & Source Archive Checksums

The integrity of all root archive files and core competition assets was verified:

| Archive / File | File Size (Bytes) | SHA256 Checksum | Description |
|:---|---:|:---|:---|
| `public_test.zip` | 64,149,714 | `26b3e648f57dc4901f463e26bb43405c138f6b5b5c77ee3ca6dfefeeceee9e0e` | Official Public Test distribution zip |
| `train.zip` | 128,118,095 | `33dfc29ccefa94b7ef43273e9702283cbfe62a933f3eb308365261df7e13d11b` | Official Train dataset distribution zip |
| `colab_submission_pack.zip` | 48,081,856 | `a84ba4b72fd412f84b39e6a715fe39a5f78dd946114eb91a8e1ea0a66d0c64df` | Baseline Colab submission bundle |
| `Zalo AI Challenge 2026.docx` | 300,535 | `908a8e1dfcbe163cb146bf957df3321db8c1605f15ca8a41764e5c8e27c10d37` | Competition rulebook & track guidelines docx |
| `train/train/calendar.csv` | 44,048 | `c2579905e8b4eb152a4833b05f1f72de3e3d2c517b5d610d7664aeeb2d6a75b3` | Solar-Lunar calendar conversion reference (2024-2027) |
| `public_test/public_test/calendar.csv` | 44,048 | `c2579905e8b4eb152a4833b05f1f72de3e3d2c517b5d610d7664aeeb2d6a75b3` | Byte-identical copy of calendar.csv |
| `colab_submission_pack/calendar.csv` | 44,048 | `c2579905e8b4eb152a4833b05f1f72de3e3d2c517b5d610d7664aeeb2d6a75b3` | Byte-identical copy of calendar.csv |
| `train/train/rulebook.md` | 18,515 | `740267bccba29df70f745bc39968bbec5b3e62dada2c858c45314f3ec723d113` | Train rulebook (142 lines) |
| `public_test/public_test/rulebook.md` | 23,816 | `959ebb63b709fad68f7e8a339cde955c96b6e9af2e48141db3ad5a2429510e10` | Public test rulebook (176 lines, includes repair & phone rules) |
| `train/train/questions.jsonl` | 504,081 | `b258ebd978a6d51b3b0b431b26926f958e56522beeb7da2984fea8333e21cec1` | 3,000 train questions across 30 businesses |
| `train/train/answers.jsonl` | 244,269 | `91d904b7eafe55e3bb9774d75d27bc3e9be57d07ea505f0134bc295d9884c59a` | 3,000 official train ground truth answers |
| `public_test/public_test/questions.jsonl` | 163,342 | `b33ae585ed5d4acdacbd6a2873d442e3a5673a8238b6e932827f40c48c158832` | 1,000 public test evaluation questions |

---

## 4. SQLite Database Inventory & Integrity

| Database Path | Size (Bytes) | SHA256 Checksum | Table Count | Total Rows | Status |
|:---|---:|:---|---:|---:|:---|
| `colab_submission_pack/public_test_inference.db` | 217,919,488 | `bcda4cc06651c0b1fea1d0822f1c593f2562e84d950a87375626ef5b7dbb8ba1` | 170 | 1,630,096 | Intact / Verified |
| `public_test/public_test/data/dev_006/pos.sqlite` | 21,086,208 | `6602bc3d75368904fd52fcd6785aeb4c6ce0f694aef2ed50eea80a13f42a6740` | 17 | 302,800 | Intact / Verified |
| `data/public_test/data/dev_006/pos.sqlite` | 21,086,208 | `6602bc3d75368904fd52fcd6785aeb4c6ce0f694aef2ed50eea80a13f42a6740` | 17 | 302,800 | Byte-identical duplicate |
| `train/train/data/biz_123/pos.sqlite` | 18,591,744 | `6d20469b9412637c3236ae0b673632aa9ef65578db558da34fc80ecc761671cc` | 17 | 268,911 | Intact / Verified |
| `train/train/data/biz_101/pos.sqlite` | 0 | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` | 0 | 0 | **Anomaly:** Ghost 0-byte file (not present in `train.zip`) |

---

## 5. Change Control Verification Checklist

```
[PASS] Raw data files in public_test/ unchanged.
[PASS] Raw data files in train/ unchanged.
[PASS] Historical submissions V0, V1, V1.1, V1.2 byte-for-byte identical.
[PASS] No package installations performed during Phase 0.
[PASS] No models downloaded or altered.
[PASS] Pre-execution hashes permanently captured in reports/v2_0/phase_00/pre_hashes.json.
```
