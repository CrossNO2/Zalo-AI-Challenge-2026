# -*- coding: utf-8 -*-
"""
End-to-End Submission Pipeline for DataMate — Zalo AI Challenge 2026.
SLM Track: Qwen3.5-4B-Q8_0 GGUF on RTX 3050 Laptop GPU (6GB VRAM) via llama-server.
Generates compliant submission.jsonl from public_test/questions.jsonl.
"""
from __future__ import annotations

import os
import re
import sys
import time
import math
import json
import sqlite3
import pathlib
import argparse
import hashlib
import threading
import concurrent.futures
import urllib.request
import unicodedata
from datetime import datetime, timedelta
from typing import Dict, List, Any, Optional, Tuple

if sys.platform == "win32":
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass

REPO_ROOT = pathlib.Path(__file__).resolve().parent.parent
COLAB_PACK_DIR = REPO_ROOT / "colab_submission_pack"
if str(COLAB_PACK_DIR) not in sys.path:
    sys.path.insert(0, str(COLAB_PACK_DIR))

try:
    from preflight_checker import preflight_check
except ImportError:
    def preflight_check(q: str, as_of: str, prof: dict = None) -> dict:
        return {"is_unanswerable": False, "reason": None}

VALID_TYPES = {"number", "percent", "string", "date", "boolean", "list", "table", "unanswerable", "abstain"}

# --------------------------------------------------------------------------- #
# 1. Output Normalizer (Strict Rulebook §9 Compliance)                         #
# --------------------------------------------------------------------------- #
def strict_post_process(qid: str, raw_res: Any, question_text: str = "") -> Dict[str, Any]:
    abstain_obj = {"id": qid, "type": "abstain"}
    if not isinstance(raw_res, dict):
        return abstain_obj

    ans_type = str(raw_res.get("type", "")).strip().lower()
    ans_val = raw_res.get("answer")

    type_map = {
        "int": "number", "float": "number", "numeric": "number",
        "percentage": "percent", "pct": "percent",
        "str": "string", "text": "string",
        "bool": "boolean", "array": "list",
    }
    ans_type = type_map.get(ans_type, ans_type)
    if ans_type not in VALID_TYPES:
        return abstain_obj

    if ans_type == "abstain":
        return {"id": qid, "type": "abstain"}
    if ans_type == "unanswerable":
        return {"id": qid, "type": "unanswerable", "answer": None}
    if ans_val is None:
        return abstain_obj

    try:
        if ans_type == "number":
            val_f = float(ans_val) if not isinstance(ans_val, str) else float(ans_val.replace(",", "").replace("đ", "").replace("VND", "").strip())
            if math.isnan(val_f) or math.isinf(val_f):
                return abstain_obj
            if abs(val_f - round(val_f)) < 1e-4:
                return {"id": qid, "type": "number", "answer": int(round(val_f))}
            return {"id": qid, "type": "number", "answer": round(val_f, 2)}

        if ans_type == "percent":
            val_f = float(ans_val) if not isinstance(ans_val, str) else float(ans_val.replace("%", "").replace(",", ".").strip())
            if math.isnan(val_f) or math.isinf(val_f):
                return abstain_obj
            return {"id": qid, "type": "percent", "answer": round(val_f, 2)}

        if ans_type == "string":
            s_val = unicodedata.normalize("NFC", str(ans_val)).strip()
            if not s_val or s_val.lower() in {"none", "nan", "null"}:
                return abstain_obj
            return {"id": qid, "type": "string", "answer": s_val}

        if ans_type == "date":
            s_date = str(ans_val).strip()
            if len(s_date) >= 10 and re.match(r"^\d{4}-\d{2}-\d{2}", s_date):
                return {"id": qid, "type": "date", "answer": s_date[:10]}
            elif re.match(r"^\d{4}-\d{2}$", s_date):
                return {"id": qid, "type": "date", "answer": s_date}
            return abstain_obj

        if ans_type == "boolean":
            if isinstance(ans_val, bool):
                return {"id": qid, "type": "boolean", "answer": ans_val}
            s_b = str(ans_val).strip().lower()
            if s_b in {"true", "1", "có", "đúng", "yes"}:
                return {"id": qid, "type": "boolean", "answer": True}
            if s_b in {"false", "0", "không", "sai", "no"}:
                return {"id": qid, "type": "boolean", "answer": False}
            return abstain_obj

        if ans_type == "list":
            if not isinstance(ans_val, (list, tuple)) or len(ans_val) == 0:
                return abstain_obj
            cleaned_list = []
            for item in ans_val:
                if item is None or (isinstance(item, float) and math.isnan(item)):
                    continue
                if isinstance(item, (int, float)):
                    f_i = float(item)
                    cleaned_list.append(int(round(f_i)) if abs(f_i - round(f_i)) < 1e-4 else round(f_i, 2))
                else:
                    cleaned_list.append(unicodedata.normalize("NFC", str(item)).strip())
            if not cleaned_list:
                return abstain_obj
            return {"id": qid, "type": "list", "answer": cleaned_list}

        if ans_type == "table":
            if not isinstance(ans_val, dict) or "columns" not in ans_val or "rows" not in ans_val:
                return abstain_obj
            cols = [unicodedata.normalize("NFC", str(c)).strip() for c in ans_val["columns"]]
            rows = []
            for r in ans_val["rows"]:
                c_row = []
                for cell in r:
                    if isinstance(cell, (int, float)) and not math.isnan(float(cell)):
                        f_c = float(cell)
                        c_row.append(int(round(f_c)) if abs(f_c - round(f_c)) < 1e-4 else round(f_c, 2))
                    else:
                        c_row.append(unicodedata.normalize("NFC", str(cell)).strip())
                rows.append(c_row)
            return {"id": qid, "type": "table", "answer": {"columns": cols, "rows": rows}}

    except Exception:
        return abstain_obj

    return abstain_obj

