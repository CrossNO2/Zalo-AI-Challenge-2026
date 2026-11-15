import os
import json
from datetime import datetime, timedelta
from typing import Dict, Any, List, Optional, Set
import calendar

class Tier2ContextValidator:
    """
    Tier 2 Validator: Enforces deterministic semantic and context invariants
    that cannot be evaluated by static JSON Schema syntax:
      1. Temporal Chronology & Anchor Date Alignment (as_of_date).
      2. Business Profile & Metric Capability Verification.
      3. Controlled Field Verification.
      4. Clarification vs Unanswerable Semantic Boundaries.
    """

    CONTROLLED_FIELDS: Set[str] = {
        "order_id", "order_date", "order_status", "payment_method", "note",
        "product_id", "product_name", "category", "unit",
        "customer_id", "customer_name", "customer_group", "customer_phone",
        "staff_id", "staff_name", "supplier_name", "expiry_date",
        "prescription_required", "delivery_date", "channel"
    }

    # Store capability registry for known businesses (based on table profiling)
    NO_DEBT_STORES: Set[str] = {"dev_001", "dev_002", "dev_003", "biz_101", "biz_102", "biz_103", "biz_104"}
    NO_INVENTORY_STORES: Set[str] = {"dev_002", "biz_101"}

    def __init__(self, repo_root: Optional[str] = None):
        if repo_root is None:
            self.repo_root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
        else:
            self.repo_root = repo_root
        
        self.calendar_path = os.path.join(self.repo_root, "data", "public_test", "calendar.csv")

    def _parse_date(self, d_str: Optional[str]) -> Optional[datetime]:
        if not d_str:
            return None
        try:
            return datetime.strptime(d_str, "%Y-%m-%d")
        except ValueError:
            return None

    def validate(self, plan: Dict[str, Any]) -> List[str]:
        """
        Validates the context invariants of the plan.
        Returns a list of semantic error messages. Empty list if valid.
        """
        errors = []
        as_of_str = plan.get("as_of_date")
        as_of_date = self._parse_date(as_of_str)
        if not as_of_date:
            errors.append(f"Invalid as_of_date format: {as_of_str}")
            return errors

        intent = plan.get("intent")
        metric = plan.get("metric")
        dimension = plan.get("dimension")
        business_id = plan.get("business_id", "")
        time_win = plan.get("time_window") or {}
        time_type = time_win.get("type")
        start_str = time_win.get("start_date")
        end_str = time_win.get("end_date")
        start_date = self._parse_date(start_str)
        end_date = self._parse_date(end_str)
        clarification_state = plan.get("clarification_state", "NONE")

        # 1. Temporal Invariants Check
        if start_date and end_date:
            if start_date > end_date:
                errors.append(f"Temporal violation: start_date ({start_str}) must be <= end_date ({end_str})")

        # Future Date Violation (Rulebook L5, L133)
        if intent != "UNANSWERABLE":
            if end_date and end_date > as_of_date:
                errors.append(f"Future date violation: end_date ({end_str}) is beyond anchor as_of_date ({as_of_str})")
            if start_date and start_date > as_of_date:
                errors.append(f"Future date violation: start_date ({start_str}) is beyond anchor as_of_date ({as_of_str})")

        # Specific Time Window Logic
        if time_type == "TODAY":
            if start_date != as_of_date or end_date != as_of_date:
                errors.append(f"Anchor mismatch for TODAY: expected start=end={as_of_str}, got start={start_str}, end={end_str}")

        elif time_type == "YESTERDAY":
            expected_yesterday = as_of_date - timedelta(days=1)
            expected_yesterday_str = expected_yesterday.strftime("%Y-%m-%d")
            if start_date != expected_yesterday or end_date != expected_yesterday:
                errors.append(f"Anchor mismatch for YESTERDAY: expected start=end={expected_yesterday_str}, got start={start_str}, end={end_str}")

        elif time_type == "MONTH":
            year = time_win.get("year")
            month = time_win.get("month")
            if start_date:
                if start_date.day != 1 or start_date.month != month or start_date.year != year:
                    errors.append(f"Month window start_date ({start_str}) must be the 1st day of month {month}/{year}")
            if end_date:
                # If current active month, end_date must be as_of_date or last day
                if as_of_date.year == year and as_of_date.month == month:
                    if end_date != as_of_date and end_date.day != calendar.monthrange(year, month)[1]:
                        errors.append(f"Month window for current month must end on as_of_date ({as_of_str}) or month end")
                else:
                    last_day = calendar.monthrange(year, month)[1]
                    expected_last_day_str = f"{year:04d}-{month:02d}-{last_day:02d}"
                    if end_str != expected_last_day_str:
                        errors.append(f"Completed month {month}/{year} must end on {expected_last_day_str}, got {end_str}")

        elif time_type == "CUSTOM_RANGE":
            rel_days = time_win.get("relative_days")
            if rel_days is not None:
                expected_start = as_of_date - timedelta(days=(rel_days - 1))
                if start_date != expected_start or end_date != as_of_date:
                    errors.append(f"Relative range of {rel_days} days must end on as_of_date ({as_of_str}) with start {expected_start.strftime('%Y-%m-%d')}")

        elif time_type == "CUMULATIVE_AS_OF":
            if start_date is not None:
                errors.append("CUMULATIVE_AS_OF must have start_date = null (accumulated from beginning of records, Rulebook L27)")
            if not end_date:
                errors.append("CUMULATIVE_AS_OF requires a valid end_date cut-off")

        elif time_type == "TET_HOLIDAY":
            cal_ref = time_win.get("calendar_ref")
            if cal_ref != "calendar.csv":
                errors.append("TET_HOLIDAY requires calendar_ref='calendar.csv'")
            if not os.path.exists(self.calendar_path):
                errors.append(f"Authoritative calendar.csv not found at expected path: {self.calendar_path}")

        # 2. Business Capability & Metric Availability Checks
        if metric == "receivables_balance":
            if business_id in self.NO_DEBT_STORES and intent != "UNANSWERABLE":
                errors.append(f"Capability mismatch: Shop {business_id} does not maintain customer credit/debt records. Intent must be UNANSWERABLE with MISSING_REQUIRED_ATTRIBUTE.")

        if metric == "inventory_balance":
            if business_id in self.NO_INVENTORY_STORES and intent != "UNANSWERABLE":
                errors.append(f"Capability mismatch: Shop {business_id} does not maintain an inventory log table. Intent must be UNANSWERABLE.")

        # 3. Controlled Identifiers Verification
        filters = plan.get("filters") or []
        for f in filters:
            field = f.get("field")
            if field and field not in self.CONTROLLED_FIELDS:
                errors.append(f"Controlled identifier violation: Filter field '{field}' is not in approved 20 controlled identifiers catalog")

        detail_attr = plan.get("detail_attribute")
        if detail_attr and detail_attr not in self.CONTROLLED_FIELDS:
            errors.append(f"Controlled identifier violation: detail_attribute '{detail_attr}' is not in approved 20 controlled identifiers catalog")

        # 4. Clarification vs Unanswerable Semantic Constraints
        if clarification_state in ("NEEDS_CLARIFICATION", "UNRESOLVED_AMBIGUITY"):
            if intent == "UNANSWERABLE":
                errors.append(f"Semantic conflict: clarification_state='{clarification_state}' is incompatible with intent='UNANSWERABLE'")
            if plan.get("unanswerable_context") is not None:
                errors.append(f"Semantic conflict: unanswerable_context must be null when clarification_state='{clarification_state}'")

        if intent == "UNANSWERABLE":
            ctx = plan.get("unanswerable_context")
            if not ctx or not ctx.get("reason_category"):
                errors.append("UNANSWERABLE intent requires non-null unanswerable_context with reason_category")
            if plan.get("target_type") != "unanswerable":
                errors.append("UNANSWERABLE intent requires target_type='unanswerable'")

        return errors
