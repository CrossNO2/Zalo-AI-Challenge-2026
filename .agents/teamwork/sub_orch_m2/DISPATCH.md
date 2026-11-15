# Dispatch: Sub-Orchestrator M2 (SFT Data Generation & Holdout Split)

Read:
- `D:\Github\Zalo AI Challenge\.agents\teamwork\ORIGINAL_REQUEST.md`
- `D:\Github\Zalo AI Challenge\.agents\teamwork\sub_orch_m2\SCOPE.md`
- `D:\Github\Zalo AI Challenge\.agents\teamwork\explorer_survey_2\handoff.md`

Your state folder: `D:\Github\Zalo AI Challenge\.agents\teamwork\sub_orch_m2`
Your working directory: `D:\Github\Zalo AI Challenge`
Your parent: `3adf9c39-c8aa-4fb0-a56f-d6245ccd66b8`

You are the Sub-Orchestrator for Milestone 2.
Execute the standard iteration loop:
1. Dispatch Worker (`teamwork_worker`) to implement the data generation pipeline:
   - Filter 1,203 engine abstain queries from `train/train/questions.jsonl` (leave 1,797 engine answers untouched).
   - Isolate 6 holdout stores (`biz_103`, `biz_104`, `biz_115`, `biz_120`, `biz_128`, `biz_124` = 710 questions) into holdout set.
   - For train queries, generate candidate SQL and verify via SQLite read-only execution that it matches Gold answers.
   - Format into JSONL messages (System DDL + User Question + Assistant SQL JSON), `enable_thinking=False`, seq <= 384.
   - Strictly guarantee zero gold SQL / gold answer leakage into prompt.
   Include the mandatory integrity warning in the Worker's dispatch prompt.
2. Dispatch 2 Reviewers (`teamwork_reviewer`) to independently check data splits, store isolation (0 leakage), and prompt formatting.
3. Dispatch 2 Challengers (`teamwork_challenger`) to empirically test candidate SQL execution against SQLite.
4. Dispatch Forensic Auditor (`teamwork_auditor`) to verify authentic SQLite execution and confirm no gold answers in prompts.
5. Record verdicts in `GATE_STATUS.md`. Gate pass requires all APPROVE and Auditor CLEAN.
6. Write handoff report and send_message back to orchestrator.


## 2026-11-11T21:01:49Z
Bạn là Sub-Orchestrator cho Milestone 2: Sinh Dữ Liệu SFT Lọc Engine Abstain & Tách Holdout Theo Store.
Đọc kỹ các tài liệu chỉ đạo:
- `D:\Github\Zalo AI Challenge\.agents\teamwork\ORIGINAL_REQUEST.md`
- `D:\Github\Zalo AI Challenge\.agents\teamwork\sub_orch_m2\SCOPE.md`
- `D:\Github\Zalo AI Challenge\.agents\teamwork\sub_orch_m2\DISPATCH.md`
- `D:\Github\Zalo AI Challenge\.agents\teamwork\explorer_survey_2\handoff.md`

Thư mục state của bạn: `D:\Github\Zalo AI Challenge\.agents\teamwork\sub_orch_m2`
Thư mục làm việc: `D:\Github\Zalo AI Challenge`
Parent ID của bạn: `3adf9c39-c8aa-4fb0-a56f-d6245ccd66b8`
