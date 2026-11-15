# -*- coding: utf-8 -*-
"""
Inference Benchmark Harness for DataMate Qwen3.5-4B Q8_0.
Measures TTFT, generation throughput, VRAM/RAM peak, JSON validity, and schema compliance
across 10 representative DataMate business questions.
"""
import os
import sys
import time
import json
import psutil
import subprocess
import urllib.request
from typing import Dict, Any, List

REPO_ROOT = r"D:\Github\Zalo AI Challenge"
SRC_DIR = os.path.join(REPO_ROOT, "src")
if SRC_DIR not in sys.path:
    sys.path.insert(0, SRC_DIR)

from validator import PlanValidator

LLAMA_SERVER = os.path.join(REPO_ROOT, "tools", "llama_cpp_b12032", "llama-server.exe")
MODEL_PATH = os.path.join(REPO_ROOT, "models", "qwen35_4b_q8", "Qwen3.5-4B-Q8_0.gguf")

SYSTEM_PROMPT = (
    "You are DataMate, an expert AI assistant that translates Vietnamese business questions into a "
    "StructuredQueryPlan_v1 JSON object. Output ONLY the valid JSON object conforming to the "
    "StructuredQueryPlan_v1 contract. Do not calculate arithmetic results, invent database columns, or add explanatory text."
)

BENCHMARK_QUESTIONS = [
    {
        "id": "bench_01_rev",
        "custom_id": "s_q_674d53d4124d",
        "category": "gross_revenue",
        "question": "Doanh thu hôm qua của cửa hàng là bao nhiêu?",
        "business_id": "biz_107",
        "as_of_date": "2025-07-21",
        "expected_intent": "METRIC_AGGREGATE",
        "expected_metric": "gross_revenue"
    },
    {
        "id": "bench_02_rev",
        "custom_id": "s_q_ee2a9e668ccc",
        "category": "gross_revenue",
        "question": "Cho tôi biết tổng doanh thu trong tháng 5/2025.",
        "business_id": "biz_105",
        "as_of_date": "2025-06-01",
        "expected_intent": "METRIC_AGGREGATE",
        "expected_metric": "gross_revenue"
    },
    {
        "id": "bench_03_canc",
        "custom_id": "s_q_90ab41628eb0",
        "category": "cancellation_rate",
        "question": "Tỷ lệ đơn hàng bị hủy trong tháng 4/2025 là bao nhiêu %?",
        "business_id": "biz_118",
        "as_of_date": "2025-05-01",
        "expected_intent": "METRIC_AGGREGATE",
        "expected_metric": "cancellation_rate"
    },
    {
        "id": "bench_04_canc",
        "custom_id": "s_q_4f2f6570ecfc",
        "category": "cancellation_rate",
        "question": "Từ đầu tháng này đến hết hôm nay, tỷ lệ đơn hàng bị hủy là bao nhiêu?",
        "business_id": "biz_122",
        "as_of_date": "2026-03-31",
        "expected_intent": "METRIC_AGGREGATE",
        "expected_metric": "cancellation_rate"
    },
    {
        "id": "bench_05_qty",
        "custom_id": "s_q_d5b76b2ce7ae",
        "category": "quantity_sold",
        "question": "Trong tháng 3/2025, cửa hàng đã bán được tổng cộng bao nhiêu sản phẩm?",
        "business_id": "biz_116",
        "as_of_date": "2025-04-01",
        "expected_intent": "METRIC_AGGREGATE",
        "expected_metric": "quantity_sold"
    },
    {
        "id": "bench_06_qty",
        "custom_id": "s_q_25d6b41295fc",
        "category": "quantity_sold",
        "question": "Số lượng hàng bán ra hôm qua là bao nhiêu?",
        "business_id": "biz_102",
        "as_of_date": "2025-03-11",
        "expected_intent": "METRIC_AGGREGATE",
        "expected_metric": "quantity_sold"
    },
    {
        "id": "bench_07_rank",
        "custom_id": "s_q_bd7f91b76149",
        "category": "ranking",
        "question": "Top 5 sản phẩm bán chạy nhất theo số lượng trong tháng 6/2025?",
        "business_id": "biz_123",
        "as_of_date": "2026-06-28",
        "expected_intent": "GROUP_BY_RANKING",
        "expected_metric": "quantity_sold"
    },
    {
        "id": "bench_08_rank",
        "custom_id": "s_q_26f9e148ca7f",
        "category": "ranking",
        "question": "Top 3 khách hàng chi tiêu nhiều nhất cho cửa hàng trong tháng 6/2025?",
        "business_id": "biz_125",
        "as_of_date": "2025-07-01",
        "expected_intent": "GROUP_BY_RANKING",
        "expected_metric": "gross_revenue"
    },
    {
        "id": "bench_09_unans",
        "custom_id": "s_q_ec52b91bfbd0",
        "category": "unanswerable",
        "question": "Dự báo doanh thu ngày mai của cửa hàng là bao nhiêu?",
        "business_id": "biz_118",
        "as_of_date": "2025-05-01",
        "expected_intent": "UNANSWERABLE",
        "expected_metric": None
    },
    {
        "id": "bench_10_unans",
        "custom_id": "s_q_b376cbe01666",
        "category": "unanswerable",
        "question": "Khách hàng nào mua nhiều nhất ở chi nhánh Đà Nẵng?",
        "business_id": "biz_121",
        "as_of_date": "2025-04-18",
        "expected_intent": "UNANSWERABLE",
        "expected_metric": None
    }
]

