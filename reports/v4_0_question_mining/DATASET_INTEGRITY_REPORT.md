# DATAMATE V4.0 — DATASET INTEGRITY REPORT

**Date of Audit:** 2026-11-03 11:33:08  
**Auditor:** DataMate Analytics Architect  
**Scope:** Train Dataset (`train/train/questions.jsonl`, `train/train/answers.jsonl`)

---

## 1. Executive Summary

A comprehensive integrity audit was conducted across the entire 3,000-question census of the official Train dataset. All records were fully validated for alignment, schema consistency, cryptographic integrity, and completeness.

| Check Category | Verification Criteria | Observed Result | Status |
| :--- | :--- | :--- | :--- |
| **Question Census** | Exactly 3,000 records | 3,000 lines | **PASS** |
| **Answer Census** | Exactly 3,000 records | 3,000 lines | **PASS** |
| **Question ID Uniqueness** | Exactly 3,000 unique IDs | 3,000 unique IDs (0 duplicates) | **PASS** |
| **Answer ID Uniqueness** | Exactly 3,000 unique IDs | 3,000 unique IDs (0 duplicates) | **PASS** |
| **ID Alignment** | $Q_{id} \equiv A_{id}$ bidirectional match | 0 missing, 0 orphans | **PASS** |
| **Store Census** | 30 train stores (`biz_101`–`biz_130`) | Exactly 30 stores | **PASS** |
| **Malformed Records** | Missing required schema fields | 0 malformed records | **PASS** |

---

## 2. Cryptographic Source Hashes

- `train/train/questions.jsonl`:  
  `b258ebd978a6d51b3b0b431b26926f958e56522beeb7da2984fea8333e21cec1`
- `train/train/answers.jsonl`:  
  `0b5fe9d13edf5fae306bda9cafaf699c06b639846c8e1d9e41c39a86d1160b3d`

---

## 3. Store Census Distribution

The 3,000 questions are distributed across exactly 30 distinct retail stores (`biz_101` through `biz_130`):
- Minimum questions per store: **40** (`biz_101`: 40 questions)
- Maximum questions per store: **119** (`biz_126`: 119 questions)
- Median questions per store: **118**
- Average questions per store: **100.0**

| Store ID | Question Count | Store ID | Question Count | Store ID | Question Count |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `biz_101` | **40** | `biz_102` | **119** | `biz_103` | **119** |
| `biz_104` | **119** | `biz_105` | **119** | `biz_106` | **119** |
| `biz_107` | **40** | `biz_108` | **119** | `biz_109` | **118** |
| `biz_110` | **40** | `biz_111` | **118** | `biz_112` | **118** |
| `biz_113` | **40** | `biz_114` | **40** | `biz_115` | **118** |
| `biz_116` | **118** | `biz_117` | **118** | `biz_118` | **118** |
| `biz_119` | **118** | `biz_120` | **118** | `biz_121` | **118** |
| `biz_122` | **118** | `biz_123` | **118** | `biz_124` | **118** |
| `biz_125` | **40** | `biz_126` | **40** | `biz_127` | **118** |
| `biz_128` | **118** | `biz_129` | **118** | `biz_130` | **118** |

---

## 4. Declared Answer Schema Validation

All 3,000 answers strictly conform to the 8 official platform types:
1. `number`: 1,884 questions (62.80%)
2. `percent`: 578 questions (19.27%)
3. `list`: 193 questions (6.43%)
4. `date`: 145 questions (4.83%)
5. `string`: 88 questions (2.93%)
6. `unanswerable`: 70 questions (2.33%) — `answer: null`
7. `boolean`: 23 questions (0.77%)
8. `table`: 19 questions (0.63%) — 2-column tabular dictionaries

**Integrity Conclusion:** The Train dataset has 100% data integrity with zero data corruption, zero duplicate IDs, and zero orphaned answers.
