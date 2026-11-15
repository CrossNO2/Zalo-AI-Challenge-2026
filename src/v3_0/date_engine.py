"""
DataMate V3.0 — Precision Date Resolution Engine
Complies strictly with Rulebook Section 0 and Section 2:
- as_of_date is the sole authoritative reference date.
- "Hôm nay": exactly as_of_date.
- "Hôm qua": as_of_date - 1 day.
- "Tháng này": from 1st of month to as_of_date (Line 33).
- "Từ đầu năm tới nay": from Jan 1st to as_of_date (Line 34).
- "N ngày gần nhất": N days ending on as_of_date inclusive (Line 29).
"""
import calendar
import re
from datetime import datetime, timedelta
from typing import Optional, Tuple, Dict, Any

class DateEngine:
    @staticmethod
    def parse_iso(date_str: str) -> datetime:
        return datetime.strptime(date_str.strip(), "%Y-%m-%d")

    @staticmethod
    def format_iso(dt: datetime) -> str:
        return dt.strftime("%Y-%m-%d")

    @classmethod
    def resolve_date_expression(cls, question_text: str, as_of_date_str: str) -> Optional[Dict[str, Any]]:
        """
        Extracts and resolves temporal bounds from question text relative to as_of_date.
        Returns a dict:
        {
            "temporal_type": "EXACT_DAY" | "DATE_RANGE" | "FULL_MONTH" | "FULL_QUARTER" | "FULL_YEAR" | "RELATIVE_MONTH" | "YTD",
            "start_date": "YYYY-MM-DD",
            "end_date": "YYYY-MM-DD",
            "as_of_date": "YYYY-MM-DD",
            "period_label": str
        }
        """
        if not as_of_date_str:
            return None
            
        as_of = cls.parse_iso(as_of_date_str)
        text = question_text.lower().strip()

        # 1. "Hôm nay", "bữa nay", "hnay" (Single day)
        if any(w in text for w in ["hôm nay", "bữa nay", "hnay"]):
            # Check if it is "từ đầu năm tới hết hôm nay"
            if any(w in text for w in ["từ đầu năm", "dau nam"]):
                start = datetime(as_of.year, 1, 1)
                return {
                    "temporal_type": "YTD",
                    "start_date": cls.format_iso(start),
                    "end_date": cls.format_iso(as_of),
                    "as_of_date": as_of_date_str,
                    "period_label": f"YTD_{as_of.year}"
                }
            return {
                "temporal_type": "EXACT_DAY",
                "start_date": as_of_date_str,
                "end_date": as_of_date_str,
                "as_of_date": as_of_date_str,
                "period_label": as_of_date_str
            }

        # 2. "Hôm qua", "bữa qua", "hqua" (Single day: as_of - 1)
        if any(w in text for w in ["hôm qua", "bữa qua", "hqua"]):
            yest = as_of - timedelta(days=1)
            yest_str = cls.format_iso(yest)
            return {
                "temporal_type": "EXACT_DAY",
                "start_date": yest_str,
                "end_date": yest_str,
                "as_of_date": as_of_date_str,
                "period_label": yest_str
            }

        # 3. "7 ngày gần nhất" (N days ending today)
        m_ndays = re.search(r"(\d+)\s*ngày\s*gần\s*nhất", text)
        if m_ndays:
            n = int(m_ndays.group(1))
            start = as_of - timedelta(days=n - 1)
            return {
                "temporal_type": "DATE_RANGE",
                "start_date": cls.format_iso(start),
                "end_date": as_of_date_str,
                "as_of_date": as_of_date_str,
                "period_label": f"LAST_{n}_DAYS"
            }

        # 4. "Tháng này", "tháng ni" (Rulebook §2 Line 33: 1st of month to as_of_date)
        if any(w in text for w in ["tháng này", "tháng ni", "thang nay"]):
            start = datetime(as_of.year, as_of.month, 1)
            return {
                "temporal_type": "RELATIVE_MONTH",
                "start_date": cls.format_iso(start),
                "end_date": as_of_date_str,
                "as_of_date": as_of_date_str,
                "period_label": f"{as_of.year}-{as_of.month:02d}_MTD"
            }

        # 5. Explicit month e.g. "tháng 10 năm 2025", "th10/2025", "10-2025", "tháng 2/2026", "t8/2025", "t12/25"
        m_month = re.search(r"(?:tháng|th|t)\s*(\d{1,2})[/\-_\s]+(?:năm\s*)?(\d{2,4})", text)
        if not m_month:
            m_month = re.search(r"\b(\d{1,2})-(\d{4})\b", text)
        if m_month:
            month = int(m_month.group(1))
            year = int(m_month.group(2))
            if year < 100:
                year += 2000
            if 1 <= month <= 12:
                last_day = calendar.monthrange(year, month)[1]
                start = datetime(year, month, 1)
                end = datetime(year, month, last_day)
                return {
                    "temporal_type": "FULL_MONTH",
                    "start_date": cls.format_iso(start),
                    "end_date": cls.format_iso(end),
                    "as_of_date": as_of_date_str,
                    "period_label": f"{year}-{month:02d}"
                }

        # 6. Explicit quarter e.g. "quý 2/2025", "quy 2/2025", "quý 3 năm 2025", "quý 1/2026"
        m_q = re.search(r"(?:quý|quy)\s*(\d)[/\-_\s]+(?:năm\s*)?(\d{2,4})", text)
        if m_q:
            quarter = int(m_q.group(1))
            year = int(m_q.group(2))
            if year < 100:
                year += 2000
            if 1 <= quarter <= 4:
                start_month = (quarter - 1) * 3 + 1
                end_month = quarter * 3
                last_day = calendar.monthrange(year, end_month)[1]
                start = datetime(year, start_month, 1)
                end = datetime(year, end_month, last_day)
                return {
                    "temporal_type": "FULL_QUARTER",
                    "start_date": cls.format_iso(start),
                    "end_date": cls.format_iso(end),
                    "as_of_date": as_of_date_str,
                    "period_label": f"{year}-Q{quarter}"
                }

        return None
