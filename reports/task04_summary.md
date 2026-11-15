# Task 04 summary

1. **Disk:** before 24 images / 43.59 GB / 14.17 GB build cache; after 17 images
   / 0 cache / 0 containers, D free **45.97 GB**, v3-safe image 30.4 GB.
2. Final submission needs tar 30.4 GB + 10 GB buffer = 40.4 GB; D has 45.97 GB →
   **enough**, leaves ~5.5 GB.
3. v3-safe survives cleanup; smoke test reproduces
   `6eef7e9391201ecc27e97aefe83625e80f7766a696ae82a778898275ed477b75`.
4. Public rulebook differs from train as a document (new sections and “ngày đắt
   khách nhất”), but the three v1 dependency rows are identical.
5. Added guard: `đắt khách` peak questions abstain; rulebook fingerprint module
   ready but not baked (no v4 build).
6. Model intent classifier finished 2,960 train labels: agreement 34.7%,
   agreement precision 63.8% vs 11.0% disagreement.
7. Gate v4 CV: **+0.0654** vs v3-safe +0.0502; agree groups
   `ORDER_COUNT|agree` n=140 / 77.1%, `PERCENT|agree` n=76 / 94.7%.
8. Public leak test: agree lets through **68/142** v2 extra (51 ORDER_COUNT,
   17 REVENUE) — **>30 stop threshold**.
9. Stop condition triggered; **no v4 image, no merge**; final baseline remains
   `datamate-gated-v3-safe`.
10. C1 runtime compliance passes (route logs, incremental kill test 104 valid
    lines, `/data:ro`); C2 remains partial (rulebook statically encoded, no
    shipped rule depends on the disabled return-feature group).

Deliverables:

- `reports/disk_cleanup.md`
- `reports/rulebook_guard.md`
- `reports/model_filter.md`
- `reports/compliance_runtime.md`
- `reports/rulebook_param.md`
- `reports/task04_summary.md`
- `archive/` backup of gate configs, SUBMIT files, reports, eval
- Image `datamate-gated-v3-safe` (`242a25411898`); no v4 image
