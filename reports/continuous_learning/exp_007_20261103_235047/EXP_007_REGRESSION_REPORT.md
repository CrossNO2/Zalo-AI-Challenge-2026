# EXP_007: REGRESSION & HARDENING VALIDATION REPORT
**Target:** Validation of Hardened Entity Resolution across Adversarial & Real-World Suites  
**Stores Evaluated:** `biz_115`, `biz_106`, `biz_104`, `biz_101`, `dev_007`  
**Execution Timestamp:** `2026-11-03 23:50:47`  
**Total Executions:** 60 Test Cases (40 Adversarial + 20 Train/Baseline)  
**Evaluator:** Gemini Local (Local Execution Owner)  

---

## 1. Executive Performance Summary

| Test Suite | Total Executions | Passed | Failed | Pass Rate | False Positives | Regressions | Avg Latency |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Base Adversarial Suite** (EXP_006) | 26 | 26 | 0 | **100.0%** | **0** | 0 | 0.048 ms |
| **Expanded Adversarial Suite** (EXP_007) | 14 | 14 | 0 | **100.0%** | **0** | 0 | 0.057 ms |
| **Train Dataset Manifest** (`dev` + `holdout`) | 17 | 17 | 0 | **100.0%** | **0** | 0 | 0.058 ms |
| **Public Baseline Manifest** (`dev_007`) | 3 | 3 | 0 | **100.0%** | **0** | **0** | 0.061 ms |
| **OVERALL TOTAL** | **60** | **60** | **0** | **100.0%** | **0** | **0** | **0.054 ms** |

---

## 2. Direct Verification of the 5 EXP_006 Failure Modes

| Test ID | Category | Store | Query Text | EXP_006 Result | EXP_007 Result | Expected | Verification Verdict |
| :--- | :--- | :---: | :--- | :---: | :---: | :---: | :---: |
| `ADV_02_SIM_02` | Similar Names | `biz_106` | *"Tháng 5/2025 bán được bao nhiêu ly Matcha latte (M)?"* | `FAIL` (Matched `Latte (M)`) | `MATCHED` (`Matcha latte (M)`) | `Matcha latte (M)` | **RESOLVED (No Shadowing)** |
| `ADV_03_SIZE_01` | Different Sizes | `biz_106` | *"Doanh thu Latte size M trong tháng 8/2025 là bao nhiêu?"* | `FAIL` (`UNMATCHED`) | `MATCHED` (`Latte (M)`) | `Latte (M)` | **RESOLVED (Syntax Bridged)** |
| `ADV_03_SIZE_02` | Different Sizes | `biz_106` | *"Doanh thu Latte size L trong tháng 8/2025 là bao nhiêu?"* | `FAIL` (`UNMATCHED`) | `MATCHED` (`Latte (L)`) | `Latte (L)` | **RESOLVED (Syntax Bridged)** |
| `ADV_06_ALIAS_01` | Alias Collision | `biz_115` | *"Doanh thu của Dây điện Cadivi trong tháng 4/2026 là bao nhiêu?"* | `FAIL` (`UNMATCHED`) | `AMBIGUOUS` (`None`) | `AMBIGUOUS` | **RESOLVED (Safe Abstention)** |
| `ADV_06_ALIAS_02` | Alias Collision | `biz_106` | *"Doanh thu của Latte trong tháng 5/2025 là bao nhiêu?"* | `FAIL` (`UNMATCHED`) | `AMBIGUOUS` (`None`) | `AMBIGUOUS` | **RESOLVED (Safe Abstention)** |

---

## 3. Real-World Train & Baseline Generalization (20/20 PASS)

Every single real question from the frozen Train manifest and `dev_007` baseline was re-executed:

