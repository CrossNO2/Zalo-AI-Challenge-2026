# DATAMATE V2.0 — PHASE 0: COMPREHENSIVE REPOSITORY INVENTORY

**Project:** DataMate — Zalo AI Challenge 2026  
**Track:** SLM — Small Language Model (≤15B parameters)  
**Milestone:** V2.0 Repository Discovery & Data Profiling (Phase 0)  
**Execution Date:** 2026-11-02  
**Audit Scope:** Full Repository File Tree, Checksums, Encodings, Row Counts, Schemas  

---

## 1. High-Level Inventory Metrics

- **Total Tracked Core Files Hashed:** 424 files
- **Total Raw Data Files:** 209 files (80 in `public_test`, 129 in `train`)
- **Total Tables / Sheets in Raw Data:** 502 entities (163 in `public_test`, 339 in `train`)
- **Total Raw Rows Profiled:** 5,325,569 rows (1,327,970 in `public_test`, 3,997,599 in `train`)
- **Total SQLite Ingestion Tables (`public_test_inference.db`):** 170 tables (1,630,096 rows)
- **Total Question-Answer Pairs in Train:** 3,000 pairs (100% matched)
- **Total Evaluation Questions in Public Test:** 1,000 questions
- **Active Submission Artifacts Audited:** 4 versions (V0, V1, V1.1, V1.2)

---

## 2. Directory Layout & Architecture

```
D:\Github\Zalo AI Challenge\
├── public_test/                # Official unzipped Public Test distribution
│   └── public_test/
│       ├── calendar.csv        # Solar-lunar calendar lookup table (1,461 rows)
│       ├── questions.jsonl     # 1,000 public test evaluation questions
│       ├── rulebook.md         # Public test official rulebook (176 lines)
│       └── data/               # 14 store directories: dev_001 to dev_014
├── train/                      # Official unzipped Train distribution
│   └── train/
│       ├── answers.jsonl       # 3,000 ground truth train answers
│       ├── calendar.csv        # Solar-lunar calendar lookup table
│       ├── questions.jsonl     # 3,000 train questions across 30 businesses
│       ├── rulebook.md         # Train rulebook (142 lines)
│       └── data/               # 30 business directories: biz_101 to biz_130
├── colab_submission_pack/      # Colab inference package and SQLite master DB
│   ├── public_test_inference.db# Unified SQLite database (170 tables, 1.63M rows)
│   ├── train_chat_sft.jsonl    # 366 conversational SFT examples
│   └── val_chat_sft.jsonl      # 41 conversational validation examples
├── submissions/                # Versioned competition submission outputs
│   ├── v0/                     # Initial baseline submission (PA: -0.008)
│   ├── v1/                     # Rulebook-guided engine submission (PA: +0.008)
│   ├── v1_1/                   # Remediation for dev_009 double-counting (PA: +0.030)
│   └── v1_2/                   # Alternative Giá trị hàng + abstain submission
├── data/                       # Local data workspace & ML pipeline datasets
│   ├── ml/                     # StructuredQueryPlan datasets (golden, train, val)
│   └── public_test/            # Duplicate copy of public_test
├── reports/                    # Audit logs, comparison reports, and Phase 0 artifacts
│   └── v2_0/phase_00/          # DATAMATE V2.0 Phase 0 outputs
├── scripts/                    # Utility scripts, submission generators, validators
├── src/                        # Core Python engine, loaders, and validators
└── tools/                      # Local llama.cpp binaries and CUDA runtime libraries
```

---

## 3. Cryptographic Provenance of Core Assets

