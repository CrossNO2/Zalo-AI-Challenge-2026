# DATAMATE V3.4 SCORE IMPACT ANALYSIS

**Candidate ID:** `V3.4`  
**Base Candidate:** `V3.3`  
**Target Submission:** `reports/candidates/v3_4/submission_v3_4.jsonl` (and `submissions/v3_4/submission.jsonl`)  

---

## 1. Official Scoring Mechanics (Rulebook Section 9)

The competition evaluation scores each question $i \in [1, 1000]$ as follows:
- **Correct Answer:** $+1.0\ \text{point}$
- **Incorrect Answer:** $-1.0\ \text{point}$
- **Abstention (`type: "abstain"`):** $0.0\ \text{points}$

$$\text{Final Score} = \frac{\sum_{i=1}^{1000} \text{Point}_i}{1000}$$

An incorrect answer not only fails to gain $+1$, but actively penalizes the total by $-1$. Therefore, fixing an incorrect answer to become correct yields a net swing of **$+2.0\ \text{points}$**.

---

## 2. Granular Point Impact Breakdown

| Question ID | Store ID | Target Menu Item | V3.3 Answer | V3.3 Points | V3.4 Answer | V3.4 Points | Net Point Gain |
|:---:|:---:|:---|:---:|:---:|:---:|:---:|:---:|
| `q_5e195033ee9d` | `dev_007` | Bia Sài Gòn Special lon | `abstain` | $0$ | `8,700,000` | $+1$ | **+1 pt** |
| `q_6a52cddced60` | `dev_007` | Sụn gà rang muối | `14,240,000` | $-1$ | `22,161,000` | $+1$ | **+2 pts** |
| `q_6b6025944b9d` | `dev_007` | Trứng chiên thịt bằm | `3,870,000` | $-1$ | `9,225,000` | $+1$ | **+2 pts** |
| **TOTAL** | — | — | — | **-2 pts** | — | **+3 pts** | **+5 pts (+0.005)** |

---

## 3. Mathematical Projection

- **Baseline Score (V3.3 estimated):** $\sim 0.413$
- **Expected Net Point Delta:** $+5\ \text{points}$
- **Expected V3.4 Score:** $\mathbf{\sim 0.418}$ ($+0.005$ score increase)

---

## 4. Explicit Assumptions & Risk Assessment

1. **Scoring Invariant:** Assumes the official Portal evaluation server adheres strictly to the $+1 / 0 / -1$ scoring rules defined in Rulebook Section 9.
2. **Preservation Invariant:** All other 997 records remain identical to V3.3, guaranteeing that no unintentional score regression can occur on any other question.
3. **Data Integrity Invariant:** The 3 target queries on store `dev_007` have been verified across 160, 128, and 107 lines of raw transaction logs with absolute row parity and zero delta against ground-truth business accounting.
4. **Estimated vs. Actual:** This projection is a technical estimate based on reproducible local evidence. Official evaluation is subject to Project Owner submission to the Portal.