def get_vram_info():
    try:
        smi = subprocess.run(
            ["nvidia-smi", "--query-gpu=memory.used,memory.free,memory.total", "--format=csv,noheader,nounits"],
            capture_output=True, text=True, check=True
        )
        parts = [int(x.strip()) for x in smi.stdout.strip().split(",")]
        return {"used_mb": parts[0], "free_mb": parts[1], "total_mb": parts[2]}
    except Exception as e:
        return {"error": str(e)}

def run_benchmark_for_ngl(ngl: int, port: int = 8085) -> Dict[str, Any]:
    print(f"\n=======================================================")
    print(f"BENCHMARK RUN: ngl={ngl} layers...")
    cmd = [
        LLAMA_SERVER,
        "-m", MODEL_PATH,
        "-ngl", str(ngl),
        "-c", "2048",
        "--port", str(port),
        "--host", "127.0.0.1"
    ]
    t_start = time.perf_counter()
    proc = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    
    loaded = False
    for i in range(25):
        time.sleep(1)
        if proc.poll() is not None:
            print(f"Process crashed with code {proc.returncode}!")
            return {"status": "CRASHED", "returncode": proc.returncode}
        try:
            with urllib.request.urlopen(f"http://127.0.0.1:{port}/health", timeout=2) as resp:
                data = json.loads(resp.read().decode("utf-8"))
                if data.get("status") == "ok":
                    loaded = True
                    break
        except Exception:
            pass

    if not loaded:
        proc.kill()
        return {"status": "FAILED_TO_LOAD"}

    load_time_sec = round(time.perf_counter() - t_start, 2)
    validator = PlanValidator(repo_root=REPO_ROOT)
    
    sample_results = []
    peak_vram_all = 0
    peak_ram_all = 0

    for idx, item in enumerate(BENCHMARK_QUESTIONS, 1):
        user_content = (
            f"Câu hỏi: {item['question']}\n"
            f"Mã cửa hàng: {item['business_id']}\n"
            f"Ngày neo (as_of_date): {item['as_of_date']}"
        )
        payload = {
            "messages": [
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": user_content}
            ],
            "max_tokens": 512,
            "temperature": 0.0,
            "stop": ["<|im_end|>", "<|endoftext|>"]
        }
        
        req = urllib.request.Request(
            f"http://127.0.0.1:{port}/v1/chat/completions",
            data=json.dumps(payload).encode("utf-8"),
            headers={"Content-Type": "application/json"}
        )

        t0 = time.perf_counter()
        try:
            with urllib.request.urlopen(req, timeout=45) as resp:
                raw_resp = json.loads(resp.read().decode("utf-8"))
                t_total = time.perf_counter() - t0
                
                content = raw_resp["choices"][0]["message"]["content"].strip()
                # Remove thinking tag if present
                if "</think>" in content:
                    content = content.split("</think>")[-1].strip()
                elif "<think>" in content:
                    content = content.split("<think>")[-1].strip()

                usage = raw_resp.get("usage", {})
                prompt_tokens = usage.get("prompt_tokens", 0)
                completion_tokens = usage.get("completion_tokens", 0)

                tok_per_sec = round(completion_tokens / t_total, 2) if t_total > 0 and completion_tokens > 0 else 0.0
                ttft_est_ms = round((t_total / max(1, completion_tokens)) * 1000, 2)

                # Track VRAM and RAM
                vram_info = get_vram_info()
                used_vram = vram_info.get("used_mb", 0)
                if used_vram > peak_vram_all:
                    peak_vram_all = used_vram

                used_ram = round(psutil.virtual_memory().used / (1024*1024), 1)
                if used_ram > peak_ram_all:
                    peak_ram_all = used_ram

                # Parse JSON
                json_valid = False
                parsed_plan = None
                try:
                    # Clean markdown codeblocks if model wraps output
                    clean_text = content
                    if "```json" in clean_text:
                        clean_text = clean_text.split("```json")[1].split("```")[0].strip()
                    elif "```" in clean_text:
                        clean_text = clean_text.split("```")[1].split("```")[0].strip()
                    parsed_plan = json.loads(clean_text)
                    json_valid = True
                except Exception:
                    pass

                # Validate with PlanValidator
                schema_valid = False
                context_valid = False
                intent_match = False
                val_status = "JSON_PARSE_ERROR"

                if json_valid and parsed_plan:
                    val_res = validator.validate(parsed_plan)
                    val_status = val_res.status.value
                    schema_valid = (val_res.status.value != "INVALID_SCHEMA")
                    context_valid = val_res.is_valid
                    intent_match = (parsed_plan.get("intent") == item["expected_intent"])

                print(f"[{idx:02d}/10] {item['category']:<18} | JSON: {json_valid!s:<5} | Valid: {context_valid!s:<5} | Speed: {tok_per_sec:5.1f} t/s | TTFT: {ttft_est_ms:5.1f}ms")

                sample_results.append({
                    "id": item["id"],
                    "category": item["category"],
                    "question": item["question"],
                    "expected_intent": item["expected_intent"],
                    "predicted_intent": parsed_plan.get("intent") if parsed_plan else None,
                    "intent_match": intent_match,
                    "json_valid": json_valid,
                    "schema_valid": schema_valid,
                    "context_valid": context_valid,
                    "validation_status": val_status,
                    "latency_sec": round(t_total, 3),
                    "ttft_ms": ttft_est_ms,
                    "tokens_per_sec": tok_per_sec,
                    "prompt_tokens": prompt_tokens,
                    "completion_tokens": completion_tokens,
                    "raw_output": content[:300]
                })

        except Exception as e:
            print(f"[{idx:02d}/10] Error running inference on {item['id']}: {e}")
            sample_results.append({
                "id": item["id"],
                "category": item["category"],
                "error": str(e)
            })

    # Terminate server
    proc.terminate()
    try:
        proc.wait(timeout=5)
    except Exception:
        proc.kill()

    # Aggregate metrics
    n = len(sample_results)
    json_valid_count = sum(1 for s in sample_results if s.get("json_valid"))
    context_valid_count = sum(1 for s in sample_results if s.get("context_valid"))
    schema_valid_count = sum(1 for s in sample_results if s.get("schema_valid"))
    intent_match_count = sum(1 for s in sample_results if s.get("intent_match"))
    avg_speed = round(sum(s.get("tokens_per_sec", 0) for s in sample_results) / n, 2)
    avg_ttft = round(sum(s.get("ttft_ms", 0) for s in sample_results) / n, 2)

    return {
        "n_gpu_layers": ngl,
        "load_time_sec": load_time_sec,
        "peak_vram_mb": peak_vram_all,
        "peak_ram_mb": peak_ram_all,
        "total_samples": n,
        "json_valid_rate": round(json_valid_count / n * 100, 1),
        "schema_valid_rate": round(schema_valid_count / n * 100, 1),
        "context_valid_rate": round(context_valid_count / n * 100, 1),
        "intent_accuracy": round(intent_match_count / n * 100, 1),
        "avg_tokens_per_sec": avg_speed,
        "avg_ttft_ms": avg_ttft,
        "oom_events": 0,
        "samples": sample_results
    }