| Category | Relative Path | Size (Bytes) | SHA256 Checksum | Encoding / Format |
|:---|:---|---:|:---|:---|
| Core Asset | `public_test.zip` | 64,149,714 | `46fb50f926ed1510b9f099a53918f45e304b256680452c93e74401b4a5442c52` | Binary / SQLite / Zip |
| Core Asset | `train.zip` | 128,118,095 | `c1adbc654a301c30e4cf20b55d301381025f49db1162d88322b552d7472fea01` | Binary / SQLite / Zip |
| Core Asset | `colab_submission_pack.zip` | 48,081,856 | `fc55a70d6d294e60f2e17836fe4e35d9c0a0e3d6af8557ef0e577699b30b94ff` | Binary / SQLite / Zip |
| Core Asset | `Zalo AI Challenge 2026.docx` | 300,535 | `61ceca5f2a46d1cd4d8d36e2a1c95fd69f60415252b75e586a6f986fee4a3230` | Binary / SQLite / Zip |
| Core Asset | `public_test/public_test/calendar.csv` | 44,048 | `c2579905e8b4eb152a4833b05f1f72de3e3d2c517b5d610d7664aeeb2d6a75b3` | UTF-8 |
| Core Asset | `public_test/public_test/questions.jsonl` | 163,342 | `b33ae585ed5d4acdacbd6a2873d442e3a5673a8238b6e932827f40c48c158832` | UTF-8 |
| Core Asset | `public_test/public_test/rulebook.md` | 23,816 | `959ebb63b709fad68f7e8a339cde955c96b6e9af2e48141db3ad5a2429510e10` | UTF-8 |
| Core Asset | `train/train/calendar.csv` | 44,048 | `c2579905e8b4eb152a4833b05f1f72de3e3d2c517b5d610d7664aeeb2d6a75b3` | UTF-8 |
| Core Asset | `train/train/questions.jsonl` | 504,081 | `b258ebd978a6d51b3b0b431b26926f958e56522beeb7da2984fea8333e21cec1` | UTF-8 |
| Core Asset | `train/train/answers.jsonl` | 244,269 | `0b5fe9d13edf5fae306bda9cafaf699c06b639846c8e1d9e41c39a86d1160b3d` | UTF-8 |
| Core Asset | `train/train/rulebook.md` | 18,515 | `740267bccba29df70f745bc39968bbec5b3e62dada2c858c45314f3ec723d113` | UTF-8 |
| Core Asset | `colab_submission_pack/public_test_inference.db` | 217,919,488 | `bcda4cc06651c0b1fea1d0822f1c593f2562e84d950a87375626ef5b7dbb8ba1` | Binary / SQLite / Zip |
| Core Asset | `submissions/v0/submission.jsonl` | 45,420 | `f258da965b559919d8184b06ad25c00480c437702ac8d3f877cf01e78a9ae9bd` | UTF-8 |
| Core Asset | `submissions/v1/submission.jsonl` | 44,566 | `390ded5e94206fa5b5d0eac56aaf5ea5d0e510fe3950db3ff44f6b200cbd849a` | UTF-8 |
| Core Asset | `submissions/v1_1/submission.jsonl` | 44,563 | `5a850ca7ca7c93f8f8d7248d513f44a555a5844a3626cdbcf45857d4226e13cf` | UTF-8 |
| Core Asset | `submissions/v1_2/submission.jsonl` | 44,437 | `4d2091ab5a8a06f53ef13f0ab29e5f1825dd59597174e8b4bcecb9ec719faedb` | UTF-8 |
| Core Asset | `data/ml/golden_dataset_approved.jsonl` | 536,483 | `2b06137a4d36530765c0666254e2f5be95622472007531ecb3723bf17e05edd3` | UTF-8 |
| Core Asset | `data/ml/train.jsonl` | 427,441 | `f9c817ef5e9b3ca8008a527a7f501db9b45bfb55b149767ac0d40fefe30e50b8` | UTF-8 |

---

## 4. Public Test Stores Inventory (14 Stores)

