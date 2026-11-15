# -*- coding: utf-8 -*-
"""
DataMate Store-Specific Data Adapters (EXP_008)
Provides deterministic, zero-silent-failure data adapters:
1. VietnameseDateAdapter (biz_101 textual dates, dev_007 mixed formats & Excel serial days)
2. CurrencyAdapter (biz_115 formatted currency strings with strict error detection)
"""

import re
import calendar
from datetime import datetime, timedelta
from typing import Optional, Any
from decimal import Decimal

class VietnameseDateAdapter:
    """
    Parses dates across various formats with strict calendar validation:
    - Vietnamese textual format: '1 thg 6 2025', '15 tháng 08 2025', '25 thg 2 2026'
    - Standard slash format: '01/06/2025', '1/6/2025'
    - Standard dash format: '01-06-2025'
    - Standard ISO format: '2025-06-01', '2025-06-01 14:30:00'
    - Excel serial day numbers: '45689', 45689, '45689.0'
    Strictly rejects invalid dates (e.g. Feb 29 on non-leap years, day > 31, month > 12).
    Returns ISO 'YYYY-MM-DD' or None on failure. Never guesses or swaps day/month silently.
    """

    @classmethod
    def parse(cls, val: Any) -> Optional[str]:
        if val is None:
            return None
        s = str(val).strip()
        if not s or s.lower() in ("nan", "none", "null", "nat", ""):
            return None

        # 1. ISO format: YYYY-MM-DD
        m_iso = re.match(r"^(\d{4})-(\d{1,2})-(\d{1,2})", s)
        if m_iso:
            y, m, d = int(m_iso.group(1)), int(m_iso.group(2)), int(m_iso.group(3))
            return cls._validate_and_format(y, m, d)

        # 2. Vietnamese textual: '1 thg 6 2025', '15 tháng 8 2025'
        m_vn = re.match(r"^(\d{1,2})\s*(?:thg|tháng|th)\s*(\d{1,2})\s*(\d{4})", s, re.IGNORECASE)
        if m_vn:
            d, m, y = int(m_vn.group(1)), int(m_vn.group(2)), int(m_vn.group(3))
            return cls._validate_and_format(y, m, d)

        # 3. Slash / Dash: DD/MM/YYYY or DD-MM-YYYY
        m_slash = re.match(r"^(\d{1,2})[/-](\d{1,2})[/-](\d{4})", s)
        if m_slash:
            d, m, y = int(m_slash.group(1)), int(m_slash.group(2)), int(m_slash.group(3))
            return cls._validate_and_format(y, m, d)

        # 4. Excel serial day numbers (e.g. 45689 for 2025 dates)
        try:
            f_val = float(s)
            if f_val.is_integer() and 30000 <= f_val <= 60000:
                dt = datetime(1899, 12, 30) + timedelta(days=int(f_val))
                return dt.strftime("%Y-%m-%d")
        except ValueError:
            pass

        return None

    @classmethod
    def _validate_and_format(cls, year: int, month: int, day: int) -> Optional[str]:
        if month < 1 or month > 12:
            return None
        if year < 2000 or year > 2100:
            return None
        # Strict calendar validation for number of days in month (including leap years)
        _, max_days = calendar.monthrange(year, month)
        if day < 1 or day > max_days:
            return None
        return f"{year:04d}-{month:02d}-{day:02d}"


class CurrencyAdapter:
    """
    Parses currency expressions with thousand separators and trailing decimals:
    - Formatted strings: '136,000.0000', '1,550,000.0000', '68,000.0000'
    - Standard numbers: 136000, 136000.0, '136000'
    - Decimals with separators: '1,250,000.50'
    - Negative values: '-50,000.0000', -50000
    - Zero values: '0.0000', '0', 0 -> 0.0
    Strictly returns None on malformed, corrupted, or null inputs.
    NEVER silently converts parse errors or garbage strings to 0.0.
    """

    @classmethod
    def parse(cls, val: Any) -> Optional[float]:
        if val is None:
            return None
        if isinstance(val, (int, float)):
            if val != val:  # NaN check
                return None
            return float(val)

        s = str(val).strip()
        if not s or s.lower() in ("nan", "none", "null", "--", "n/a", ""):
            return None

        # Clean unit symbols
        s_clean = s.lower().replace("vnd", "").replace("đ", "").replace("d", "").replace(" ", "").strip()
        if not s_clean:
            return None

        # Detect negative sign
        is_negative = s_clean.startswith("-")
        if is_negative:
            s_clean = s_clean[1:].strip()

        # Handle abbreviations: 'tr', 'k'
        if 'tr' in s_clean:
            m = re.match(r"^(\d+(?:[.,]\d+)?)\s*tr\s*(\d+)?$", s_clean)
            if m:
                tr_part = float(m.group(1).replace(",", "."))
                sub_part = float(m.group(2)) if m.group(2) else 0.0
                val = tr_part * 1_000_000.0 + sub_part * 1_000.0
                return -val if is_negative else val
            return None

        if 'k' in s_clean:
            m = re.match(r"^(\d+(?:[.,]\d+)?)\s*k$", s_clean)
            if m:
                val = float(m.group(1).replace(",", ".")) * 1_000.0
                return -val if is_negative else val
            return None

        # Standard punctuation normalization
        # Both dot and comma present (e.g. '1,550,000.0000' or '1.550.000,00')
        if "." in s_clean and "," in s_clean:
            if s_clean.rfind(".") > s_clean.rfind(","):
                # comma is thousands, dot is decimal (e.g. '1,550,000.0000')
                s_clean = s_clean.replace(",", "")
            else:
                # dot is thousands, comma is decimal (e.g. '1.550.000,00')
                s_clean = s_clean.replace(".", "").replace(",", ".")
        elif "," in s_clean:
            # Comma only: if 1 comma and followed by 1 or 2 digits, it's decimal (e.g. '12,5')
            # Otherwise it's thousands separator (e.g. '560,000' or '1,550,000')
            parts = s_clean.split(",")
            if len(parts) == 2 and len(parts[1]) in (1, 2):
                s_clean = s_clean.replace(",", ".")
            else:
                s_clean = s_clean.replace(",", "")
        elif "." in s_clean:
            # Dot only: if multiple dots or followed by exactly 3 digits and no more, check thousands
            parts = s_clean.split(".")
            if len(parts) > 2 or (len(parts) == 2 and len(parts[1]) == 3 and int(parts[0]) > 0):
                s_clean = s_clean.replace(".", "")

        try:
            val = float(s_clean)
            return -val if is_negative else val
        except ValueError:
            return None
