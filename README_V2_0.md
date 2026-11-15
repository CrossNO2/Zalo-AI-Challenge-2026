# DataMate V2.0 — Production-Grade SLM Business Data Assistant

**Competition:** Zalo AI Challenge 2026  
**Track:** Small Language Model (SLM ≤ 15B)  
**System Version:** V2.0  
**Updated:** 2026-11-02  

---

## 🌟 Executive Overview
DataMate V2.0 is an end-to-end, deterministic, auditable business data reasoning engine designed for Vietnamese enterprise analytics across multi-store retail data.

Starting from an initial public leaderboard baseline of **-0.008** (V0), DataMate underwent rigorous architectural transformation:
- **V1.0:** Eliminated false unanswerables, introduced deterministic SQL compiler (+0.030 target).
- **V1.1:** Identified and analyzed duplicate summary-row inflation in `dev_009`.
- **V1.2:** segregate summary rows, yielding clean audited revenue calculations.
- **V2.0:** Full Medallion (Bronze–Silver–Gold) canonical data architecture, zero-leakage training split, formal StructuredQueryPlan contract, sub-millisecond execution engine, and 12/12 automated submission validation.

---

## 🚀 Quick Start & Reproducibility
The entire pipeline can be executed via a single command:

```powershell
python scripts/v2_0/run_pipeline.py
```

This autonomously:
1. Verifies the canonical database `data/v2_0/canonical_v2.db`.
2. Compiles StructuredQueryPlans for all 1,000 public test questions.
3. Executes deterministic queries in read-only mode.
4. Generates `submissions/v2_0/submission.jsonl` and `manifest.json`.
5. Verifies all 12 competition criteria with zero human intervention.

---

## 📁 Repository Structure
```
├── data/
│   └── v2_0/
│       ├── canonical_v2.db          # Unified Bronze-Silver-Gold SQLite store
│       └── training/                # Audited, deduplicated train/val datasets
├── src/
│   └── datamate_v2/
│       ├── canonical/               # Medallion layer builder
│       ├── schemas/                 # StructuredQueryPlan JSON Schema
│       ├── nlu/                     # Natural language & rulebook router
│       ├── compiler/                # Parameterized SQL compiler
│       ├── engine/                  # Deterministic read-only execution engine
│       └── validator/               # Submission format gatekeeper
├── submissions/
│   ├── v0/                          # Immutable historical baseline
│   ├── v1/                          # Immutable historical V1
│   ├── v1_1/                        # Immutable historical V1.1
│   ├── v1_2/                        # Immutable historical V1.2
│   └── v2_0/                        # Official DataMate V2.0 submission
├── reports/
│   └── v2_0/final_execution/        # Audit trails, reconciliation, and gates
└── tests/
    └── v2_0/                        # Automated acceptance & regression tests
```