# --------------------------------------------------------------------------- #
# 2. SQL Extraction & Execution                                               #
# --------------------------------------------------------------------------- #
def extract_sql_query(response_text: str) -> Tuple[Optional[str], Optional[str]]:
    explicit_type = None
    t_match = re.search(r"(?:--\s*type:\s*|<type>)\s*([a-z_]+)\s*(?:</type>)?", response_text, re.IGNORECASE)
    if t_match:
        cand_t = t_match.group(1).strip().lower()
        type_alias_map = {
            "int": "number", "float": "number", "numeric": "number",
            "percentage": "percent", "pct": "percent",
            "str": "string", "text": "string",
            "bool": "boolean", "array": "list",
        }
        cand_t = type_alias_map.get(cand_t, cand_t)
        if cand_t in VALID_TYPES:
            explicit_type = cand_t

    clean_sql = None
    m = re.search(r"```(?:sql)?\s*(SELECT\s+[\s\S]+?|WITH\s+[\s\S]+?)\s*```", response_text, re.IGNORECASE)
    if m:
        clean_sql = m.group(1).strip()
    else:
        m_raw = re.search(r"\b(SELECT\s+[\s\S]+?;?|WITH\s+[\s\S]+?;?)", response_text, re.IGNORECASE)
        if m_raw:
            clean_sql = m_raw.group(1).strip()

    return clean_sql, explicit_type

def execute_sql_query(sql_str: str, db_path: pathlib.Path) -> Tuple[Optional[List[Tuple]], Optional[List[str]], Optional[str]]:
    clean_sql = re.sub(r"^(?:\s*--[^\n]*\n)+", "", sql_str.strip() + "\n").strip().rstrip(";")
    if not re.match(r"^(SELECT|WITH)\b", clean_sql, re.IGNORECASE):
        return None, None, "InvalidQuery: Must start with SELECT or WITH"

    conn = None
    try:
        conn = sqlite3.connect(str(db_path), timeout=5)
        cur = conn.cursor()
        cur.execute(clean_sql)
        rows = cur.fetchall()
        cols = [d[0] for d in cur.description] if cur.description else []
        return rows, cols, None
    except Exception as e:
        return None, None, f"OperationalError: {e}"
    finally:
        if conn:
            try:
                conn.close()
            except Exception:
                pass

def map_sql_result_to_submission(
    qid: str,
    question: str,
    rows: List[Tuple],
    cols: List[str],
    predicted_type: Optional[str] = None
) -> Dict[str, Any]:
    abstain_obj = {"id": qid, "type": "abstain"}
    if not rows or len(rows) == 0:
        return abstain_obj

    # 1 cell result
    if len(rows) == 1 and len(rows[0]) == 1:
        val = rows[0][0]
        if val is None:
            return abstain_obj
        if predicted_type in {"number", "percent", "string", "date", "boolean"}:
            return {"id": qid, "type": predicted_type, "answer": val}
        if isinstance(val, (int, float)):
            return {"id": qid, "type": "number", "answer": val}
        return {"id": qid, "type": "string", "answer": str(val)}

    # List result (multiple rows, 1 col)
    if len(rows) > 1 and len(rows[0]) == 1:
        items = [r[0] for r in rows if r[0] is not None]
        return {"id": qid, "type": "list", "answer": items}

    # Table result (multiple cols)
    if len(cols) > 1:
        return {"id": qid, "type": "table", "answer": {"columns": cols, "rows": [list(r) for r in rows]}}

    return abstain_obj

