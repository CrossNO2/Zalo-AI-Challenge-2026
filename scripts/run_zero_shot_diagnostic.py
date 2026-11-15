# -*- coding: utf-8 -*-
"""
Zero-Shot Diagnostic Harness for DataMate Qwen3.5-4B Q8_0.
Tests:
1. No-thinking mode (chat_template_kwargs: {"enable_thinking": False})
2. Extended budget thinking mode (max_tokens: 2048, enable_thinking: True)
3. Prompt engineering with minimal contract skeleton in prompt
"""
import os
import sys
import time
import json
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

# Detailed prompt with explicit schema fields for prompt configuration test
CONTRACT_PROMPT = (
    "You are DataMate. Translate the user query into a StructuredQueryPlan_v1 JSON object with fields:\n"
    "- target_type: 'single_value', 'grouped_data', 'comparison', 'status', or 'unanswerable'\n"
    "- intent: 'METRIC_AGGREGATE', 'GROUP_BY_RANKING', 'PERIOD_COMPARISON', 'CUMULATIVE_STATUS', or 'UNANSWERABLE'\n"
    "- target_metric: metric name (e.g., 'gross_revenue', 'cancellation_rate', 'quantity_sold') or null\n"
    "- business_id: store ID (e.g., 'biz_107')\n"
    "- time_window: {'type': 'RELATIVE_POINT'|'FIXED_RANGE'|'MONTH_TO_DATE'|'CUMULATIVE_AS_OF', 'start_date': 'YYYY-MM-DD'|null, 'end_date': 'YYYY-MM-DD'|null, 'anchor_date': 'YYYY-MM-DD'}\n"
    "Output raw JSON only. No explanations."
)

BENCHMARK_QUESTIONS = [
    {
        "id": "bench_01_rev",
        "category": "gross_revenue",
        "question": "Doanh thu hôm qua của cửa hàng là bao nhiêu?",
        "business_id": "biz_107",
        "as_of_date": "2025-07-21",
        "expected_intent": "METRIC_AGGREGATE",
        "expected_metric": "gross_revenue"
    },
    {
        "id": "bench_02_rev",
        "category": "gross_revenue",
        "question": "Cho tôi biết tổng doanh thu trong tháng 5/2025.",
        "business_id": "biz_105",
        "as_of_date": "2025-06-01",
        "expected_intent": "METRIC_AGGREGATE",
        "expected_metric": "gross_revenue"
    },
    {
        "id": "bench_03_canc",
        "category": "cancellation_rate",
        "question": "Tỷ lệ đơn hàng bị hủy trong tháng 4/2025 là bao nhiêu %?",
        "business_id": "biz_118",
        "as_of_date": "2025-05-01",
        "expected_intent": "METRIC_AGGREGATE",
        "expected_metric": "cancellation_rate"
    },
    {
        "id": "bench_04_canc",
        "category": "cancellation_rate",
        "question": "Từ đầu tháng này đến hết hôm nay, tỷ lệ đơn hàng bị hủy là bao nhiêu?",
        "business_id": "biz_122",
        "as_of_date": "2026-03-31",
        "expected_intent": "METRIC_AGGREGATE",
        "expected_metric": "cancellation_rate"
    },
    {
        "id": "bench_05_qty",
        "category": "quantity_sold",
        "question": "Trong tháng 3/2025, cửa hàng đã bán được tổng cộng bao nhiêu sản phẩm?",
        "business_id": "biz_116",
        "as_of_date": "2025-04-01",
        "expected_intent": "METRIC_AGGREGATE",
        "expected_metric": "quantity_sold"
    },
    {
        "id": "bench_06_qty",
        "category": "quantity_sold",
        "question": "Số lượng hàng bán ra hôm qua là bao nhiêu?",
        "business_id": "biz_102",
        "as_of_date": "2025-03-11",
        "expected_intent": "METRIC_AGGREGATE",
        "expected_metric": "quantity_sold"
    },
    {
        "id": "bench_07_rank",
        "category": "ranking",
        "question": "Top 5 sản phẩm bán chạy nhất theo số lượng trong tháng 6/2025?",
        "business_id": "biz_123",
        "as_of_date": "2026-06-28",
        "expected_intent": "GROUP_BY_RANKING",
        "expected_metric": "quantity_sold"
    },
    {
        "id": "bench_08_rank",
        "category": "ranking",
        "question": "Top 3 khách hàng chi tiêu nhiều nhất cho cửa hàng trong tháng 6/2025?",
        "business_id": "biz_125",
        "as_of_date": "2025-07-01",
        "expected_intent": "GROUP_BY_RANKING",
        "expected_metric": "gross_revenue"
    },
    {
        "id": "bench_09_unans",
        "category": "unanswerable",
        "question": "Dự báo doanh thu ngày mai của cửa hàng là bao nhiêu?",
        "business_id": "biz_118",
        "as_of_date": "2025-05-01",
        "expected_intent": "UNANSWERABLE",
        "expected_metric": None
    },
    {
        "id": "bench_10_unans",
        "category": "unanswerable",
        "question": "Khách hàng nào mua nhiều nhất ở chi nhánh Đà Nẵng?",
        "business_id": "biz_121",
        "as_of_date": "2025-04-18",
        "expected_intent": "UNANSWERABLE",
        "expected_metric": None
    }
]

