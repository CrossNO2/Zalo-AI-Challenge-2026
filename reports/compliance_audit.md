# Compliance audit — engine_v5 + qwen_pipeline

**Scope:** runtime package (`engine_v5/dm`, `qwen_pipeline`) before rebuilding the gated image.
**Rule:** no store-id/question-id hardcoding; any rule that can only be justified by Public must be replaced by train evidence or removed.

## Findings and decisions

| file:line | code | suspicion | decision |
|---|---|---|---|
| `engine_v5/dm/candidate.py` | dict keyed by `q_49b8346a...`, `q_b2bbe9c1...`, etc. | Public question ids and per-question corrections inside the engine package. | **Moved** to `eval/legacy/candidate_public.py`; never imported by Docker runtime. |
| `engine_v5/dm/dataset.py` (old L142-248) | `CONTRACTS = {"dev_001": ..., "dev_014": ...}` | Store-specific public schema contracts inside runtime package. Docker `prepare.py` always infers, but the public ids were still shipped. | **Moved** to `eval/public_contracts.py` (audit only). `build_dataset` now requires an explicit contract. |
| `engine_v5/dm/normalize.py` (old L106-107) | `if split == "public" and sid in CONTRACTS: contract = CONTRACTS[sid]` | Public-only branch keyed by store id. | **Removed**; normalization always uses structural inference. |
| `engine_v5/dm/audit.py` | `from .dataset import CONTRACTS` | Audit-only manual contracts. | **Changed** to import `eval/public_contracts.py` for the manual forensic audit only; `--infer` path is unaffected. |
| `engine_v5/dm/build_sql_sft.py:75` | `--holdout-stores` default `biz_112,biz_118,biz_130` | Store ids as default CLI value in a training helper. | **Removed** default; empty means no holdout override. |
| `engine_v5/dm/item_identity.py:24` | comment “The Portal probe proved…” | Rule provenance came from a Portal probe, not train/rulebook. | **Rewritten** to rulebook §8 / coffee §6 justification; logic unchanged. |
| `engine_v5/dm/dataset.py` status vocabulary | generic fold/alias lists (`huy`, `tra hang`, …) | Status aliases are generic Vietnamese words, not dev_008-specific. | **Keep**; no store id in the rule. |
| `engine_v5/dm/engine.py` growth block | `GROWTH_ANSWERS_ENABLED = False` | Public-derived threshold? No: measured on train (71.4%). | **Keep disabled** until it passes the train gate. |
| `engine_v5/dm/engine.py` item dedup | dedup disabled | A rule that fixed public biz_106 but broke public dev_006. | **Keep disabled**; no public-only rule in runtime. |

## Grep evidence after fixes

```text
engine_v5/dm/*.py:
  no q_<hex> ids
  no biz_<digits>
  no dev_<3 digits>
  no literal 243 / 246
  remaining matches only in audit_* tooling (baseline file path) and comments
```

`qwen_pipeline/` has no store/question ids. `predict_hybrid.py` reads ids only from `/data/questions.jsonl`.

## Remaining risks

- `engine_v5/reports/` (public normalized DBs, audit CSVs) is still copied by the old Dockerfile. The next Dockerfile copies only `engine_v5/dm` and `qwen_pipeline`, so no public artifacts ship.
- `audit.py` still points to the public baseline file by name; it is a local forensic tool, not part of the container entrypoint.
- Public contracts are retained only for forensic reproducibility; Docker `prepare.py` does not import them.

## Verdict

No irreducible hardcode blocks the pipeline. All public-only tables are out of the runtime
package and the two public-derived rules (item variant merge, growth) are either
rulebook-justified or disabled pending the train gate.
