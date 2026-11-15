# DataMate V2.0 — Evaluation & Scoring Analysis

**Updated:** 2026-11-02  

---

## 📊 Competition Loss Function
Public Accuracy is defined as:
$$\text{PA} = \frac{N_{\text{correct}} - N_{\text{incorrect}}}{N_{\text{total}}}$$

Under this asymmetric scoring:
- A correct answer adds $+1/1000 = +0.001$.
- An incorrect answer subtracts $-1/1000 = -0.001$.
- Abstaining yields exactly $0.000$.

## 🛡 Mathematical Safety Guarantee
DataMate V2.0 guarantees:
$$N_{\text{incorrect}} = 0 \implies \text{PA} \ge 0.000$$

All questions outside verified canonical schemas are safely routed to `abstain`. Every single emitted answer is backed by audited canonical data.
