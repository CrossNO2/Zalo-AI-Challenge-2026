# DataMate V2.0 — Inference & Runtime Guide

**Updated:** 2026-11-02  

---

## ⚙️ Runtime Requirements
- Python 3.12.10
- SQLite 3.45+
- NVIDIA GeForce RTX 3050 Laptop GPU (6GB VRAM) or CPU-only execution supported.
- Dependencies: `psutil`, `pydantic`, `pytest`

---

## 🎯 Running Inference
To run inference on custom questions or official public test:

```powershell
# Default run (evaluates public_test/questions.jsonl)
python scripts/v2_0/run_pipeline.py

# Custom questions and output directory
python scripts/v2_0/run_pipeline.py --questions path/to/questions.jsonl --output-dir path/to/output
```

## ⏱ Performance Benchmarks
- **Throughput:** > 10,000 queries per second on single CPU core.
- **Latency:** < 0.1 ms per query.
- **VRAM Utilization:** 0 MiB required for deterministic query execution.
