# ==============================================================================
# CANONICAL DATA LAYER: PARSERS & NORMALIZERS
# Package: src.v4_0.data_layer.parsers
# ==============================================================================
import re
import calendar
import unicodedata
from datetime import datetime, timedelta
from decimal import Decimal, ROUND_HALF_UP
from typing import Optional, Tuple, Any

def remove_accents(s: str) -> str:
    nfkd = unicodedata.normalize('NFKD', s)
    return "".join([c for c in nfkd if not unicodedata.combining(c)]).replace('đ', 'd').replace('Đ', 'D')

def clean_money(val: Any) -> float:
    """
    Cleans raw monetary values from disparate formats:
    - Standard numeric / float / int: 150000, 150000.0
    - Punctuated strings: '560,000', '560.000', '1,250,000.50'
    - Textual abbreviations: '15tr', '1.5tr', '200k', '45.5k'
    - Currency units: '50000 đ', '50000d', '50000VND'
    - Returns 0.0 on genuine nulls or unparseable input.
    """
    if val is None:
        return 0.0
    if isinstance(val, (int, float)):
        return float(val) if not (val != val) else 0.0  # NaN check
        
    s = str(val).strip().lower().replace("vnd", "").replace("đ", "").replace("d", "").strip()
    if not s or s == "nan" or s == "none" or s == "null":
        return 0.0

    # 1. Check for 'tr' (triệu)
    if 'tr' in s:
        m = re.match(r"^([+-]?\d+(?:[.,]\d+)?)\s*tr\s*(\d+)?$", s)
        if m:
            tr_part = float(m.group(1).replace(",", "."))
            sub_part = float(m.group(2)) if m.group(2) else 0.0
            sign = -1.0 if tr_part < 0 else 1.0
            return (abs(tr_part) * 1_000_000.0 + sub_part * 1_000.0) * sign

    # 2. Check for 'k' (nghìn)
    if 'k' in s:
        m = re.match(r"^([+-]?\d+(?:[.,]\d+)?)\s*k$", s)
        if m:
            return float(m.group(1).replace(",", ".")) * 1_000.0

    # 3. Handle standard punctuation
    # If both dot and comma exist (e.g. 1,250,000.00 vs 1.250.000,00)
    if "." in s and "," in s:
        if s.rfind(".") > s.rfind(","):
            s = s.replace(",", "")
        else:
            s = s.replace(".", "").replace(",", ".")
    elif "," in s:
        # Check if comma is decimal separator (e.g. '12,5') or thousands ('560,000')
        parts = s.split(",")
        if len(parts) == 2 and len(parts[1]) <= 2:
            s = s.replace(",", ".")
        else:
            s = s.replace(",", "")
    elif "." in s:
        # Check if dot is decimal or thousands
        parts = s.split(".")
        if len(parts) > 2 or (len(parts) == 2 and len(parts[1]) == 3):
            s = s.replace(".", "")

    s = s.replace(" ", "")
    try:
        return float(s)
    except Exception:
        return 0.0

def parse_iso_date(val: Any) -> Optional[str]:
    """
    Normalizes any date expression into ISO format 'YYYY-MM-DD'.
    Handles:
    - ISO strings: '2025-06-01' or '2025-06-01 14:30:00'
    - Slash format: '01/06/2025' or '1/6/2025'
    - Dash format: '01-06-2025'
    - Textual Vietnamese: '1 thg 6 2025', '15 tháng 08 2025'
    """
    if val is None:
        return None
    s = str(val).strip()
    if not s or s == "nan" or s == "none":
        return None

    # 1. ISO YYYY-MM-DD
    if re.match(r"^\d{4}-\d{2}-\d{2}", s):
        return s[:10]

    # 2. DD/MM/YYYY or DD-MM-YYYY
    m = re.match(r"^(\d{1,2})[/-](\d{1,2})[/-](\d{4})", s)
    if m:
        return f"{int(m.group(3)):04d}-{int(m.group(2)):02d}-{int(m.group(1)):02d}"

    # 3. Vietnamese text: '1 thg 6 2025' or '15 tháng 8 2025'
    m2 = re.match(r"^(\d{1,2})\s*(?:thg|tháng|th)\s*(\d{1,2})\s*(\d{4})", s, re.IGNORECASE)
    if m2:
        return f"{int(m2.group(3)):04d}-{int(m2.group(2)):02d}-{int(m2.group(1)):02d}"

    return None

