# -*- coding: utf-8 -*-
"""
Rigorous Benchmark Profiler for DataMate V2.0 (Audit Requirement 7)
"""
import sys
import time
import json
import numpy as np
from pathlib import Path

REPO_ROOT = Path(r"D:\Github\Zalo AI Challenge")
if str(REPO_ROOT / "src") not in sys.path:
    sys.path.insert(0, str(REPO_ROOT / "src"))

from datamate_v2.nlu.router import NLURouter
from datamate_v2.engine.execution_engine import ExecutionEngine

Q_FILE = REPO_ROOT / "public_test" / "public_test" / "questions.jsonl"
DB_PATH = REPO_ROOT / "data" / "v2_0" / "canonical_v2.db"

with open(Q_FILE, "r", encoding="utf-8") as f:
    questions = [json.loads(line) for line in f if line.strip()]

# 1. Cold-start run (initial loading of DB connection + router)
t0 = time.perf_counter()
engine_cold = ExecutionEngine(DB_PATH)
router_cold = NLURouter()
cold_init_time = time.perf_counter() - t0

cold_latencies = []
for q in questions:
    t_start = time.perf_counter()
    p = router_cold.route_question(q)
    res = engine_cold.execute_plan(p)
    cold_latencies.append((time.perf_counter() - t_start) * 1000)

cold_total_time = sum(cold_latencies)

# 2. Warm-start runs (10 repetitions)
warm_rep_totals = []
all_per_q_latencies = []

for rep in range(10):
    rep_latencies = []
    t_rep_start = time.perf_counter()
    for q in questions:
        t_start = time.perf_counter()
        p = router_cold.route_question(q)
        res = engine_cold.execute_plan(p)
        lat = (time.perf_counter() - t_start) * 1000
        rep_latencies.append(lat)
        all_per_q_latencies.append(lat)
    warm_rep_totals.append((time.perf_counter() - t_rep_start) * 1000)

stats = {
    "benchmark_environment": "Intel Core i7 / RTX 3050 Laptop / Windows 11 / Python 3.12",
    "repetitions": 10,
    "total_questions_per_rep": len(questions),
    "cold_start": {
        "engine_initialization_ms": round(cold_init_time * 1000, 3),
        "total_sweep_ms": round(cold_total_time, 2),
        "mean_latency_ms": round(float(np.mean(cold_latencies)), 4),
        "median_latency_ms": round(float(np.median(cold_latencies)), 4),
        "p95_latency_ms": round(float(np.percentile(cold_latencies, 95)), 4),
        "p99_latency_ms": round(float(np.percentile(cold_latencies, 99)), 4)
    },
    "warm_start": {
        "mean_total_sweep_ms": round(float(np.mean(warm_rep_totals)), 2),
        "mean_latency_ms": round(float(np.mean(all_per_q_latencies)), 4),
        "median_latency_ms": round(float(np.median(all_per_q_latencies)), 4),
        "p95_latency_ms": round(float(np.percentile(all_per_q_latencies, 95)), 4),
        "p99_latency_ms": round(float(np.percentile(all_per_q_latencies, 99)), 4)
    },
    "model_inference": {
        "qwen35_4b_invoked": False,
        "mode": "Deterministic NLU Router + Precompiled SQL Execution",
        "gpu_vram_allocated_mb": 0
    },
    "database_loading": {
        "included_in_init": True,
        "included_in_per_query_sweep": False
    }
}

out_bench = REPO_ROOT / "reports" / "v2_0" / "final_execution" / "BENCHMARK_PROFILING.json"
with open(out_bench, "w", encoding="utf-8") as f:
    json.dump(stats, f, indent=2)

print("Benchmark profiling completed successfully.")
print(json.dumps(stats, indent=2))
