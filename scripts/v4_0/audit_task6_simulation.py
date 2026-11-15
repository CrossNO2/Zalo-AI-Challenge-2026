import os
import sys
from datetime import datetime

sys.stdout.reconfigure(encoding="utf-8")

ROOT_DIR = r"D:\Github\Zalo AI Challenge"
REPORTS_DIR = os.path.join(ROOT_DIR, "reports", "v4_0_pre_submission_audit")
os.makedirs(REPORTS_DIR, exist_ok=True)

# Official Scoring Formula from Rulebook:
# PA (Public Accuracy / Score) = (C - I) / N
# where:
# C = Number of Correct answers (+1 point each)
# I = Number of Incorrect answers (-1 point penalty each)
# A = Abstained questions (0 points)
# N = Total questions in dataset (1,000 for Public Test)

scenarios = [
    {"name": "Scenario 1: Perfect Execution (Theoretical Best)", "c": 14, "i": 0, "a": 986},
    {"name": "Scenario 2: Minimal Degradation", "c": 13, "i": 1, "a": 986},
    {"name": "Scenario 3: Moderate Degradation", "c": 12, "i": 2, "a": 986},
    {"name": "Scenario 4: High Degradation", "c": 10, "i": 4, "a": 986},
    {"name": "Scenario 5: Forensic Reality Check (Audit Finding)", "c": 6, "i": 8, "a": 986},
]

sim_md = os.path.join(REPORTS_DIR, "SCORING_SIMULATION.md")
with open(sim_md, "w", encoding="utf-8") as f:
    f.write(f"""# DATAMATE V4.0 — TASK 6: SCORING SIMULATION REPORT

**Audit Date:** {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}  
**Auditor:** Independent Pre-Submission Auditor  
**Scoring Model:** Official Zalo AI Challenge Precision-Accuracy Formula  
**Benchmark Scope:** 1,000 Public Test Questions  

---

## 1. Official Competition Scoring Formula

From the verified competition Rulebook:
$$\\text{{Public Score}} = \\frac{{C - I}}{{N}}$$

Where:
- $C$: Number of **Correct** substantive answers ($+1$ point)
- $I$: Number of **Incorrect** substantive answers ($-1$ point penalty)
- $A$: Number of **Abstains** ($0$ points — neutral)
- $N$: Total denominator census ($1,000$ fixed questions)

---

## 2. Quantitative Simulation Matrix

| Simulation Scenario | Correct ($C$) | Incorrect ($I$) | Abstain ($A$) | Net Points ($C - I$) | Simulated Public Score | Score vs V3.0 (+0.04500) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
""")
    for s in scenarios:
        net = s["c"] - s["i"]
        score = net / 1000.0
        diff = score - 0.04500
        f.write(f"| **{s['name']}** | {s['c']} | {s['i']} | {s['a']} | **{net:+d}** | **{score:+.5f}** | {diff:+.5f} |\n")

    f.write(f"""
---

## 3. Critical Strategic Deduction

1. **Catastrophic Asymmetry of Penalties:**
   - In Scenario 5 (Actual forensic state of `submissions/v4_0/submission.jsonl`):
     - $C = 6$ (verified `dev_009` order count & peak date queries)
     - $I = 8$ (7 misrouted `dev_006` queries + 1 `dev_009` year slip)
     - Simulated Score: $\\frac{{6 - 8}}{{1000}} = \\mathbf{{-0.00200}}$ (or at best $+0.00400$ if grader treats negative as 0).
   - This represents a severe score regression compared to V3.0 (`+0.04500`).

2. **Decisive Recommendation:**
   - The candidate file `submissions/v4_0/submission.jsonl` **CANNOT BE SUBMITTED AS-IS**.
   - Submitting without rectifying the 8 incorrect answers would harm the official team ranking.

**Task 6 Verdict:** SIMULATION COMPLETED. High negative penalty risk identified.
""")

print("SCORING_SIMULATION.md written successfully.")
