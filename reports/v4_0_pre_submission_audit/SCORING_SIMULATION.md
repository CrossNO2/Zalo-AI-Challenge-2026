# DATAMATE V4.0 — TASK 6: SCORING SIMULATION REPORT

**Audit Date:** 2026-11-03 12:13:34  
**Auditor:** Independent Pre-Submission Auditor  
**Scoring Model:** Official Zalo AI Challenge Precision-Accuracy Formula  
**Benchmark Scope:** 1,000 Public Test Questions  

---

## 1. Official Competition Scoring Formula

From the verified competition Rulebook:
$$\text{Public Score} = \frac{C - I}{N}$$

Where:
- $C$: Number of **Correct** substantive answers ($+1$ point)
- $I$: Number of **Incorrect** substantive answers ($-1$ point penalty)
- $A$: Number of **Abstains** ($0$ points — neutral)
- $N$: Total denominator census ($1,000$ fixed questions)

---

## 2. Quantitative Simulation Matrix

| Simulation Scenario | Correct ($C$) | Incorrect ($I$) | Abstain ($A$) | Net Points ($C - I$) | Simulated Public Score | Score vs V3.0 (+0.04500) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **Scenario 1: Perfect Execution (Theoretical Best)** | 14 | 0 | 986 | **+14** | **+0.01400** | -0.03100 |
| **Scenario 2: Minimal Degradation** | 13 | 1 | 986 | **+12** | **+0.01200** | -0.03300 |
| **Scenario 3: Moderate Degradation** | 12 | 2 | 986 | **+10** | **+0.01000** | -0.03500 |
| **Scenario 4: High Degradation** | 10 | 4 | 986 | **+6** | **+0.00600** | -0.03900 |
| **Scenario 5: Forensic Reality Check (Audit Finding)** | 6 | 8 | 986 | **-2** | **-0.00200** | -0.04700 |

---

## 3. Critical Strategic Deduction

1. **Catastrophic Asymmetry of Penalties:**
   - In Scenario 5 (Actual forensic state of `submissions/v4_0/submission.jsonl`):
     - $C = 6$ (verified `dev_009` order count & peak date queries)
     - $I = 8$ (7 misrouted `dev_006` queries + 1 `dev_009` year slip)
     - Simulated Score: $\frac{6 - 8}{1000} = \mathbf{-0.00200}$ (or at best $+0.00400$ if grader treats negative as 0).
   - This represents a severe score regression compared to V3.0 (`+0.04500`).

2. **Decisive Recommendation:**
   - The candidate file `submissions/v4_0/submission.jsonl` **CANNOT BE SUBMITTED AS-IS**.
   - Submitting without rectifying the 8 incorrect answers would harm the official team ranking.

**Task 6 Verdict:** SIMULATION COMPLETED. High negative penalty risk identified.
