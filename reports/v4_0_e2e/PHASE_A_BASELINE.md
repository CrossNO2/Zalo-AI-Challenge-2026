# DATAMATE V4.0 — PHASE A: REPOSITORY BASELINE & FREEZE REPORT

**Execution Timestamp:** 2026-11-03 11:40:53  
**System Authority:** DataMate V4.0 Autonomous Master Engine  
**Host Architecture:** Windows x64 | Python 3.12 (.venv) | 16 GB RAM | D: Drive (118 GB Free)  
**Status:** BASELINE FROZEN & AUDITED

---

## 1. Baseline Integrity Freeze

All raw input data, competition assets, and historical submissions are permanently frozen. No modifications will be made outside namespace `v4_0`.

### 1.1 Competition Dataset Benchmarks

| Dataset Asset | Local Relative Path | Records | SHA256 Hash |
| :--- | :--- | :--- | :--- |
| **Train Questions** | `train/train/questions.jsonl` | 3,000 | `b258ebd978a6d51b3b0b431b26926f958e56522beeb7da2984fea8333e21cec1` |
| **Train Answers** | `train/train/answers.jsonl` | 3,000 | `0b5fe9d13edf5fae306bda9cafaf699c06b639846c8e1d9e41c39a86d1160b3d` |
| **Public Questions** | `public_test/public_test/questions.jsonl` | 1,000 | `b33ae585ed5d4acdacbd6a2873d442e3a5673a8238b6e932827f40c48c158832` |

---

## 2. Historical Submissions Registry (Frozen)

| Version Tag | Relative Path | Records | SHA256 Hash |
| :--- | :--- | :--- | :--- |
| `experimental_v2_6_1` | `submissions/experimental_v2_6_1/submission.jsonl` | 1,000 | `4bd5b831511cb2d0acca59dad950b93038b6f3ab65c11ca83efd3dfcaf7ec596` |
| `v0` | `submissions/v0/submission.jsonl` | 1,000 | `f258da965b559919d8184b06ad25c00480c437702ac8d3f877cf01e78a9ae9bd` |
| `v1` | `submissions/v1/submission.jsonl` | 1,000 | `390ded5e94206fa5b5d0eac56aaf5ea5d0e510fe3950db3ff44f6b200cbd849a` |
| `v1_1` | `submissions/v1_1/submission.jsonl` | 1,000 | `5a850ca7ca7c93f8f8d7248d513f44a555a5844a3626cdbcf45857d4226e13cf` |
| `v1_2` | `submissions/v1_2/submission.jsonl` | 1,000 | `4d2091ab5a8a06f53ef13f0ab29e5f1825dd59597174e8b4bcecb9ec719faedb` |
| `v2_0` | `submissions/v2_0/submission.jsonl` | 1,000 | `4d2091ab5a8a06f53ef13f0ab29e5f1825dd59597174e8b4bcecb9ec719faedb` |
| `v2_1` | `submissions/v2_1/submission.jsonl` | 1,000 | `4c27e704c1cf281d97d53b603e52bb9471269674b126234c55abbe7db0266705` |
| `v2_3` | `submissions/v2_3/submission.jsonl` | 1,000 | `de58869cb9a163292b278d2b452873191988ce7668ebafba0c63b26d26e5ba00` |
| `v2_4` | `submissions/v2_4/submission.jsonl` | 1,000 | `56284d49c6101fdd4ad1a94cc050a1b7228b18baf3e68198a1457ef7f0088c6d` |
| `v2_5` | `submissions/v2_5/submission.jsonl` | 1,000 | `3e5315fa7dbffa7d1f210bf2cf8cdbb5da0579d5e141595bf79b029177d82b8e` |
| `v2_6` | `submissions/v2_6/submission.jsonl` | 1,000 | `94a4e3bd4735b658094de9721c0033d8af4bd2a8aa2dd787dc89f991b7bad9b6` |
| `v3_0` | `submissions/v3_0/submission.jsonl` | 1,000 | `c8bf674c74f644fe2aad34d0618c4657783570c1d506c256f1cd0b2d6923c64b` |

---

## 3. Environment & Runtime Inventory

- **Python Interpreter:** `D:\Github\Zalo AI Challenge\.venv\Scripts\python.exe` (Python 3.12)
- **Primary Libraries:** Standard Library, Pandas 2.2+, NumPy, SQLite3, Decimal
- **Storage:** Dedicated `D:\Github\Zalo AI Challenge` workspace with 118+ GB available.
- **Isolation Policy:** All V4.0 implementation resides strictly within:
  - Source: `src/v4_0/`
  - Tests: `tests/v4_0/`
  - Store Contracts: `data/v4_0/store_contracts/`
  - Reports: `reports/v4_0_e2e/`
  - Target Submission: `submissions/v4_0/submission.jsonl`

**Phase A Verdict:** PASSED. Baseline successfully frozen.
