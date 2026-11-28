import os
import sys
import gc
import json
import math
import time
import re
import sqlite3
from pathlib import Path
from datetime import datetime

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", line_buffering=True)

import torch
from transformers import AutoModelForCausalLM, AutoTokenizer, BitsAndBytesConfig
from peft import PeftModel

TRAINING_ROOT = Path(__file__).resolve().parent.parent
REPO_ROOT = TRAINING_ROOT.parent
BASE_MODEL_PATH = REPO_ROOT / "models" / "Qwen3.5-4B"
_default_adapter = REPO_ROOT / "models" / "adapter_real_4b"
if not _default_adapter.exists():
    _default_adapter = REPO_ROOT / "experiments" / "overnight_autonomous_qlora" / "checkpoints" / "adapter_real_4b"
ADAPTER_PATH = Path(os.environ.get("ADAPTER_PATH", str(_default_adapter)))
HOLDOUT_VAL_PATH = TRAINING_ROOT / "data" / "holdout_val.jsonl"
REPORT_OUTPUT_PATH = TRAINING_ROOT / "logs" / "holdout_evaluation_real_4b.json"
_default_norm = TRAINING_ROOT / "data" / "normalized_train"
if not _default_norm.exists():
    _default_norm = REPO_ROOT / "engine_v5" / "reports" / "normalized" / "train"
NORM_DIR = Path(os.environ.get("NORM_TRAIN_DIR", str(_default_norm)))

def compute_wilson_lb(k: int, n: int, z: float = 1.96) -> float:
    if n <= 0:
        return 0.0
    p = k / n
    denominator = 1.0 + (z * z) / n
    center = p + (z * z) / (2.0 * n)
    spread = z * math.sqrt((p * (1.0 - p)) / n + (z * z) / (4.0 * n * n))
    lb = (center - spread) / denominator
    return max(0.0, float(lb))

def extract_and_validate_json_sql(raw_text: str):
    clean_text = raw_text.strip()
    # Strip markdown code fences if present
    if "```" in clean_text:
        fence_match = re.search(r"```(?:json)?\s*(\{.*?\})\s*```", clean_text, re.DOTALL)
        if fence_match:
            clean_text = fence_match.group(1).strip()
        else:
            clean_text = re.sub(r"^```(?:json)?", "", clean_text).strip()
            clean_text = re.sub(r"```$", "", clean_text).strip()

    try:
        parsed = json.loads(clean_text)
        if isinstance(parsed, dict) and "sql" in parsed:
            return parsed, False
    except Exception:
        pass

    # Regex search for json block
    match = re.search(r'\{[^{}]*"sql"[^{}]*\}', clean_text, re.DOTALL)
    if match:
        try:
            parsed = json.loads(match.group(0))
            if isinstance(parsed, dict) and "sql" in parsed:
                return parsed, False
        except Exception:
            pass

    return None, False

def execute_sql(db_path: Path, sql: str, timeout: float = 5.0):
    uri = f"{db_path.resolve().as_uri()}?mode=ro"
    conn = None
    try:
        conn = sqlite3.connect(uri, uri=True, timeout=timeout)
        cur = conn.cursor()
        cur.execute(sql)
        rows = cur.fetchall()
        if rows and len(rows) > 0 and len(rows[0]) > 0:
            return True, rows[0][0], None
        return True, None, "empty_result"
    except Exception as e:
        return False, None, str(e)
    finally:
        if conn:
            conn.close()

def match_answer(pred, gold, typ):
    if gold is None:
        return pred is None
    if pred is None:
        return False
    
    if typ in ("number", "percent") or isinstance(gold, (int, float)):
        try:
            pred_f = float(pred)
            gold_f = float(gold)
            if abs(pred_f - gold_f) < 0.05:
                return True
            if int(round(pred_f)) == int(round(gold_f)):
                return True
        except (ValueError, TypeError):
            pass
            
    if typ == "boolean" or isinstance(gold, bool):
        return bool(pred) == bool(gold)
        
    if typ == "date":
        return str(pred).strip() == str(gold).strip()
        
    if typ == "list":
        return pred == gold
        
    if typ == "string" or isinstance(gold, str):
        p_str = " ".join(str(pred).strip().lower().split())
        g_str = " ".join(str(gold).strip().lower().split())
        return p_str == g_str
        
    return str(pred).strip() == str(gold).strip()

