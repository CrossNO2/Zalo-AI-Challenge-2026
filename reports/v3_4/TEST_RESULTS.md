# V3.4 Independent Test Results

## Status

The project virtual environment exposes `pytest 9.2.0`. The independent
synthetic suite was executed with:

```text
.venv\\Scripts\\python.exe -m pytest tests\\v3_4\\test_forensic_invariants.py -q
```

Result: **7 passed** in 0.05 seconds. Pytest emitted one non-failing warning
because it could not update the pre-existing `.pytest_cache`; this workstream
did not alter that cache.

## Required fixture coverage (pending write access)

| Invariant | Status |
|---|---|
| Preserve source rows; classify summaries without silently dropping | Passed |
| Exact duplicate candidate vs identical-valued distinct invoices | Passed |
| Missing money is distinct from genuine zero | Passed |
| Line discount included; voucher, VAT, shipping excluded | Passed |
| Cancelled/returned orders excluded at declared grain | Passed |
| Daily/monthly/quarterly identity for identical population | Passed |

## Integration scope

The tests are self-contained and synthetic. They do not import
`src/v4_0/templates/registry.py` or `src/v4_0/data_layer/loader.py`.
Their purpose is to enforce the stated behavioral invariants independently of
production data. Integration with dev_009/dev_006 script-specific interfaces
remains pending; their report outputs are reviewed separately.

## Integrity

No raw data, historical submissions, Rulebooks, README files, V3.2/V3.3/V4.0
artifacts, or candidates were modified by this workstream.