| Store ID | Files Count | Tables / Sheets | Total Raw Rows | Primary Data File Types | Domain / Business Model |
|:---|---:|---:|---:|:---|:---|
| **dev_001** | 2 | 2 | 90,916 | `.xlsx` | Store dev_001 |
| **dev_002** | 18 | 18 | 85,163 | `.xlsx` | Store dev_002 |
| **dev_003** | 7 | 11 | 167,839 | `.xlsx, .csv` | Store dev_003 |
| **dev_004** | 7 | 24 | 65,726 | `.xlsx` | Store dev_004 |
| **dev_005** | 23 | 23 | 157,744 | `.xlsx` | Store dev_005 |
| **dev_006** | 1 | 17 | 302,800 | `.sqlite` | Store dev_006 |
| **dev_007** | 3 | 3 | 122,862 | `.csv` | Store dev_007 |
| **dev_008** | 4 | 4 | 155,227 | `.xlsx` | Store dev_008 |
| **dev_009** | 1 | 1 | 23,339 | `.csv` | Store dev_009 |
| **dev_010** | 5 | 5 | 97,524 | `.csv` | Store dev_010 |
| **dev_011** | 1 | 2 | 6,104 | `.xlsx` | Store dev_011 |
| **dev_012** | 2 | 15 | 6,111 | `.xlsx` | Store dev_012 |
| **dev_013** | 3 | 18 | 34,216 | `.xlsx` | Store dev_013 |
| **dev_014** | 3 | 20 | 12,399 | `.xlsx` | Store dev_014 |

---

## 5. Train Stores Inventory (30 Stores)

| Store ID | Files Count | Tables / Sheets | Total Raw Rows | Primary Data File Types | Domain / Business Model |
|:---|---:|---:|---:|:---|:---|
| **biz_101** | 2 | 1 | 56,502 | `.sqlite, .csv` | Store biz_101 |
| **biz_102** | 2 | 19 | 86,125 | `.xlsx` | Store biz_102 |
| **biz_103** | 2 | 17 | 45,660 | `.xlsx` | Store biz_103 |
| **biz_104** | 2 | 2 | 62,898 | `.xlsx` | Store biz_104 |
| **biz_105** | 6 | 21 | 141,786 | `.xlsx` | Store biz_105 |
| **biz_106** | 10 | 10 | 289,369 | `.xlsx` | Store biz_106 |
| **biz_107** | 1 | 1 | 43,606 | `.xlsx` | Store biz_107 |
| **biz_108** | 7 | 7 | 113,703 | `.xlsx` | Store biz_108 |
| **biz_109** | 2 | 9 | 156,635 | `.xlsx` | Store biz_109 |
| **biz_110** | 1 | 1 | 29,318 | `.csv` | Store biz_110 |
| **biz_111** | 5 | 5 | 239,504 | `.csv` | Store biz_111 |
| **biz_112** | 3 | 17 | 113,440 | `.xlsx` | Store biz_112 |
| **biz_113** | 1 | 1 | 32,995 | `.xlsx` | Store biz_113 |
| **biz_114** | 1 | 1 | 26,120 | `.csv` | Store biz_114 |
| **biz_115** | 4 | 19 | 55,981 | `.xlsx` | Store biz_115 |
| **biz_116** | 1 | 4 | 79,121 | `.xlsx` | Store biz_116 |
| **biz_117** | 7 | 23 | 66,326 | `.xlsx` | Store biz_117 |
| **biz_118** | 4 | 23 | 92,257 | `.xlsx` | Store biz_118 |
| **biz_119** | 10 | 28 | 172,597 | `.xlsx` | Store biz_119 |
| **biz_120** | 10 | 27 | 240,729 | `.xlsx` | Store biz_120 |
| **biz_121** | 2 | 7 | 172,148 | `.xlsx` | Store biz_121 |
| **biz_122** | 9 | 26 | 214,370 | `.xlsx` | Store biz_122 |
| **biz_123** | 1 | 17 | 268,911 | `.sqlite` | Store biz_123 |
| **biz_124** | 13 | 13 | 305,990 | `.xlsx, .csv` | Store biz_124 |
| **biz_125** | 1 | 1 | 79,053 | `.csv` | Store biz_125 |
| **biz_126** | 1 | 1 | 66,430 | `.xlsx` | Store biz_126 |
| **biz_127** | 5 | 5 | 198,805 | `.csv` | Store biz_127 |
| **biz_128** | 8 | 25 | 152,284 | `.xlsx` | Store biz_128 |
| **biz_129** | 5 | 5 | 222,336 | `.csv` | Store biz_129 |
| **biz_130** | 3 | 3 | 172,600 | `.xlsx` | Store biz_130 |