| Question ID | Store ID | Partition | Entity Family | Target Entity Raw | Resolver Output | Latency (ms) | Status |
| :--- | :---: | :---: | :--- | :--- | :--- | :---: | :---: |
| `q_5e195033ee9d` | `dev_007` | baseline | beverage_beer | `Bia Sài Gòn Special lon` | `Bia Sài Gòn Special lon` | 0.052 | **PASS** |
| `q_6a52cddced60` | `dev_007` | baseline | fnb_hot_food | `Sụn gà rang muối` | `Sụn gà rang muối` | 0.071 | **PASS** |
| `q_6b6025944b9d` | `dev_007` | baseline | fnb_hot_food | `Trứng chiên thịt bằm` | `Trứng chiên thịt bằm` | 0.059 | **PASS** |
| `q_2b77f6e637a2` | `biz_115` | dev | beverage_water | `Nước khoáng Lavie 19L` | `Nước khoáng Lavie 19L` | 0.056 | **PASS** |
| `q_aa09c3f0f44d` | `biz_115` | dev | beverage_water | `Nước khoáng Lavie 19L` | `Nước khoáng Lavie 19L` | 0.061 | **PASS** |
| `q_7b87e9384485` | `biz_115` | dev | construction_pipes | `Ống PVC Bình Minh D50 cây 4m` | `Ống PVC Bình Minh D50 cây 4m` | 0.053 | **PASS** |
| `q_903211e438e3` | `biz_115` | holdout | construction_bricks | `Gạch ống 8x8x18 Tuynel` | `Gạch ống 8x8x18 Tuynel` | 0.062 | **PASS** |
| `q_302994e7fe0a` | `biz_115` | holdout | construction_electrical | `Dây điện Cadivi CV 2.5 cuộn 100m` | `Dây điện Cadivi CV 2.5 cuộn 100m` | 0.054 | **PASS** |
| `q_6bb45ebc096d` | `biz_115` | holdout | construction_steel | `Thép Pomina D16 cây 11.7m` | `Thép Pomina D16 cây 11.7m` | 0.057 | **PASS** |
| `q_2736e1c8e73d` | `biz_104` | dev | fnb_coffee | `Cà phê sữa (L)` | `Cà phê sữa (L)` | 0.060 | **PASS** |
| `q_57f455ec2a53` | `biz_104` | dev | fnb_coffee | `Cold brew (M)` | `Cold brew (M)` | 0.058 | **PASS** |
| `q_28c7be609e45` | `biz_104` | dev | fnb_coffee | `Cà phê muối (M)` | `Cà phê muối (M)` | 0.052 | **PASS** |
| `q_669840e33238` | `biz_104` | holdout | fnb_smoothie | `Sinh tố xoài (L)` | `Sinh tố xoài (L)` | 0.054 | **PASS** |
| `q_5941a809c334` | `biz_104` | holdout | fnb_tea | `Trà sữa ô long (L)` | `Trà sữa ô long (L)` | 0.060 | **PASS** |
| `q_1885ab61433f` | `biz_106` | dev | fnb_pastry | `Bánh tiramisu` | `Bánh tiramisu` | 0.055 | **PASS** |
| `q_6c8b6ef41426` | `biz_106` | dev | fnb_coffee | `Cà phê muối (L)` | `Cà phê muối (L)` | 0.063 | **PASS** |
| `q_f76e9f531b6c` | `biz_106` | holdout | fnb_pastry | `Bánh tiramisu` | `Bánh tiramisu` | 0.056 | **PASS** |
| `q_62a9a454f35b` | `biz_101` | dev | grocery_beverage | `Coca Cola 330ml` | `Coca Cola 330ml` | 0.066 | **PASS** |
| `q_7c8afb8a81e9` | `biz_101` | dev | grocery_grain | `Nếp cái hoa vàng` | `Nếp cái hoa vàng` | 0.053 | **PASS** |
| `q_9c455280e2d6` | `biz_101` | holdout | grocery_grain | `Nếp cái hoa vàng` | `Nếp cái hoa vàng` | 0.054 | **PASS** |

**Regressions on `dev_007` baseline:** Exactly **0**. All 3 genuine item queries produce identical verified revenue answers.

---

## 4. Expanded Adversarial Stress Suite (14/14 PASS)

The 14 newly engineered adversarial tests passed with 100% precision:
- **Nested Names:** `Cà phê sữa (M)` matched distinctly from `Cà phê đen (M)`.
- **Prefix / Suffix Politeness & Context:** `"Cho mình hỏi giá bán của bình Nước khoáng Lavie 19L giao tận nơi"` successfully parsed without interference.
- **Decomposed Unicode (NFD):** `B\u0061\u0301nh croissant` resolved to canonical `Bánh croissant`.
- **Hyphen Resilience:** `CT 11A` matched `CT-11A`.
- **Unusual Modifiers (Size XL, S):** Unsold sizes (`size XL`, `size S`) correctly returned `UNMATCHED` rather than falling back to default sizes.
- **Missing Models & Sizes:** `Thép Pomina` and `Trà sữa ô long` correctly returned `AMBIGUOUS`.
- **Alien Entities:** `Cơm gà xối mỡ` in a drink shop returned `UNMATCHED`.

---

## 5. False Positive & Abstention Classification Breakdown

Across all 60 executions:
- **False Positive Merges:** **0 (0.0%)** — Absolute zero tolerance maintained.
- **False Negatives:** **0 (0.0%)** — All true target entities correctly retrieved.
- **Correct Abstentions (`AMBIGUOUS` / `UNMATCHED`):** **22 / 22 (100.0%)** — All alien, missing, or under-specified queries properly withheld from execution.
- **Incorrect Abstentions:** **0 (0.0%)**.
