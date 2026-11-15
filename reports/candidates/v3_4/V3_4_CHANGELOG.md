# DATAMATE V3.4 CANDIDATE CHANGELOG

**Candidate ID:** `V3.4`  
**Base Candidate:** `V3.3` (`submissions/v3_3/submission.jsonl`)  
**Base SHA256:** `59de94dc88cce81cd8848015af163225784009aac68ca0407e0250c6541669fd`  
**Target Candidate:** `V3.4` (`reports/candidates/v3_4/submission_v3_4.jsonl` / `submissions/v3_4/submission.jsonl`)  
**Target SHA256:** `c091382bdc272b004d374d190b441b5c2bd6a38a4a71ad4b8148e41e32fdb848`  
**Timestamp:** 2026-11-04  
**Author:** Gemini Local (Local Execution Owner)  
**Reviewer:** ChatGPT (Independent Technical Reviewer)  

---

## 1. Summary of Changes

V3.4 is a surgical, evidence-grounded candidate derived from V3.3.
- **Total records:** 1,000
- **Total records modified:** Exactly 3 (0.3%)
- **Total records preserved identically:** Exactly 997 (99.7%)
- **Net Answer Count Change:** From 95 non-abstain answers to **96 non-abstain answers** (+1 unlocked, +2 corrected).

---

## 2. Granular Record Changes

| Line | Question ID | Store ID | Target Item & Time Range | V3.3 Baseline | V3.4 Candidate | Delta | Root Cause & Justification |
|:---:|:---:|:---:|:---|:---:|:---:|:---:|:---|
| **384** | `q_5e195033ee9d` | `dev_007` | **Bia Sài Gòn Special lon** (Tháng 8/2025) | `type: abstain` | `type: number`<br>`answer: 8700000` | $+8,700,000$ | Unlocked by `HardenedEntityResolver`. Filtered 160 lines in `chi_tiet_hoa_don.csv`, `Tiến độ == 'Xong'`, `Thành tiền` sum = 8,700,000 VND ($\Delta = 0$). |
| **437** | `q_6a52cddced60` | `dev_007` | **Sụn gà rang muối** (Tháng 8/2026) | `type: number`<br>`answer: 14240000` | `type: number`<br>`answer: 22161000` | $+7,921,000$ | Corrected historical bug. Legacy V3.0 code dropped 19 lines due to unparsed Excel serial day numbers dumped into POS CSV logs and unhandled whitespace. Recovers all 128 lines, yielding 22,161,000 VND ($\Delta = 0$). Eliminates a -1 penalty. |
| **442** | `q_6b6025944b9d` | `dev_007` | **Trứng chiên thịt bằm** (Tháng 7/2025) | `type: number`<br>`answer: 3870000` | `type: number`<br>`answer: 9225000` | $+5,355,000$ | Corrected historical bug. Legacy code filtered dates improperly and missed double-space tokens. Recovers all 107 lines, yielding 9,225,000 VND ($\Delta = 0$). Eliminates a -1 penalty. |

---

## 3. Explicit Prohibitions Enforced

In accordance with Project Owner directives:
- **NO reclassification:** The 138 misclassified T06 questions were preserved untouched in their existing states.
- **NO unverified stores:** The 6 items matched in provisional stores (`dev_001`, `dev_005`, `dev_010`) were NOT added; they remain safely abstained.
- **NO modifications to other 997 records:** All other answers, abstentions, and types are 100% byte- and semantically identical to V3.3.
- **NO candidate promotion or submission:** Candidate is staged locally for Project Owner review.
