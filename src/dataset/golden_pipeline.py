import os
import sys
import json
import re
import calendar
from datetime import datetime, timedelta
from typing import Dict, Any, List, Optional, Tuple
from collections import Counter

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SRC_DIR = os.path.join(REPO_ROOT, "src")
if SRC_DIR not in sys.path:
    sys.path.insert(0, SRC_DIR)

from validator import PlanValidator, ValidationStatus

class GoldenDatasetPipeline:
    """
    Deterministic Golden Dataset Pipeline for DataMate.
    Transforms official Vietnamese business questions into verified StructuredQueryPlan_v1
    samples with 10-step quality validation gates and complete lineage tracking.
    """

    def __init__(self, repo_root: Optional[str] = None):
        self.repo_root = repo_root or REPO_ROOT
        self.validator = PlanValidator(repo_root=self.repo_root)
        self.questions_file = os.path.join(self.repo_root, "train", "train", "questions.jsonl")
        self.answers_file = os.path.join(self.repo_root, "train", "train", "answers.jsonl")
        self.output_dir = os.path.join(self.repo_root, "data", "ml")
        os.makedirs(self.output_dir, exist_ok=True)

    def load_sources(self) -> Tuple[List[Dict[str, Any]], Dict[str, Dict[str, Any]]]:
        with open(self.questions_file, "r", encoding="utf-8") as f:
            questions = [json.loads(line) for line in f]
        answers = {}
        with open(self.answers_file, "r", encoding="utf-8") as f:
            for line in f:
                item = json.loads(line)
                answers[item["id"]] = item
        return questions, answers

    def extract_plan(self, q: Dict[str, Any], ans: Dict[str, Any]) -> Optional[Tuple[Dict[str, Any], str, List[str]]]:
        """
        Attempts to deterministically extract a StructuredQueryPlan_v1 from question & answer.
        Returns (plan, label_source, evidence_refs) or None if pattern is not 100% deterministic.
        """
        qid = q["id"]
        biz = q["business_id"]
        as_of = q["as_of_date"]
        text = q["question"].strip()
        text_lower = text.lower()
        ans_type = ans.get("type")
        as_of_dt = datetime.strptime(as_of, "%Y-%m-%d")

        # 1. UNANSWERABLE Intent (Grounded in official ground truth type)
        if ans_type == "unanswerable":
            reason = "MISSING_REQUIRED_ATTRIBUTE"
            if "địa chỉ" in text_lower or "khách" in text_lower or "sđt" in text_lower or "điện thoại" in text_lower:
                reason = "MISSING_REQUIRED_ATTRIBUTE"
            elif "ngày mai" in text_lower or "dự báo" in text_lower or "tương lai" in text_lower:
                reason = "FUTURE_DATE_BEYOND_DATA"
            else:
                reason = "OUT_OF_BUSINESS_SCOPE"

            plan = {
                "schema_version": "v1.0",
                "question_id": qid,
                "business_id": biz,
                "as_of_date": as_of,
                "target_type": "unanswerable",
                "intent": "UNANSWERABLE",
                "metric": None,
                "aggregation": None,
                "dimension": None,
                "time_window": {
                    "type": "NONE",
                    "start_date": None,
                    "end_date": None,
                    "year": None,
                    "month": None,
                    "quarter": None,
                    "relative_days": None,
                    "calendar_ref": None
                },
                "comparison": None,
                "filters": [],
                "ranking": None,
                "detail_attribute": None,
                "unanswerable_context": {
                    "reason_category": reason,
                    "detail": "Verified unanswerable question per official ground truth."
                },
                "clarification_state": "NONE",
                "plan_metadata": None
            }
            return plan, "RULEBOOK_DERIVED", ["Rulebook Section 7 (L130-137)", "Rulebook Section 9 (Line 150)"]

        # 2. METRIC_AGGREGATE: Cancellation rate in month M/YYYY
        if ("tỉ lệ" in text_lower or "ti le" in text_lower) and ("huỷ" in text_lower or "huy" in text_lower) and ans_type == "percent":
            m_match = re.search(r'th[aá]ng\s*(\d{1,2})[\s/]+(\d{4})', text_lower)
            if m_match:
                month, year = int(m_match.group(1)), int(m_match.group(2))
                last_day = calendar.monthrange(year, month)[1]
                start_str, end_str = f"{year:04d}-{month:02d}-01", f"{year:04d}-{month:02d}-{last_day:02d}"
                if end_str <= as_of:
                    plan = {
                        "schema_version": "v1.0",
                        "question_id": qid,
                        "business_id": biz,
                        "as_of_date": as_of,
                        "target_type": "percent",
                        "intent": "METRIC_AGGREGATE",
                        "metric": "cancellation_rate",
                        "aggregation": "AVG",
                        "dimension": None,
                        "time_window": {
                            "type": "MONTH",
                            "start_date": start_str,
                            "end_date": end_str,
                            "year": year,
                            "month": month,
                            "quarter": (month - 1) // 3 + 1,
                            "relative_days": None,
                            "calendar_ref": None
                        },
                        "comparison": None,
                        "filters": [],
                        "ranking": None,
                        "detail_attribute": None,
                        "unanswerable_context": None,
                        "clarification_state": "NONE",
                        "plan_metadata": None
                    }
                    return plan, "RULEBOOK_DERIVED", ["Rulebook Line 19", "Rulebook Line 32"]

        # 3. METRIC_AGGREGATE: Revenue Today
        if ("doanh thu" in text_lower or "dthu" in text_lower) and ("hôm nay" in text_lower or "hom nay" in text_lower) and ans_type == "number" and not any(k in text_lower for k in ["so sánh", "tăng", "trưởng", "so voi"]):
            plan = {
                "schema_version": "v1.0",
                "question_id": qid,
                "business_id": biz,
                "as_of_date": as_of,
                "target_type": "number",
                "intent": "METRIC_AGGREGATE",
                "metric": "gross_revenue",
                "aggregation": "SUM",
                "dimension": None,
                "time_window": {
                    "type": "TODAY",
                    "start_date": as_of,
                    "end_date": as_of,
                    "year": as_of_dt.year,
                    "month": as_of_dt.month,
                    "quarter": (as_of_dt.month - 1) // 3 + 1,
                    "relative_days": None,
                    "calendar_ref": None
                },
                "comparison": None,
                "filters": [],
                "ranking": None,
                "detail_attribute": None,
                "unanswerable_context": None,
                "clarification_state": "NONE",
                "plan_metadata": None
            }
            return plan, "RULEBOOK_DERIVED", ["Rulebook Line 10, 15", "Rulebook Line 26"]

        # 4. METRIC_AGGREGATE: Revenue Yesterday
        if ("doanh thu" in text_lower or "dthu" in text_lower) and ("hôm qua" in text_lower or "hom qua" in text_lower) and ans_type == "number" and not any(k in text_lower for k in ["so sánh", "tăng", "trưởng", "so voi"]):
            yest = as_of_dt - timedelta(days=1)
            yest_str = yest.strftime("%Y-%m-%d")
            plan = {
                "schema_version": "v1.0",
                "question_id": qid,
                "business_id": biz,
                "as_of_date": as_of,
                "target_type": "number",
                "intent": "METRIC_AGGREGATE",
                "metric": "gross_revenue",
                "aggregation": "SUM",
                "dimension": None,
                "time_window": {
                    "type": "YESTERDAY",
                    "start_date": yest_str,
                    "end_date": yest_str,
                    "year": yest.year,
                    "month": yest.month,
                    "quarter": (yest.month - 1) // 3 + 1,
                    "relative_days": None,
                    "calendar_ref": None
                },
                "comparison": None,
                "filters": [],
                "ranking": None,
                "detail_attribute": None,
                "unanswerable_context": None,
                "clarification_state": "NONE",
                "plan_metadata": None
            }
            return plan, "RULEBOOK_DERIVED", ["Rulebook Line 10, 15", "Rulebook Line 26"]

        # 5. METRIC_AGGREGATE: Completed Month Revenue
        if ("doanh thu" in text_lower or "dthu" in text_lower) and ans_type == "number" and not any(k in text_lower for k in ["so sánh", "tăng", "trưởng", "hôm nay", "hôm qua", "bán chạy", "cao nhất", "trung bình", "bình quân"]):
            m_match = re.search(r'th[aá]ng\s*(\d{1,2})[\s/]+(\d{4})', text_lower)
            if m_match:
                month, year = int(m_match.group(1)), int(m_match.group(2))
                last_day = calendar.monthrange(year, month)[1]
                start_str, end_str = f"{year:04d}-{month:02d}-01", f"{year:04d}-{month:02d}-{last_day:02d}"
                if end_str <= as_of:
                    plan = {
                        "schema_version": "v1.0",
                        "question_id": qid,
                        "business_id": biz,
                        "as_of_date": as_of,
                        "target_type": "number",
                        "intent": "METRIC_AGGREGATE",
                        "metric": "gross_revenue",
                        "aggregation": "SUM",
                        "dimension": None,
                        "time_window": {
                            "type": "MONTH",
                            "start_date": start_str,
                            "end_date": end_str,
                            "year": year,
                            "month": month,
                            "quarter": (month - 1) // 3 + 1,
                            "relative_days": None,
                            "calendar_ref": None
                        },
                        "comparison": None,
                        "filters": [],
                        "ranking": None,
                        "detail_attribute": None,
                        "unanswerable_context": None,
                        "clarification_state": "NONE",
                        "plan_metadata": None
                    }
                    return plan, "RULEBOOK_DERIVED", ["Rulebook Line 10, 15", "Rulebook Line 32"]

        # 6. METRIC_AGGREGATE: Order Count
        if ("bao nhiêu đơn" in text_lower or "bnhiu don" in text_lower or "số đơn" in text_lower) and ans_type == "number" and not any(k in text_lower for k in ["khách", "hủy", "huỷ"]):
            m_match = re.search(r'th[aá]ng\s*(\d{1,2})[\s/]+(\d{4})', text_lower)
            if m_match:
                month, year = int(m_match.group(1)), int(m_match.group(2))
                last_day = calendar.monthrange(year, month)[1]
                start_str, end_str = f"{year:04d}-{month:02d}-01", f"{year:04d}-{month:02d}-{last_day:02d}"
                if end_str <= as_of:
                    plan = {
                        "schema_version": "v1.0",
                        "question_id": qid,
                        "business_id": biz,
                        "as_of_date": as_of,
                        "target_type": "number",
                        "intent": "METRIC_AGGREGATE",
                        "metric": "order_count",
                        "aggregation": "COUNT",
                        "dimension": None,
                        "time_window": {
                            "type": "MONTH",
                            "start_date": start_str,
                            "end_date": end_str,
                            "year": year,
                            "month": month,
                            "quarter": (month - 1) // 3 + 1,
                            "relative_days": None,
                            "calendar_ref": None
                        },
                        "comparison": None,
                        "filters": [],
                        "ranking": None,
                        "detail_attribute": None,
                        "unanswerable_context": None,
                        "clarification_state": "NONE",
                        "plan_metadata": None
                    }
                    return plan, "RULEBOOK_DERIVED", ["Rulebook Line 14", "Rulebook Line 32"]

        # 7. GROUP_BY_RANKING: Top 1 Best Selling Product (target_type: string)
        if ("bán chạy nhất" in text_lower or "chay nhat" in text_lower or "bán nhiều nhất" in text_lower) and ans_type == "string" and "top" not in text_lower:
            m_match = re.search(r'th[aá]ng\s*(\d{1,2})[\s/]+(\d{4})', text_lower)
            if m_match:
                month, year = int(m_match.group(1)), int(m_match.group(2))
                last_day = calendar.monthrange(year, month)[1]
                start_str, end_str = f"{year:04d}-{month:02d}-01", f"{year:04d}-{month:02d}-{last_day:02d}"
                if end_str <= as_of:
                    plan = {
                        "schema_version": "v1.0",
                        "question_id": qid,
                        "business_id": biz,
                        "as_of_date": as_of,
                        "target_type": "string",
                        "intent": "GROUP_BY_RANKING",
                        "metric": "quantity_sold",
                        "aggregation": "SUM",
                        "dimension": "product",
                        "time_window": {
                            "type": "MONTH",
                            "start_date": start_str,
                            "end_date": end_str,
                            "year": year,
                            "month": month,
                            "quarter": (month - 1) // 3 + 1,
                            "relative_days": None,
                            "calendar_ref": None
                        },
                        "comparison": None,
                        "filters": [],
                        "ranking": {
                            "criteria": [
                                {"field": "METRIC", "direction": "DESC"},
                                {"field": "CODE", "direction": "ASC"},
                                {"field": "NAME", "direction": "ASC"}
                            ],
                            "limit": 1
                        },
                        "detail_attribute": None,
                        "unanswerable_context": None,
                        "clarification_state": "NONE",
                        "plan_metadata": None
                    }
                    return plan, "RULEBOOK_DERIVED", ["Rulebook Line 43, 45", "Rulebook Line 169, 170"]

        # 8. GROUP_BY_RANKING: Top K Products (target_type: list)
        top_k_match = re.search(r'(?:top\s*(\d+)|(\d+)\s*(?:mặt hàng|sản phẩm|sp|món)\s*bán\s*(?:chạy|nhiều)\s*nhất)', text_lower)
        if top_k_match and ans_type == "list":
            k_val = int(top_k_match.group(1) or top_k_match.group(2))
            m_match = re.search(r'th[aá]ng\s*(\d{1,2})[\s/]+(\d{4})', text_lower)
            if m_match:
                month, year = int(m_match.group(1)), int(m_match.group(2))
                last_day = calendar.monthrange(year, month)[1]
                start_str, end_str = f"{year:04d}-{month:02d}-01", f"{year:04d}-{month:02d}-{last_day:02d}"
                if end_str <= as_of:
                    plan = {
                        "schema_version": "v1.0",
                        "question_id": qid,
                        "business_id": biz,
                        "as_of_date": as_of,
                        "target_type": "list",
                        "intent": "GROUP_BY_RANKING",
                        "metric": "quantity_sold",
                        "aggregation": "SUM",
                        "dimension": "product",
                        "time_window": {
                            "type": "MONTH",
                            "start_date": start_str,
                            "end_date": end_str,
                            "year": year,
                            "month": month,
                            "quarter": (month - 1) // 3 + 1,
                            "relative_days": None,
                            "calendar_ref": None
                        },
                        "comparison": None,
                        "filters": [],
                        "ranking": {
                            "criteria": [
                                {"field": "METRIC", "direction": "DESC"},
                                {"field": "CODE", "direction": "ASC"},
                                {"field": "NAME", "direction": "ASC"}
                            ],
                            "limit": k_val
                        },
                        "detail_attribute": None,
                        "unanswerable_context": None,
                        "clarification_state": "NONE",
                        "plan_metadata": None
                    }
                    return plan, "RULEBOOK_DERIVED", ["Rulebook Line 45", "Rulebook Line 161, 169"]

        # 9. PERIOD_COMPARISON: Monthly Growth Rate (%)
        if ("tăng trưởng" in text_lower or "tăng hay giảm" in text_lower or "so với cùng kỳ tháng trước" in text_lower) and ans_type == "percent" and ("doanh thu" in text_lower or "dthu" in text_lower):
            if "tháng này" in text_lower:
                m_curr = as_of_dt.month
                y_curr = as_of_dt.year
                start_str = f"{y_curr:04d}-{m_curr:02d}-01"
                plan = {
                    "schema_version": "v1.0",
                    "question_id": qid,
                    "business_id": biz,
                    "as_of_date": as_of,
                    "target_type": "percent",
                    "intent": "PERIOD_COMPARISON",
                    "metric": "gross_revenue",
                    "aggregation": "SUM",
                    "dimension": None,
                    "time_window": {
                        "type": "MONTH",
                        "start_date": start_str,
                        "end_date": as_of,
                        "year": y_curr,
                        "month": m_curr,
                        "quarter": (m_curr - 1) // 3 + 1,
                        "relative_days": None,
                        "calendar_ref": None
                    },
                    "comparison": {
                        "type": "PERCENT_GROWTH",
                        "baseline_period": "SAME_DAYS_PREVIOUS_MONTH",
                        "current_period_override": None
                    },
                    "filters": [],
                    "ranking": None,
                    "detail_attribute": None,
                    "unanswerable_context": None,
                    "clarification_state": "NONE",
                    "plan_metadata": None
                }
                return plan, "RULEBOOK_DERIVED", ["Rulebook Line 20", "Rulebook Line 33"]

        # 10. CUMULATIVE_STATUS: Receivables Balance
        if ("còn nợ" in text_lower or "công nợ" in text_lower or "nợ bao nhiêu" in text_lower) and ans_type == "number" and "đến hết ngày" in text_lower:
            d_match = re.search(r'đến hết ngày\s*(\d{1,2})[/](\d{1,2})[/](\d{4})', text_lower)
            if d_match:
                d_day, d_m, d_y = int(d_match.group(1)), int(d_match.group(2)), int(d_match.group(3))
                end_cutoff = f"{d_y:04d}-{d_m:02d}-{d_day:02d}"
                if end_cutoff <= as_of:
                    plan = {
                        "schema_version": "v1.0",
                        "question_id": qid,
                        "business_id": biz,
                        "as_of_date": as_of,
                        "target_type": "number",
                        "intent": "CUMULATIVE_STATUS",
                        "metric": "receivables_balance",
                        "aggregation": "SUM",
                        "dimension": "customer",
                        "time_window": {
                            "type": "CUMULATIVE_AS_OF",
                            "start_date": None,
                            "end_date": end_cutoff,
                            "year": d_y,
                            "month": d_m,
                            "quarter": (d_m - 1) // 3 + 1,
                            "relative_days": None,
                            "calendar_ref": None
                        },
                        "comparison": None,
                        "filters": [],
                        "ranking": None,
                        "detail_attribute": None,
                        "unanswerable_context": None,
                        "clarification_state": "NONE",
                        "plan_metadata": None
                    }
                    return plan, "RULEBOOK_DERIVED", ["Rulebook Line 27", "Rulebook Line 60, 63"]

        # 11. DETAIL_LOOKUP: Order Status
        if "trạng thái" in text_lower and ("đơn" in text_lower or "hóa đơn" in text_lower) and ans_type == "string":
            ord_match = re.search(r'(?:đơn|hóa đơn|mã đơn)\s*(?:hàng\s*)?([A-Za-z0-9_-]+)', text)
            if ord_match:
                ord_id = ord_match.group(1)
                plan = {
                    "schema_version": "v1.0",
                    "question_id": qid,
                    "business_id": biz,
                    "as_of_date": as_of,
                    "target_type": "string",
                    "intent": "DETAIL_LOOKUP",
                    "metric": None,
                    "aggregation": None,
                    "dimension": "order",
                    "time_window": {
                        "type": "NONE",
                        "start_date": None,
                        "end_date": None,
                        "year": None,
                        "month": None,
                        "quarter": None,
                        "relative_days": None,
                        "calendar_ref": None
                    },
                    "comparison": None,
                    "filters": [
                        {"field": "order_id", "operator": "EQUALS", "value": ord_id}
                    ],
                    "ranking": None,
                    "detail_attribute": "order_status",
                    "unanswerable_context": None,
                    "clarification_state": "NONE",
                    "plan_metadata": None
                }
                return plan, "RULEBOOK_DERIVED", ["Rulebook Line 10, 13", "Rulebook Line 144"]

        return None

    def run(self) -> Dict[str, Any]:
        questions, answers = self.load_sources()
        approved_samples = []
        rejected_count = 0
        unresolved_count = 0

        for q in questions:
            qid = q["id"]
            ans = answers.get(qid, {})
            extracted = self.extract_plan(q, ans)
            if not extracted:
                unresolved_count += 1
                continue

            plan, label_source, evidence_refs = extracted
            val_res = self.validator.validate(plan)

            if val_res.is_valid:
                approved_samples.append({
                    "sample_id": f"s_{qid}",
                    "source_question_id": qid,
                    "business_id": q["business_id"],
                    "as_of_date": q["as_of_date"],
                    "question": q["question"],
                    "target_plan": plan,
                    "intent": plan["intent"],
                    "target_type": plan["target_type"],
                    "label_source": label_source,
                    "evidence_refs": evidence_refs,
                    "review_status": "approved",
                    "validation_status": val_res.status.value
                })
            else:
                rejected_count += 1

        # Write approved samples to data/ml/golden_dataset_approved.jsonl
        out_approved = os.path.join(self.output_dir, "golden_dataset_approved.jsonl")
        with open(out_approved, "w", encoding="utf-8") as f:
            for s in approved_samples:
                f.write(json.dumps(s, ensure_ascii=False) + "\n")

        stats = {
            "total_questions": len(questions),
            "approved_samples": len(approved_samples),
            "rejected_samples": rejected_count,
            "unresolved_samples": unresolved_count,
            "intents": dict(Counter(s["intent"] for s in approved_samples)),
            "target_types": dict(Counter(s["target_type"] for s in approved_samples)),
            "businesses": dict(Counter(s["business_id"] for s in approved_samples)),
            "label_sources": dict(Counter(s["label_source"] for s in approved_samples))
        }

        return stats

if __name__ == "__main__":
    pipeline = GoldenDatasetPipeline()
    stats = pipeline.run()
    print("Golden Dataset Pipeline run completed!")
    print(json.dumps(stats, indent=2, ensure_ascii=False))