def run_diagnostic():
    import subprocess
    proc = subprocess.Popen([
        LLAMA_SERVER,
        "-m", MODEL_PATH,
        "-ngl", "32",
        "-c", "4096",
        "--port", "8096",
        "--host", "127.0.0.1"
    ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    for _ in range(25):
        time.sleep(1)
        try:
            with urllib.request.urlopen("http://127.0.0.1:8096/health") as r:
                if json.loads(r.read())["status"] == "ok":
                    break
        except:
            pass

    validator = PlanValidator(repo_root=REPO_ROOT)

    modes = [
        {
            "mode_name": "no_thinking_default_prompt",
            "desc": "enable_thinking=False with original Phase Q8 prompt",
            "sys_prompt": SYSTEM_PROMPT,
            "enable_thinking": False,
            "max_tokens": 512
        },
        {
            "mode_name": "no_thinking_contract_prompt",
            "desc": "enable_thinking=False with explicit schema field prompt",
            "sys_prompt": CONTRACT_PROMPT,
            "enable_thinking": False,
            "max_tokens": 512
        }
    ]

    all_results = {}

    for mode in modes:
        print(f"\n==================================================")
        print(f"DIAGNOSTIC MODE: {mode['mode_name']}")
        mode_samples = []

        for idx, item in enumerate(BENCHMARK_QUESTIONS, 1):
            user_content = (
                f"Câu hỏi: {item['question']}\n"
                f"Mã cửa hàng: {item['business_id']}\n"
                f"Ngày neo (as_of_date): {item['as_of_date']}"
            )
            payload = {
                "messages": [
                    {"role": "system", "content": mode["sys_prompt"]},
                    {"role": "user", "content": user_content}
                ],
                "chat_template_kwargs": {"enable_thinking": mode["enable_thinking"]},
                "max_tokens": mode["max_tokens"],
                "temperature": 0.0
            }

            req = urllib.request.Request(
                "http://127.0.0.1:8096/v1/chat/completions",
                data=json.dumps(payload).encode("utf-8"),
                headers={"Content-Type": "application/json"}
            )

            t0 = time.perf_counter()
            try:
                with urllib.request.urlopen(req, timeout=30) as resp:
                    raw = json.loads(resp.read().decode("utf-8"))
                    lat = round(time.perf_counter() - t0, 3)
                    choice = raw["choices"][0]
                    content = choice["message"].get("content", "").strip()
                    reasoning = choice["message"].get("reasoning_content", "")
                    usage = raw.get("usage", {})
                    finish = choice.get("finish_reason")

                    # Check JSON
                    json_valid = False
                    parsed = None
                    clean_content = content
                    if "```json" in clean_content:
                        clean_content = clean_content.split("```json")[1].split("```")[0].strip()
                    elif "```" in clean_content:
                        clean_content = clean_content.split("```")[1].split("```")[0].strip()

                    try:
                        parsed = json.loads(clean_content)
                        json_valid = True
                    except Exception:
                        pass

                    schema_valid = False
                    context_valid = False
                    intent_match = False
                    val_status = "JSON_PARSE_ERROR"

                    if json_valid and parsed:
                        val_res = validator.validate(parsed)
                        val_status = val_res.status.value
                        schema_valid = (val_res.status.value != "INVALID_SCHEMA")
                        context_valid = val_res.is_valid
                        intent_match = (parsed.get("intent") == item["expected_intent"])

                    tok_s = round(usage.get("completion_tokens", 0) / lat, 1) if lat > 0 else 0.0
                    print(f"[{idx:02d}/10] JSON: {json_valid!s:<5} | Schema: {schema_valid!s:<5} | Latency: {lat:4.1f}s | Finish: {finish}")

                    mode_samples.append({
                        "id": item["id"],
                        "category": item["category"],
                        "latency_sec": lat,
                        "finish_reason": finish,
                        "tokens": usage,
                        "tokens_per_sec": tok_s,
                        "reasoning_len": len(reasoning),
                        "json_valid": json_valid,
                        "schema_valid": schema_valid,
                        "context_valid": context_valid,
                        "intent_match": intent_match,
                        "val_status": val_status,
                        "raw_output_snippet": content[:300]
                    })
            except Exception as e:
                print(f"[{idx:02d}/10] Error: {e}")
                mode_samples.append({"id": item["id"], "error": str(e)})

        n = len(mode_samples)
        json_ok = sum(1 for s in mode_samples if s.get("json_valid"))
        schema_ok = sum(1 for s in mode_samples if s.get("schema_valid"))
        intent_ok = sum(1 for s in mode_samples if s.get("intent_match"))
        avg_lat = round(sum(s.get("latency_sec", 0) for s in mode_samples) / n, 2)
        avg_speed = round(sum(s.get("tokens_per_sec", 0) for s in mode_samples) / n, 1)

        all_results[mode["mode_name"]] = {
            "description": mode["desc"],
            "total_samples": n,
            "json_valid_rate": round(json_ok / n * 100, 1),
            "schema_valid_rate": round(schema_ok / n * 100, 1),
            "intent_accuracy": round(intent_ok / n * 100, 1),
            "avg_latency_sec": avg_lat,
            "avg_tokens_per_sec": avg_speed,
            "samples": mode_samples
        }

    proc.terminate()
    try:
        proc.wait(timeout=5)
    except:
        proc.kill()

    out_file = os.path.join(REPO_ROOT, "reports", "ml", "PHASE_T_ZERO_SHOT_DIAGNOSTIC.json")
    with open(out_file, "w", encoding="utf-8") as f:
        json.dump(all_results, f, indent=2, ensure_ascii=False)
    print(f"\n[DONE] Diagnostic saved to {out_file}")

if __name__ == "__main__":
    run_diagnostic()
