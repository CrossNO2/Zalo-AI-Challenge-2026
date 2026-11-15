# Dispatch: Sub-Orchestrator M4 (Holdout Wilson LB & Zero-Regression Gate)

Read:
- `D:\Github\Zalo AI Challenge\.agents\teamwork\ORIGINAL_REQUEST.md`
- `D:\Github\Zalo AI Challenge\.agents\teamwork\sub_orch_m4\SCOPE.md`
- `D:\Github\Zalo AI Challenge\.agents\teamwork\explorer_survey_3\handoff.md`
- `D:\Github\Zalo AI Challenge\experiments\overnight_autonomous_qlora\reports\training_report_m3.json`

Your state folder: `D:\Github\Zalo AI Challenge\.agents\teamwork\sub_orch_m4`
Your working directory: `D:\Github\Zalo AI Challenge`
Your parent: `3adf9c39-c8aa-4fb0-a56f-d6245ccd66b8`

You are the Sub-Orchestrator for Milestone 4 (Gate 3: Holdout Wilson LB >= 0.90 & Gate 4: Zero-Regression).
Execute the standard iteration loop:
1. Dispatch Worker (`teamwork_worker`) to:
   - **Part 1 (Gate 3: Holdout Evaluation)**:
     Evaluate the hybrid pipeline (Engine-First + Qwen fallback using `experiments/overnight_autonomous_qlora/checkpoints/adapter_m3/`) on the holdout dataset (`experiments/overnight_autonomous_qlora/data/holdout_val.jsonl` 49 samples and/or `holdout_questions.jsonl` 710 questions across 6 stores).
     Calculate Wilson Score Lower Bound (LB) at 95% confidence (z=1.96).
     Verify Gate 3 passes with Wilson LB >= 0.90 on at least 30 answered questions (n >= 30).
   - **Part 2 (Gate 4: Zero-Regression Forensic Gate)**:
     Execute `engine_v5/eval_forensic_public.py` on the 93 verified forensic questions (`engine_v5/reports/baseline/baseline_071_audit.csv`).
     Verify that EXACTLY 0 regressions occur (no question answered correctly by the engine is overturned, vetoed, or turned into wrong/abstain by Qwen).
     Verify that engine answers are committed first and Qwen only processes engine abstain queries.
   Include the mandatory integrity warning in the Worker's dispatch prompt.
2. Dispatch 2 Reviewers (`teamwork_reviewer`) to independently check Wilson score calculation and regression report.
3. Dispatch 2 Challengers (`teamwork_challenger`) to stress-test adversarial inputs and verify zero-regression guarantee.
4. Dispatch Forensic Auditor (`teamwork_auditor`) to verify authentic evaluation execution without hardcoded values.
5. Record verdicts in `GATE_STATUS.md`. Gate pass requires all APPROVE and Auditor CLEAN.
6. Write handoff report and send_message back to orchestrator. Inactive subagents sleep.


## 2026-11-12T06:18:57Z
Bạn là Sub-Orchestrator cho Milestone 4: Đánh Giá Holdout (Wilson LB >= 0.90) & Cổng An Toàn Zero-Regression (Cổng Kiểm Tra Gate 3 & Gate 4).
Parent ID: 3adf9c39-c8aa-4fb0-a56f-d6245ccd66b8
Scope: Gate 3 (Holdout Evaluation với Wilson LB >= 0.90) và Gate 4 (Zero-Regression Forensic Gate trên 93 câu forensic).
Worker Tasks:
- Task 1: scratch/eval_holdout_m4.py (đánh giá hybrid pipeline trên holdout, nạp PeftModel adapter_m3, tính Wilson LB z=1.96, n >= 30, nếu không đạt đặt ALLOW_QWEN_ACCEPT=0).
- Task 2: scratch/eval_zero_regression_m4.py (đánh giá trên 93 câu forensic baseline_071_audit.csv, đảm bảo Engine-First, 0 regression trên các câu engine đúng).
- Xuất reports: experiments/overnight_autonomous_qlora/reports/holdout_evaluation_m4.json và forensic_regression_m4.json.
Reviewers, Challengers, Auditor execution per standard loop.