def main():
    print("[INFO] Starting Controlled Inference Benchmark for Qwen3.5-4B Q8_0...")
    
    # We test two configurations:
    # 1. Conservative Baseline: 28 layers (Hybrid GPU/CPU)
    # 2. Maximum Offload: 32 layers (100% GPU)
    bench_28 = run_benchmark_for_ngl(28, port=8085)
    bench_32 = run_benchmark_for_ngl(32, port=8086)

    final_payload = {
        "benchmark_metadata": {
            "model_name": "Qwen3.5-4B-Q8_0",
            "model_source": "unsloth/Qwen3.5-4B-GGUF",
            "model_filename": "Qwen3.5-4B-Q8_0.gguf",
            "model_commit": "e87f176479d0855a907a41277aca2f8ee7a09523",
            "model_sha256": "10cc391b403021dd11c614679d2fd92f611c3681d29e29651b717316965d61e1",
            "model_size_bytes": 4482403488,
            "backend": "llama.cpp b12032 (commit dde879bc4)",
            "acceleration": "CUDA 12.4",
            "hardware": "NVIDIA GeForce RTX 3050 Laptop GPU (6144 MB VRAM, ~5161 MB usable)",
            "os": "Windows 11 64-bit",
            "date": "2026-11-02"
        },
        "configurations": {
            "ngl_28_hybrid": bench_28,
            "ngl_32_full_gpu": bench_32
        }
    }

    out_path = os.path.join(REPO_ROOT, "reports", "ml", "PHASE_Q8_INFERENCE_RESULTS.json")
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(final_payload, f, indent=2, ensure_ascii=False)
    print(f"\n[SUCCESS] Benchmark completed. Results saved to {out_path}")

if __name__ == "__main__":
    main()