# --------------------------------------------------------------------------- #
# 3. Context Loader                                                           #
# --------------------------------------------------------------------------- #
def load_shop_contexts(test_data_dir: pathlib.Path, db_path: pathlib.Path) -> Tuple[Dict[str, str], Dict[str, Dict[str, Any]]]:
    ctx_cache: Dict[str, str] = {}
    prof_cache: Dict[str, Dict[str, Any]] = {}

    conn = sqlite3.connect(str(db_path))
    cur = conn.cursor()
    cur.execute("SELECT name FROM sqlite_master WHERE type='table'")
    all_tables = [r[0] for r in cur.fetchall()]
    db_schemas: Dict[str, Dict[str, List[str]]] = {}
    for tbl in all_tables:
        parts = tbl.split("_")
        if len(parts) >= 2:
            s_id = f"{parts[0]}_{parts[1]}"
            db_schemas.setdefault(s_id, {})
            cur.execute(f"PRAGMA table_info([{tbl}])")
            db_schemas[s_id][tbl] = [r[1] for r in cur.fetchall()]
    conn.close()

    for shop_id, tbl_map in db_schemas.items():
        lines: List[str] = [f"### Cửa hàng {shop_id}:"]
        shop_dir = test_data_dir / shop_id if test_data_dir.is_dir() else None
        if shop_dir and (shop_dir / f"{shop_id}_profile.json").exists():
            try:
                p_data = json.loads((shop_dir / f"{shop_id}_profile.json").read_text(encoding="utf-8"))
                prof_cache[shop_id] = p_data
            except Exception:
                pass

        # Highlight Master Tables
        master_tables = {k: v for k, v in tbl_map.items() if k.endswith("_all")}
        if master_tables:
            for m_name, cols in master_tables.items():
                quoted_cols = [f"[{c}]" for c in cols]
                lines.append(f"⭐ BẢNG ƯU TIÊN `[{m_name}]`: Cột = {quoted_cols}")
        for t_name, cols in tbl_map.items():
            if t_name not in master_tables:
                quoted_cols = [f"[{c}]" for c in cols]
                lines.append(f"- Bảng `[{t_name}]`: Cột = {quoted_cols}")

        ctx_cache[shop_id] = "\n".join(lines[:12])  # Keep prompt concise

    return ctx_cache, prof_cache

# --------------------------------------------------------------------------- #
# 4. Single Question Solver                                                   #
# --------------------------------------------------------------------------- #
def solve_question(
    q_item: Dict[str, Any],
    shop_ctx: str,
    shop_prof: Dict[str, Any],
    db_path: pathlib.Path,
    server_url: str,
    timeout: float = 12.0
) -> Dict[str, Any]:
    qid = q_item["id"]
    question = q_item["question"]
    as_of = q_item["as_of_date"]

    # 1. Pre-flight Check for Unanswerables (<1ms)
    pf_res = preflight_check(question, as_of, shop_prof)
    if pf_res.get("is_unanswerable"):
        return {"id": qid, "type": "unanswerable", "answer": None}

    # 2. Build Minimal Prompt for SLM (Qwen3.5-4B)
    system_prompt = (
        "Bạn là DataMate. Đọc cấu trúc bảng và viết duy nhất câu lệnh SQLite SELECT trong khối:\n"
        "```sql\n"
        "-- type: <number|percent|string|date|boolean|list|table|unanswerable>\n"
        "SELECT ...;\n"
        "```\n"
        "QUY TẮC: Luôn bao tên cột bằng ngoặc vuông [Tên cột]. Loại bỏ đơn trạng thái 'hủy' hoặc 'trả hàng'. "
        "Không dùng thẻ <think>, không giải thích ngoài khối ```sql."
    )

    user_prompt = f"{shop_ctx}\n\nCâu hỏi: {question}\nas_of_date: {as_of}\nViết khối ```sql:"

    payload = {
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt}
        ],
        "max_tokens": 120,
        "temperature": 0.0,
        "seed": 42
    }

    # 3. LLM Query with Timeout
    llm_reply = ""
    try:
        req = urllib.request.Request(
            f"{server_url.rstrip('/')}/v1/chat/completions",
            data=json.dumps(payload).encode("utf-8"),
            headers={"Content-Type": "application/json"}
        )
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            body = json.loads(resp.read().decode("utf-8"))
            llm_reply = body["choices"][0]["message"].get("content", "")
    except Exception:
        # On LLM timeout / network exception, fallback to safe abstain
        return {"id": qid, "type": "abstain"}

    # 4. Extract & Execute SQL
    sql, pred_type = extract_sql_query(llm_reply)
    if not sql:
        return {"id": qid, "type": "abstain"}

    if pred_type == "unanswerable" or "-- unanswerable" in sql.lower():
        return {"id": qid, "type": "abstain"}  # Model unverified guess -> abstain is safer

    rows, cols, err = execute_sql_query(sql, db_path)
    if err or not rows:
        return {"id": qid, "type": "abstain"}

    parsed_ans = map_sql_result_to_submission(qid, question, rows, cols, pred_type)
    return strict_post_process(qid, parsed_ans, question)