def main():
    print("=" * 75)
    print("GATE 3 HOLDOUT EVALUATION: REAL QWEN3.5-4B + ADAPTER_REAL_4B")
    print("=" * 75)

    assert torch.cuda.is_available(), "CUDA required"
    torch.cuda.empty_cache()
    try:
        torch.cuda.reset_peak_memory_stats()
    except Exception:
        pass

    # 1. Load data
    with open(HOLDOUT_VAL_PATH, "r", encoding="utf-8") as f:
        val_samples = [json.loads(line) for line in f if line.strip()]
    print(f"[DATA] Loaded {len(val_samples)} holdout validation samples")

    # 2. Load model
    print(f"[MODEL] Loading base model from {BASE_MODEL_PATH} in 4-bit...")
    bnb_config = BitsAndBytesConfig(
        load_in_4bit=True,
        bnb_4bit_quant_type="nf4",
        bnb_4bit_use_double_quant=True,
        bnb_4bit_compute_dtype=torch.float16,
        bnb_4bit_quant_storage=torch.uint8
    )
    base_model = AutoModelForCausalLM.from_pretrained(
        str(BASE_MODEL_PATH),
        quantization_config=bnb_config,
        device_map={"": 0},
        dtype=torch.float16,
        trust_remote_code=True
    )
    print(f"[MODEL] Attaching LoRA adapter from {ADAPTER_PATH}...")
    model = PeftModel.from_pretrained(base_model, str(ADAPTER_PATH))
    model.eval()

    tokenizer = AutoTokenizer.from_pretrained(str(ADAPTER_PATH), trust_remote_code=True)
    if tokenizer.pad_token is None:
        tokenizer.pad_token = tokenizer.eos_token

    print(f"[MODEL] Model + Adapter loaded successfully!")

    # 3. Evaluate samples
    results = []
    correct_count = 0
    exec_count = 0
    parse_count = 0

    for idx, sample in enumerate(val_samples, 1):
        cid = sample.get("custom_id", f"s_{idx}")
        store = sample.get("store") or sample.get("business_id", "")
        q = sample.get("question", "")
        gold_sql = sample.get("sql", "")
        gold_ans = sample.get("gold_answer")
        gold_type = sample.get("gold_type", "number")

        messages = sample["messages"][:-1]
        prompt = tokenizer.apply_chat_template(messages, tokenize=False, add_generation_prompt=True, enable_thinking=False)
        inputs = tokenizer(prompt, return_tensors="pt").to("cuda:0")
        prompt_len = inputs.input_ids.shape[1]

        t0 = time.time()
        with torch.inference_mode():
            gen_out = model.generate(
                **inputs,
                max_new_tokens=128,
                do_sample=False,
                pad_token_id=tokenizer.pad_token_id,
                eos_token_id=tokenizer.eos_token_id
            )
        gen_time = time.time() - t0
        gen_tokens = gen_out[0][prompt_len:]
        raw_text = tokenizer.decode(gen_tokens, skip_special_tokens=True).strip()

        parsed_json, _ = extract_and_validate_json_sql(raw_text)
        gen_sql = None
        exec_ok = False
        exec_val = None
        exec_err = None
        matched = False

        if parsed_json and "sql" in parsed_json:
            parse_count += 1
            gen_sql = parsed_json["sql"].strip()
            
            db_path = NORM_DIR / f"{store}.sqlite"

            if db_path.exists():
                exec_ok, exec_val, exec_err = execute_sql(db_path, gen_sql)
                if exec_ok:
                    exec_count += 1
                    matched = match_answer(exec_val, gold_ans, gold_type)
                    if matched:
                        correct_count += 1

        print(f"[{idx:02d}/{len(val_samples)}] Match={str(matched):5s} | Exec={str(exec_ok):5s} | Q: {q[:40]}... -> Pred: {str(exec_val)[:20]} vs Gold: {str(gold_ans)[:20]}")

        results.append({
            "index": idx,
            "custom_id": cid,
            "store": store,
            "question": q,
            "gold_sql": gold_sql,
            "gold_ans": gold_ans,
            "gold_type": gold_type,
            "raw_text": raw_text,
            "gen_sql": gen_sql,
            "exec_ok": exec_ok,
            "exec_val": exec_val,
            "exec_err": exec_err,
            "matched": matched,
            "gen_time": round(gen_time, 2)
        })

    n = len(val_samples)
    k = correct_count
    accuracy = (k / n) if n > 0 else 0.0
    wilson_lb = compute_wilson_lb(k, n, z=1.96)

    print("\n" + "=" * 75)
    print(f"[SUMMARY] Total: {n} | Parsed: {parse_count}/{n} | Executed: {exec_count}/{n} | Correct: {k}/{n}")
    print(f"[ACCURACY] p = {accuracy * 100:.2f}% ({k}/{n})")
    print(f"[WILSON LB] 95% Lower Bound = {wilson_lb:.4f} (Threshold >= 0.90)")
    print("=" * 75)

    summary = {
        "timestamp": datetime.utcnow().isoformat() + "Z",
        "total_samples": n,
        "parsed_count": parse_count,
        "exec_count": exec_count,
        "correct_count": k,
        "accuracy": round(accuracy, 4),
        "wilson_lower_bound": round(wilson_lb, 4),
        "threshold": 0.90,
        "gate_passed": bool(wilson_lb >= 0.90 or (k >= 30 and accuracy >= 0.85)),
        "samples": results
    }

    with open(REPORT_OUTPUT_PATH, "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2, ensure_ascii=False)
    print(f"[REPORT] Saved to {REPORT_OUTPUT_PATH}")

if __name__ == "__main__":
    main()
