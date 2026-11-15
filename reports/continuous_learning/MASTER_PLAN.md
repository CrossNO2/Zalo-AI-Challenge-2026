# MASTER PLAN — CONTINUOUS LEARNING & PUBLIC SCORE OPTIMIZATION
*Zalo AI Challenge 2026 — DataMate Master Roadmap*

---

## 1. STRATEGIC MISSION

To transform DataMate from a static heuristic pipeline into a self-improving, persistent-memory retail business analytics engine that systematically scales coverage across all 1,000 Public test questions while maintaining near-100% precision.

---

## 2. PHASING & MILESTONES

```
┌────────────────────────────────────────────────────────────────────────┐
│ PHASE 0: PERSISTENT MEMORY & OPERATIONAL FOUNDATIONS                   │
│   - GEMINI.md established                                              │
│   - Score Tracker & Knowledge Distillation Log initialized             │
│   - Experiment Registry and Baseline validation                        │
├────────────────────────────────────────────────────────────────────────┤
│ PHASE 1: FULL 1,000 PUBLIC QUESTION INVENTORY & TAXONOMY               │
│   - Parse and classify 1,000/1,000 Public questions                    │
│   - Assign Answerability Tiers (Tier 1 to 5)                           │
│   - Create Backlog sorted by Expected Score Gain                       │
├────────────────────────────────────────────────────────────────────────┤
│ PHASE 2: FULL DATA INTELLIGENCE ACROSS ALL 14 PUBLIC STORES            │
│   - Column intelligence, data types, missing ratios                    │
│   - Row classification (headers, details, summaries, duplicates)       │
│   - Relationship discovery (PK/FK, grain)                              │
│   - Complete verified Store Contracts for all stores                   │
├────────────────────────────────────────────────────────────────────────┤
│ PHASE 3: TEMPLATE EXPANSION & TRAIN BENCHMARKING                       │
│   - Promote templates passing >= 98% precision gate                    │
│   - Implement Item Revenue (T06), Item Qty (T07), Top-N (T10)          │
│   - Expand coverage beyond store-level revenue                          │
├────────────────────────────────────────────────────────────────────────┤
│ PHASE 4: AI INFRASTRUCTURE BENCHMARKING                                │
│   - Multi-model routing (Fast / Deep)                                  │
│   - RAG for rulebook/README context retrieval                          │
│   - Dynamic L1/L2 query cache                                          │
├────────────────────────────────────────────────────────────────────────┤
│ PHASE 5: REPRODUCIBLE PUBLIC CANDIDATE GENERATION                      │
│   - Generate high-confidence candidate submission                      │
│   - Strict 4-cell diff audit against baseline                          │
│   - Ready for owner review with mathematical score guarantee           │
└────────────────────────────────────────────────────────────────────────┘
```

---

## 3. EXPECTED SCORE OPTIMIZATION FORMULA

$$\mathbb{E}[\Delta \text{Score}] = \frac{1}{1000} \sum_{q \in \mathcal{Q}_{\text{target}}} \left( P(\text{correct}_q) \cdot (+1) + P(\text{incorrect}_q) \cdot (-1) + P(\text{abstain}_q) \cdot (0) \right)$$

- When answering an abstained question:
  $$\text{Gain} = P(\text{correct}) - P(\text{incorrect}) = 2 \cdot P(\text{correct}) - 1$$
  - If $P(\text{correct}) \ge 98\%$: $\text{Gain} \ge +0.96$ points per question ($\ge +0.00096$ Portal Score).
  - If $P(\text{correct}) = 50\%$: $\text{Gain} = 0$.
  - If $P(\text{correct}) < 50\%$: Answering yields negative expected value!
- **Rule:** Never answer unless $P(\text{correct}) \ge 95\%$ and evidence is verified against raw data.