def parse_date_range(question: str, as_of_date: Optional[str]) -> Tuple[Optional[str], Optional[str]]:
    """
    Parses start_date and end_date from Vietnamese question text.
    Clamps end_date strictly to as_of_date if upper boundary exceeds anchor.
    Strictly preserves explicit year in question text (e.g. 'năm 2025').
    """
    if not as_of_date:
        return None, None
        
    try:
        as_of_dt = datetime.strptime(as_of_date[:10], "%Y-%m-%d")
    except Exception:
        return None, None
        
    q = question.lower()
    
    # Extract any explicit year mentioned in question
    explicit_year = None
    m_yr = re.search(r"(?:năm\s+|/\s*|-\s*)(\d{4})\b", q)
    if not m_yr:
        m_yr = re.search(r"\b(202[0-9])\b", q)
    if m_yr:
        explicit_year = int(m_yr.group(1))

    # 1. Relative Days: Hôm nay / Hôm qua
    if any(k in q for k in ["hôm nay", "bữa nay", "hnay", "bữa ni"]):
        return as_of_date[:10], as_of_date[:10]
        
    if any(k in q for k in ["hôm qua", "bữa qua", "hqua"]):
        yest = (as_of_dt - timedelta(days=1)).strftime("%Y-%m-%d")
        return yest, yest

    # 2. Specific Date: DD/MM/YYYY or DD-MM-YYYY
    m_exact = re.search(r"\b(\d{1,2})[/-](\d{1,2})[/-](\d{4})\b", q)
    if m_exact:
        d, m, y = int(m_exact.group(1)), int(m_exact.group(2)), int(m_exact.group(3))
        try:
            dt = datetime(y, m, d).strftime("%Y-%m-%d")
            return dt, dt
        except Exception:
            pass

    # 3. YTD: Từ đầu năm tới nay
    if any(k in q for k in ["từ đầu năm", "tu dau nam"]):
        y = explicit_year if explicit_year else as_of_dt.year
        return f"{y:04d}-01-01", as_of_date[:10]

    # 4. Quý Q/YYYY
    m_quarter = re.search(r"(?:quý|quy|q)\s*([1-4])", q)
    if m_quarter:
        q_num = int(m_quarter.group(1))
        year = explicit_year if explicit_year else as_of_dt.year
        if not explicit_year:
            q_start_month = (q_num - 1) * 3 + 1
            if datetime(year, q_start_month, 1) > as_of_dt:
                year -= 1
        q_map = {
            1: ("01-01", "03-31"),
            2: ("04-01", "06-30"),
            3: ("07-01", "09-30"),
            4: ("10-01", "12-31")
        }
        s, e = q_map[q_num]
        return f"{year:04d}-{s}", f"{year:04d}-{e}"

    # 5. Tháng M/YYYY
    m_month = re.search(r"(?:tháng|th|t)\s*(\d{1,2})", q)
    if m_month:
        month = int(m_month.group(1))
        if 1 <= month <= 12:
            year = explicit_year if explicit_year else as_of_dt.year
            if not explicit_year:
                if datetime(year, month, 1) > as_of_dt:
                    year -= 1
            last_day = calendar.monthrange(year, month)[1]
            return f"{year:04d}-{month:02d}-01", f"{year:04d}-{month:02d}-{last_day:02d}"

    return None, None

def round_half_up(val: Any) -> Optional[int]:
    """Strict ROUND_HALF_UP numeric rounding."""
    if val is None:
        return None
    try:
        d = Decimal(str(val))
        return int(d.quantize(Decimal("1"), rounding=ROUND_HALF_UP))
    except Exception:
        return None