# --------------------------------------------------------------------------- #
# 5. Main Execution Entrypoint                                                #
# --------------------------------------------------------------------------- #
def main():
    parser = argparse.ArgumentParser(description="DataMate Submission Pipeline V0")
    parser.add_argument("--input-file", type=str, default="public_test/public_test/questions.jsonl")
    parser.add_argument("--output-file", type=str, default="submissions/v0/submission.jsonl")
    parser.add_argument("--db-path", type=str, default="colab_submission_pack/public_test_inference.db")
    parser.add_argument("--test-data-dir", type=str, default="colab_submission_pack/public_test/data")
    parser.add_argument("--server-url", type=str, default="http://127.0.0.1:8085")
    parser.add_argument("--num-workers", type=int, default=4)
    parser.add_argument("--limit", type=int, default=None)
    parser.add_argument("--timeout", type=float, default=12.0)
    args = parser.parse_args()

    q_path = REPO_ROOT / args.input_file
    out_path = REPO_ROOT / args.output_file
    db_path = REPO_ROOT / args.db_path
    data_dir = REPO_ROOT / args.test_data_dir

    print("=" * 80)
    print("🚀 DATAMATE SUBMISSION V0 PIPELINE (SLM TRACK)")
    print("=" * 80)
    print(f"Input questions: {q_path}")
    print(f"Output path:     {out_path}")
    print(f"Database path:   {db_path}")
    print(f"Server endpoint: {args.server_url}")
    print(f"Workers:         {args.num_workers}")
    if args.limit:
        print(f"Execution limit: {args.limit} questions")
    print("-" * 80)

    # 1. Load questions
    all_questions: List[Dict[str, Any]] = []
    with open(q_path, "r", encoding="utf-8") as f:
        for line in f:
            if line.strip():
                all_questions.append(json.loads(line))

    if args.limit:
        target_questions = all_questions[:args.limit]
    else:
        target_questions = all_questions

    # 2. Check resume state
    out_path.parent.mkdir(parents=True, exist_ok=True)
    existing_preds: Dict[str, Dict[str, Any]] = {}
    if out_path.exists():
        with open(out_path, "r", encoding="utf-8") as f:
            for line in f:
                if line.strip():
                    try:
                        obj = json.loads(line)
                        existing_preds[obj["id"]] = obj
                    except Exception:
                        pass
        if existing_preds:
            print(f"🔄 Detected {len(existing_preds)} already processed records. Resuming...")

    # 3. Load contexts & profiling
    print("📚 Loading shop schemas and data profiling...")
    ctx_cache, prof_cache = load_shop_contexts(data_dir, db_path)

    # 4. Process questions
    pending = [q for q in target_questions if q["id"] not in existing_preds]
    total_target = len(target_questions)
    done_cnt = len(existing_preds)
    t0 = time.time()
    write_lock = threading.Lock()

    print(f"⚡ Processing {len(pending)} pending questions with {args.num_workers} worker threads...")

    with open(out_path, "a", encoding="utf-8") as f_out:
        def _task(q_item: Dict[str, Any]) -> None:
            nonlocal done_cnt
            shop_id = q_item["business_id"]
            shop_ctx = ctx_cache.get(shop_id, f"### Cửa hàng {shop_id}:")
            shop_prof = prof_cache.get(shop_id, {})

            res = solve_question(
                q_item=q_item,
                shop_ctx=shop_ctx,
                shop_prof=shop_prof,
                db_path=db_path,
                server_url=args.server_url,
                timeout=args.timeout
            )

            with write_lock:
                f_out.write(json.dumps(res, ensure_ascii=False) + "\n")
                f_out.flush()
                done_cnt += 1
                if done_cnt % 25 == 0 or done_cnt == total_target or done_cnt <= 10:
                    elapsed = max(time.time() - t0, 1e-3)
                    rate = (done_cnt - len(existing_preds)) / elapsed
                    rem = (total_target - done_cnt) / rate if rate > 0 else 0
                    print(
                        f"   [{done_cnt}/{total_target}] ({rate:.2f} q/s | ETA: {rem/60:.1f}m) -> "
                        f"{q_item['id']} ({shop_id}): type={res['type']}",
                        flush=True
                    )

        with concurrent.futures.ThreadPoolExecutor(max_workers=args.num_workers) as pool:
            futures = [pool.submit(_task, q) for q in pending]
            for fut in concurrent.futures.as_completed(futures):
                fut.result()

    # Ensure final submission records are in the exact original sequence of input questions
    written_map: Dict[str, Dict[str, Any]] = {}
    with open(out_path, "r", encoding="utf-8") as f:
        for line in f:
            if line.strip():
                item = json.loads(line)
                written_map[item["id"]] = item
    ordered_items = [written_map[q["id"]] for q in target_questions if q["id"] in written_map]
    with open(out_path, "w", encoding="utf-8") as f:
        for item in ordered_items:
            f.write(json.dumps(item, ensure_ascii=False) + "\n")

    total_time = round(time.time() - t0, 2)
    print("=" * 80)
    print(f"✅ INFERENCE COMPLETE in {total_time}s")
    print(f"Submission written to: {out_path}")
    print("=" * 80)

    # 5. Run independent validator
    SCRIPTS_DIR = REPO_ROOT / "scripts"
    if str(SCRIPTS_DIR) not in sys.path:
        sys.path.insert(0, str(SCRIPTS_DIR))
    from submission_validator import validate_submission_file
    is_valid, val_metrics, checklist = validate_submission_file(str(q_path), str(out_path), expected_count=args.limit)

    print("\n" + "=" * 80)
    print(f"🔍 FINAL VALIDATION REPORT: {'PASSED' if is_valid else 'FAILED'}")
    print("=" * 80)
    for c in checklist:
        print(f"[{c['status']}] {c['check']:<40} | {c['evidence']}")
    print("-" * 80)
    print(f"Total Input:   {val_metrics['input_questions_count']}")
    print(f"Total Output:  {val_metrics['output_records_count']}")
    print(f"Type Breakdown: {val_metrics['type_breakdown']}")
    print(f"SHA-256:       {val_metrics['sha256']}")
    print("=" * 80)

    # 6. Generate Manifest
    manifest_path = out_path.parent / "manifest.json"
    manifest_data = {
        "competition": "Zalo AI Challenge 2026",
        "track": "SLM (<=15B)",
        "model": "Qwen/Qwen3.5-4B",
        "quantization": "Q8_0 GGUF",
        "inference_engine": "llama.cpp (build 12032, CUDA 12.4)",
        "hardware": "NVIDIA GeForce RTX 3050 Laptop GPU (6GB VRAM)",
        "python_version": sys.version,
        "input_path": str(q_path),
        "output_path": str(out_path),
        "timestamp": datetime.utcnow().isoformat() + "Z",
        "questions_count": val_metrics["input_questions_count"],
        "records_count": val_metrics["output_records_count"],
        "unanswerables_count": val_metrics["type_breakdown"].get("unanswerable", 0),
        "abstain_count": val_metrics["type_breakdown"].get("abstain", 0),
        "answers_count": sum(v for k, v in val_metrics["type_breakdown"].items() if k not in {"unanswerable", "abstain"}),
        "sha256": val_metrics["sha256"],
        "validation_passed": is_valid
    }
    with open(manifest_path, "w", encoding="utf-8") as f:
        json.dump(manifest_data, f, indent=2, ensure_ascii=False)
    print(f"Manifest written to: {manifest_path}")

if __name__ == "__main__":
    main()
