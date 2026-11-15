# engine_v5 — deterministic rebuild (work in progress)

Read-only source data lives at `D:\Github\Zalo AI Challenge`.
All outputs go under `engine_v5/reports/`.

## What is here

```
dm/
  config.py      paths
  text.py        Vietnamese fold, money, date, period parsers
  io.py          stdlib xlsx / csv / sqlite readers
  schema.py      header detection + per-table profile
  dataset.py     declarative store contracts -> orders / lines
  engine.py      deterministic question -> metric execution
  audit.py       reproduce the 95 answered rows of BASELINE_PORTAL_071
  candidate.py   review-only 081 correction candidate
  profile.py     44-store schema profiler
reports/
  profiles/      public_profile.json, train_profile.json, PROFILE_44.md
  baseline/      baseline_071_audit.csv, BASELINE_071_FORENSIC.md
  candidates/    BASELINE_PORTAL_081_CANDIDATE.jsonl + manifest (NOT submitted)
```

## Run

Use the project venv:

```powershell
$py = "D:\Github\Zalo AI Challenge\.venv\Scripts\python.exe"
cd "D:\Github\Zalo AI Challenge\engine_v5"
$env:PYTHONIOENCODING = "utf-8"
& $py -m dm.audit
& $py -m dm.candidate
```

`dm.audit` rebuilds every baseline store from raw files. It takes ~4 minutes and
writes `reports/baseline/baseline_071_audit.csv`.

## Invariants

- No answer value or question id is read by `engine.py`.
- `candidate.py` is review-only and writes under `reports/`, never `submissions/`.
- `BASELINE_PORTAL_071.jsonl` remains read-only with sha256
  `bd0e3263f314b7b8cab383f1350530d0c060c0fc9bece1851ddd06dbebdea55d`.

## Current result

88/95 baseline answers reproduced. 5 proven baseline errors are documented in
`reports/baseline/BASELINE_071_FORENSIC.md`; a 5-line correction candidate
(`BASELINE_PORTAL_081_CANDIDATE.jsonl`) is staged for review only.
