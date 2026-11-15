"""Read-only, evidence-constrained Public-question inventory for V3.4."""
from __future__ import annotations

import csv
import json
import re
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
QUESTIONS = ROOT / "public_test" / "public_test" / "questions.jsonl"
BASELINE = ROOT / "submissions" / "v3_2" / "submission.jsonl"
OUTPUT = ROOT / "reports" / "v3_4" / "PUBLIC_QUESTION_MINING.csv"

def classify_metric(question: str) -> str:
    text = question.casefold()
    if "doanh thu" in text: return "revenue"
    if any(x in text for x in ("bao nhiêu đơn", "số đơn", "đơn hàng")): return "order_count"
    if any(x in text for x in ("số lượng", "bao nhiêu", "bán được")): return "quantity_or_count"
    if any(x in text for x in ("tồn kho", "tồn ")): return "inventory"
    if any(x in text for x in ("khách hàng", "công nợ")): return "customer_or_receivable"
    return "unclassified"

def classify_grain(metric: str) -> str:
    return {"revenue":"requires_store_contract", "order_count":"order_header", "quantity_or_count":"ambiguous_order_or_line", "inventory":"inventory_ledger", "customer_or_receivable":"customer_ledger"}.get(metric, "unknown")

def classify_time(question: str) -> str:
    text = question.casefold()
    if "quý" in text: return "quarter"
    if "tháng" in text: return "month"
    if "ngày" in text or "hôm nay" in text: return "day"
    if re.search(r"từ.+đến", text): return "range"
    return "unspecified"

def classify_filters(question: str) -> str:
    text = question.casefold()
    matches = [label for token, label in (("hoàn", "return"), ("hủy", "cancellation"), ("nhóm", "group"), ("sản phẩm", "product"), ("khách", "customer")) if token in text]
    return ";".join(matches) if matches else "none_detected"

def candidate_tables(metric: str) -> str:
    return {"revenue":"store-specific header/line tables; contract required", "order_count":"order header", "quantity_or_count":"order header or order line; source verification required", "inventory":"inventory movement/stock table", "customer_or_receivable":"customer/receivable ledger"}.get(metric, "unknown")

def read_baseline(path: Path) -> dict[str, str]:
    with path.open(encoding="utf-8") as handle:
        return {row["id"]: row.get("type", "unknown") for row in map(json.loads, handle)}

def priority(metric: str, state: str) -> str:
    if state != "abstain": return "existing_answer_review_only"
    if metric in {"revenue", "order_count"}: return "conditional_high_requires_verified_contract"
    if metric == "unclassified": return "do_not_promote"
    return "conditional_requires_source_evidence"

def main() -> None:
    baseline = read_baseline(BASELINE); rows = []
    with QUESTIONS.open(encoding="utf-8") as handle:
        for question in map(json.loads, handle):
            metric = classify_metric(question["question"]); state = baseline.get(question["id"], "missing_from_baseline")
            rows.append({"question_id":question["id"], "business_id":question["business_id"], "metric_cluster":metric, "aggregation_grain":classify_grain(metric), "time_grain":classify_time(question["question"]), "filters_detected":classify_filters(question["question"]), "candidate_source_tables":candidate_tables(metric), "v32_state":state, "priority":priority(metric, state), "evidence_status":"NOT_A_VERDICT: question text and baseline only"})
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    with OUTPUT.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0])); writer.writeheader(); writer.writerows(rows)
    print(json.dumps({"rows":len(rows), "metrics":Counter(r["metric_cluster"] for r in rows), "output":str(OUTPUT)}, ensure_ascii=False))

if __name__ == "__main__": main()
