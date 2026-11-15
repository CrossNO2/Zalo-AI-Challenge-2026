# Disk cleanup — Task 04

## Before

`docker images` (relevant):

- datamate-gated-v3-safe `242a25411898`
- datamate-gated-v2 `306437227e55`
- datamate-gated-v1-final / v1 / v1-clean `faaff24a9f79` / `4a02d807de78`
- datamate-dayc-safe / dayc / final `8d870718db2e`
- datamate-daya-safe / daya2 / dayb-safe `d2858197879a`
- datamate-daya `90b7c07e9876`
- datamate-day7-safe `64411e45b297`
- base CUDA image `417bd75df636` and unrelated app images

`docker system df` before:

| type | total | size |
|---|---:|---:|
| Images | 24 | 43.59 GB |
| Containers | 9 | 55.07 MB |
| Local volumes | 17 | 2.09 GB |
| Build cache | 82 | 14.17 GB |

Free: **D 47.16 GB, C 24.43 GB**.

## Actions

- Backed up gate configs, SUBMIT files, reports and eval to `archive/`.
- Deleted the superseded image tags: day7, dayA, dayB, dayC, gated-v1 variants,
  gated-v2, `datamate-final`, dayc, daya2, dayb, daya.
- `docker image prune -f`, `docker builder prune -af`, `docker container prune -f`.
- Removed `qwen_pipeline/checkpoints`, `data`, `data_fix4`, `data_arch`, `out`.
- Removed all `datamate_*` named volumes (normalized/output caches only).
- Kept `datamate-gated-v3-safe` and Qwen weights.

## After

| item | value |
|---|---:|
| Images | 17 / 43.51 GB total |
| Containers | 0 |
| Build cache | 0 |
| Local volumes | 8 / 623.6 MB |
| Free D | **45.97 GB** |
| Free C | **24.44 GB** |
| v3-safe image | **242a25411898**, 30.4 GB |

Smoke test after cleanup: full 1,000 Public via `datamate-gated-v3-safe`
(predict-only, pre-normalized) → 60 answered, 940 abstain, SHA-256
`6eef7e9391201ecc27e97aefe83625e80f7766a696ae82a778898275ed477b75`.

## Final submission space

- Image is already in Docker storage (30.4 GB).
- A `docker save` tar is about 30.4 GB.
- Needed additional space = tar 30.4 + 10 GB buffer = **40.4 GB**.
- D has **45.97 GB** free → **sufficient**, leaving ~5.5 GB.
- C cannot hold the tar alone (24.4 GB).
- Use D: for the tar; a gzip stream would be smaller but is not required.

## Warning

If Docker Desktop does not reclaim deleted layer space back to the host, D free
could stay lower than the arithmetic suggests; check immediately before
`docker save`. Current check passes.
