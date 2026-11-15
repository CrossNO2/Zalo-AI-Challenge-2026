# ==============================================================================
# COMPUTATIONAL TEMPLATE ENGINE: TIER 1 CORE TEMPLATES
# Package: src.v4_0.templates.tier1_core
# ==============================================================================
import re
from typing import Any, Dict, Optional
from src.v4_0.templates.base import BaseTemplate
from src.v4_0.data_layer.loader import DataLoader
from src.v4_0.data_layer.parsers import parse_date_range, round_half_up

# T01: STORE TOTAL REVENUE
class TemplateStoreRevenueTimeRange(BaseTemplate):
    template_id = "T01_STORE_REVENUE_TIME_RANGE"
    name = "Store Total Revenue by Time Window"
    expected_output_type = "number"
    required_grain = "ORDER_HEADER"

    def execute(self, store_id: str, frame: Dict[str, Any]) -> Optional[int]:
        df = DataLoader.get_store_dataframe(store_id)
        if df is None:
            return None

        qtext = frame.get("original_question", "")
        as_of = frame.get("as_of_date")
        start_date, end_date = parse_date_range(qtext, as_of)
        if not start_date or not end_date:
            return None

        effective_end = min(end_date, as_of[:10]) if as_of else end_date
        mask = (df["_c_date"] >= start_date) & (df["_c_date"] <= effective_end)
        total = df[mask]["_c_money"].sum()
        return round_half_up(total)

# T02: STORE COMPLETED ORDER COUNT
class TemplateStoreOrderCountTimeRange(BaseTemplate):
    template_id = "T02_STORE_ORDER_COUNT_TIME_RANGE"
    name = "Store Completed Order Count by Time Window"
    expected_output_type = "number"
    required_grain = "ORDER_HEADER"

    def execute(self, store_id: str, frame: Dict[str, Any]) -> Optional[int]:
        df = DataLoader.get_store_dataframe(store_id)
        if df is None:
            return None

        qtext = frame.get("original_question", "")
        as_of = frame.get("as_of_date")
        start_date, end_date = parse_date_range(qtext, as_of)
        if not start_date or not end_date:
            return None

        effective_end = min(end_date, as_of[:10]) if as_of else end_date
        mask = (df["_c_date"] >= start_date) & (df["_c_date"] <= effective_end)
        cnt = df[mask]["_c_id"].nunique()
        return int(cnt)

# T09: PEAK METRIC DATE
class TemplatePeakMetricDate(BaseTemplate):
    template_id = "T09_PEAK_METRIC_DATE"
    name = "Peak Metric Calendar Date"
    expected_output_type = "date"
    required_grain = "ORDER_HEADER"

    def execute(self, store_id: str, frame: Dict[str, Any]) -> Optional[str]:
        df = DataLoader.get_store_dataframe(store_id)
        if df is None:
            return None

        qtext = frame.get("original_question", "")
        as_of = frame.get("as_of_date")
        start_date, end_date = parse_date_range(qtext, as_of)
        if not start_date or not end_date:
            return None

        effective_end = min(end_date, as_of[:10]) if as_of else end_date
        mask = (df["_c_date"] >= start_date) & (df["_c_date"] <= effective_end)
        sub = df[mask]
        if sub.empty:
            return ""

        daily_series = sub.groupby("_c_date")["_c_money"].sum()
        if daily_series.empty:
            return ""

        # Sort descending by rev, tie-break by date asc
        sorted_dates = sorted(daily_series.items(), key=lambda x: (-x[1], x[0]))
        return sorted_dates[0][0]

# T14: AVERAGE ORDER VALUE (AOV)
class TemplateAverageOrderValue(BaseTemplate):
    template_id = "T14_AVERAGE_ORDER_VALUE"
    name = "Average Order Value (AOV)"
    expected_output_type = "number"
    required_grain = "ORDER_HEADER"

    def execute(self, store_id: str, frame: Dict[str, Any]) -> Optional[int]:
        df = DataLoader.get_store_dataframe(store_id)
        if df is None:
            return None

        qtext = frame.get("original_question", "")
        as_of = frame.get("as_of_date")
        start_date, end_date = parse_date_range(qtext, as_of)
        if not start_date or not end_date:
            return None

        effective_end = min(end_date, as_of[:10]) if as_of else end_date
        mask = (df["_c_date"] >= start_date) & (df["_c_date"] <= effective_end)
        sub = df[mask]
        if sub.empty:
            return 0

        tot_rev = sub["_c_money"].sum()
        tot_orders = sub["_c_id"].nunique()
        if tot_orders == 0:
            return 0

        return round_half_up(tot_rev / tot_orders)

# T24: UNANSWERABLE DATA MISSING
class TemplateUnanswerable(BaseTemplate):
    template_id = "T24_UNANSWERABLE_DATA_MISSING"
    name = "Unanswerable / Out-of-Scope Queries"
    expected_output_type = "unanswerable"
    required_grain = "NONE"

    def execute(self, store_id: str, frame: Dict[str, Any]) -> Any:
        return None
