# DATAMATE V2.0 — REPOSITORY BASELINE & INTEGRITY FREEZE

**Timestamp:** 2026-11-02T22:27:12.054534  
**Status:** FROZEN READ-ONLY BASELINE  
**Audit Target:** `D:\Github\Zalo AI Challenge`  

## 1. Frozen Baseline Checksums

| Core File | Size (Bytes) | SHA256 Checksum | Status |
|:---|---:|:---|:---|
| `public_test.zip` | 64,149,714 | `46fb50f926ed1510b9f099a53918f45e304b256680452c93e74401b4a5442c52` | **FROZEN** |
| `train.zip` | 128,118,095 | `c1adbc654a301c30e4cf20b55d301381025f49db1162d88322b552d7472fea01` | **FROZEN** |
| `colab_submission_pack.zip` | 48,081,856 | `fc55a70d6d294e60f2e17836fe4e35d9c0a0e3d6af8557ef0e577699b30b94ff` | **FROZEN** |
| `Zalo AI Challenge 2026.docx` | 300,535 | `61ceca5f2a46d1cd4d8d36e2a1c95fd69f60415252b75e586a6f986fee4a3230` | **FROZEN** |
| `public_test/public_test/calendar.csv` | 44,048 | `c2579905e8b4eb152a4833b05f1f72de3e3d2c517b5d610d7664aeeb2d6a75b3` | **FROZEN** |
| `public_test/public_test/questions.jsonl` | 163,342 | `b33ae585ed5d4acdacbd6a2873d442e3a5673a8238b6e932827f40c48c158832` | **FROZEN** |
| `public_test/public_test/rulebook.md` | 23,816 | `959ebb63b709fad68f7e8a339cde955c96b6e9af2e48141db3ad5a2429510e10` | **FROZEN** |
| `train/train/calendar.csv` | 44,048 | `c2579905e8b4eb152a4833b05f1f72de3e3d2c517b5d610d7664aeeb2d6a75b3` | **FROZEN** |
| `train/train/questions.jsonl` | 504,081 | `b258ebd978a6d51b3b0b431b26926f958e56522beeb7da2984fea8333e21cec1` | **FROZEN** |
| `train/train/answers.jsonl` | 244,269 | `0b5fe9d13edf5fae306bda9cafaf699c06b639846c8e1d9e41c39a86d1160b3d` | **FROZEN** |
| `train/train/rulebook.md` | 18,515 | `740267bccba29df70f745bc39968bbec5b3e62dada2c858c45314f3ec723d113` | **FROZEN** |
| `colab_submission_pack/public_test_inference.db` | 217,919,488 | `bcda4cc06651c0b1fea1d0822f1c593f2562e84d950a87375626ef5b7dbb8ba1` | **FROZEN** |
| `submissions/v0/submission.jsonl` | 45,420 | `f258da965b559919d8184b06ad25c00480c437702ac8d3f877cf01e78a9ae9bd` | **FROZEN** |
| `submissions/v0/manifest.json` | 813 | `0e09910e3a4b46a64957881b85c53e6ccde008e5d0d0c0720b40ac373ecd81b4` | **FROZEN** |
| `submissions/v1/submission.jsonl` | 44,566 | `390ded5e94206fa5b5d0eac56aaf5ea5d0e510fe3950db3ff44f6b200cbd849a` | **FROZEN** |
| `submissions/v1/manifest.json` | 571 | `5099428a2ff682acb81e948ef6e72d6869a0ba89190057f0125ebe45f836b20c` | **FROZEN** |
| `submissions/v1_1/submission.jsonl` | 44,563 | `5a850ca7ca7c93f8f8d7248d513f44a555a5844a3626cdbcf45857d4226e13cf` | **FROZEN** |
| `submissions/v1_1/manifest.json` | 893 | `f0de6af67ac8b68e05664a095bb857f848cfbe3114979a891de3524aaa60f18f` | **FROZEN** |
| `submissions/v1_2/submission.jsonl` | 44,437 | `4d2091ab5a8a06f53ef13f0ab29e5f1825dd59597174e8b4bcecb9ec719faedb` | **FROZEN** |
| `submissions/v1_2/manifest.json` | 440 | `7f468e83014eefbd6fa68661f600a2ad2e68797b219dd68c43de399938eabf40` | **FROZEN** |
| `data/ml/golden_dataset_approved.jsonl` | 536,483 | `2b06137a4d36530765c0666254e2f5be95622472007531ecb3723bf17e05edd3` | **FROZEN** |
| `data/ml/train.jsonl` | 427,441 | `f9c817ef5e9b3ca8008a527a7f501db9b45bfb55b149767ac0d40fefe30e50b8` | **FROZEN** |
| `data/ml/processed/v1/train_sft.jsonl` | 456,622 | `603b13beaefb268e56495b147c64771aa3d3e6fa6f05d12f52fa7f7349a1b4af` | **FROZEN** |
| `data/ml/processed/v1/validation_sft.jsonl` | 115,778 | `81b24b60685f3444f623770bf20ff60754775f40394438af188972b53b12a3cc` | **FROZEN** |

## 2. Invariance Directives
1. Raw inputs (`public_test/`, `train/`, `colab_submission_pack/`) are strictly read-only.
2. Historical submissions (V0, V1, V1.1, V1.2) are permanently frozen.
3. All V2.0 operations write only to isolated directories:
   - `data/v2_0/`
   - `src/datamate_v2/`
   - `reports/v2_0/final_execution/`
   - `submissions/v2_0/`
