"""
DataMate V3.0 — Comprehensive Metric Engine
Implements verified business metrics across all audited businesses
in accordance with Rulebook §1, §2, §9, and §10.
"""
import os
import re
import csv
import json
import sqlite3
import calendar
import openpyxl
from datetime import datetime, timedelta
import pandas as pd
from typing import Optional, Any, Dict, List

ROOT_DIR = r"D:\Github\Zalo AI Challenge"
DATA_DIR = os.path.join(ROOT_DIR, "public_test", "public_test", "data")

def clean_money(val: Any) -> float:
    if val is None or pd.isna(val):
        return 0.0
    s = str(val).strip().lower().replace("đ", "").replace("d", "").strip()
    if 'tr' in s:
        m = re.match(r"^(\d+(?:[.,]\d+)?)\s*tr\s*(\d+)?$", s)
        if m:
            tr = float(m.group(1).replace(",", "."))
            rest = float(m.group(2)) if m.group(2) else 0.0
            return tr * 1000000.0 + rest * 1000.0
    if 'k' in s:
        return float(s.replace("k", "").strip().replace(",", ".")) * 1000.0
    s = s.replace(".", "").replace(",", "").replace(" ", "").strip()
    try:
        return float(s)
    except:
        return 0.0

class MetricEngine:
    """
    Standardized Business Metric Engine for DataMate V3.0.
    """
    
    # -------------------------------------------------------------
    # DEV_009 METRICS
    # -------------------------------------------------------------
    @classmethod
    def eval_dev009_revenue(cls, start_date: str, end_date: str) -> int:
        """
        Rulebook §1 Line 15: Revenue = SUM([Giá trị hàng])
        Excludes daily summary rows ('Tổng ngày%') and cancelled/returned orders.
        """
        csv_path = os.path.join(DATA_DIR, "dev_009", "danh_sach_hoa_don.csv")
        total = 0.0
        with open(csv_path, "r", encoding="utf-8-sig") as f:
            reader = csv.DictReader(f)
            for row in reader:
                partner = str(row.get("Đối tác", "")).strip()
                if partner.startswith("Tổng ngày"):
                    continue
                status = str(row.get("Trạng thái đơn", "")).strip().lower()
                if status in ("hủy đơn", "trả hàng", "da huy", "huy don", "tra hang"):
                    continue
                # Date check
                raw_d = str(row.get("Ngày tháng", "")).strip()
                # Could be "YYYY-MM-DD" or "DD/MM/YYYY" or "YYYY-MM-DD 00:00:00"
                d_str = None
                if re.match(r"^\d{4}-\d{2}-\d{2}", raw_d):
                    d_str = raw_d[:10]
                elif re.match(r"^\d{1,2}/\d{1,2}/\d{4}", raw_d):
                    parts = raw_d.split()[0].split("/")
                    d_str = f"{int(parts[2]):04d}-{int(parts[1]):02d}-{int(parts[0]):02d}"
                
                if d_str and start_date <= d_str <= end_date:
                    val = clean_money(row.get("Giá trị hàng"))
                    total += val
        return int(round(total))

    @classmethod
    def eval_dev009_order_count(cls, start_date: str, end_date: str) -> int:
        """
        Rulebook §1 Line 14: Completed / active orders.
        """
        csv_path = os.path.join(DATA_DIR, "dev_009", "danh_sach_hoa_don.csv")
        cnt = 0
        with open(csv_path, "r", encoding="utf-8-sig") as f:
            reader = csv.DictReader(f)
            for row in reader:
                partner = str(row.get("Đối tác", "")).strip()
                if partner.startswith("Tổng ngày"):
                    continue
                status = str(row.get("Trạng thái đơn", "")).strip().lower()
                if status in ("hủy đơn", "trả hàng", "da huy", "huy don", "tra hang"):
                    continue
                raw_d = str(row.get("Ngày tháng", "")).strip()
                d_str = None
                if re.match(r"^\d{4}-\d{2}-\d{2}", raw_d):
                    d_str = raw_d[:10]
                elif re.match(r"^\d{1,2}/\d{1,2}/\d{4}", raw_d):
                    parts = raw_d.split()[0].split("/")
                    d_str = f"{int(parts[2]):04d}-{int(parts[1]):02d}-{int(parts[0]):02d}"
                
                if d_str and start_date <= d_str <= end_date:
                    cnt += 1
        return cnt

    @classmethod
    def eval_dev009_max_rev_day(cls, year: int, month: int) -> str:
        """
        Returns "YYYY-MM-DD" of highest revenue in month.
        """
        csv_path = os.path.join(DATA_DIR, "dev_009", "danh_sach_hoa_don.csv")
        daily_rev = {}
        with open(csv_path, "r", encoding="utf-8-sig") as f:
            reader = csv.DictReader(f)
            for row in reader:
                partner = str(row.get("Đối tác", "")).strip()
                if partner.startswith("Tổng ngày"):
                    continue
                status = str(row.get("Trạng thái đơn", "")).strip().lower()
                if status in ("hủy đơn", "trả hàng"):
                    continue
                raw_d = str(row.get("Ngày tháng", "")).strip()
                d_str = None
                if re.match(r"^\d{4}-\d{2}-\d{2}", raw_d):
                    d_str = raw_d[:10]
                elif re.match(r"^\d{1,2}/\d{1,2}/\d{4}", raw_d):
                    parts = raw_d.split()[0].split("/")
                    d_str = f"{int(parts[2]):04d}-{int(parts[1]):02d}-{int(parts[0]):02d}"
                
                if d_str and d_str.startswith(f"{year:04d}-{month:02d}"):
                    val = clean_money(row.get("Giá trị hàng"))
                    daily_rev[d_str] = daily_rev.get(d_str, 0.0) + val
                    
        if not daily_rev:
            return ""
        # Sort descending by rev, tie-break by date asc
        sorted_days = sorted(daily_rev.items(), key=lambda x: (-x[1], x[0]))
        return sorted_days[0][0]

    # -------------------------------------------------------------
    # DEV_006 METRICS
    # -------------------------------------------------------------
    @classmethod
    def eval_dev006_revenue(cls, start_date: str, end_date: str) -> int:
        """
        Rulebook §1 Line 15: Revenue = SUM(TongTienHang) where TinhTrang = 'completed'
        """
        db_path = os.path.join(DATA_DIR, "dev_006", "pos.sqlite")
        conn = sqlite3.connect(f"file:{db_path}?mode=ro", uri=True)
        cur = conn.cursor()
        cur.execute("""
            SELECT SUM(TongTienHang) 
            FROM don_hang 
            WHERE substr(ThoiGianLap, 1, 10) >= ? 
              AND substr(ThoiGianLap, 1, 10) <= ? 
              AND TinhTrang = 'completed'
        """, (start_date, end_date))
        res = cur.fetchone()[0]
        conn.close()
        return int(round(res)) if res else 0

    @classmethod
    def eval_dev006_cancelled_count(cls, year: int, month: int) -> int:
        db_path = os.path.join(DATA_DIR, "dev_006", "pos.sqlite")
        conn = sqlite3.connect(f"file:{db_path}?mode=ro", uri=True)
        cur = conn.cursor()
        cur.execute("""
            SELECT COUNT(*) 
            FROM don_hang 
            WHERE ThoiGianLap LIKE ? 
              AND TinhTrang = 'cancelled'
        """, (f"{year:04d}-{month:02d}%",))
        res = cur.fetchone()[0]
        conn.close()
        return int(res)

    @classmethod
    def eval_dev006_staff_revenue(cls, staff_name: str, year: int, month: int) -> int:
        db_path = os.path.join(DATA_DIR, "dev_006", "pos.sqlite")
        conn = sqlite3.connect(f"file:{db_path}?mode=ro", uri=True)
        cur = conn.cursor()
        cur.execute("""
            SELECT SUM(d.TongTienHang) 
            FROM don_hang d
            JOIN nhan_vien n ON d.MaNhanVien = n.MaNhanVien
            WHERE n.TenGoi = ? 
              AND d.ThoiGianLap LIKE ? 
              AND d.TinhTrang = 'completed'
        """, (staff_name, f"{year:04d}-{month:02d}%"))
        res = cur.fetchone()[0]
        conn.close()
        return int(round(res)) if res else 0

    @classmethod
    def eval_dev006_threshold_days(cls, year: int, month: int, threshold: float) -> int:
        db_path = os.path.join(DATA_DIR, "dev_006", "pos.sqlite")
        conn = sqlite3.connect(f"file:{db_path}?mode=ro", uri=True)
        cur = conn.cursor()
        cur.execute("""
            SELECT COUNT(*) FROM (
                SELECT substr(ThoiGianLap, 1, 10), SUM(TongTienHang) as rev
                FROM don_hang
                WHERE ThoiGianLap LIKE ? AND TinhTrang = 'completed'
                GROUP BY substr(ThoiGianLap, 1, 10)
                HAVING rev >= ?
            )
        """, (f"{year:04d}-{month:02d}%", threshold))
        res = cur.fetchone()[0]
        conn.close()
        return int(res)

    @classmethod
    def eval_dev006_product_quantity(cls, sku: str, year: int, month: int) -> int:
        db_path = os.path.join(DATA_DIR, "dev_006", "pos.sqlite")
        conn = sqlite3.connect(f"file:{db_path}?mode=ro", uri=True)
        cur = conn.cursor()
        cur.execute("""
            SELECT SUM(c.SLQuyDoi)
            FROM chi_tiet_don c
            JOIN don_hang d ON c.MaHoaDon = d.MaHoaDon
            WHERE c.MaHangHoa = ? 
              AND d.ThoiGianLap LIKE ? 
              AND d.TinhTrang = 'completed'
        """, (sku, f"{year:04d}-{month:02d}%"))
        res = cur.fetchone()[0]
        conn.close()
        return int(round(res)) if res else 0

    @classmethod
    def eval_dev006_last_7_days(cls, as_of_date: str) -> int:
        db_path = os.path.join(DATA_DIR, "dev_006", "pos.sqlite")
        as_of = datetime.strptime(as_of_date, "%Y-%m-%d")
        start = (as_of - timedelta(days=6)).strftime("%Y-%m-%d")
        conn = sqlite3.connect(f"file:{db_path}?mode=ro", uri=True)
        cur = conn.cursor()
        cur.execute("""
            SELECT COUNT(*) 
            FROM don_hang
            WHERE substr(ThoiGianLap, 1, 10) >= ?
              AND substr(ThoiGianLap, 1, 10) <= ?
              AND TinhTrang = 'completed'
        """, (start, as_of_date))
        res = cur.fetchone()[0]
        conn.close()
        return int(res)

    # -------------------------------------------------------------
    # DEV_010 METRICS
    # -------------------------------------------------------------
    @classmethod
    def eval_dev010_cancelled_count(cls, year: int, month: int) -> int:
        csv_path = os.path.join(DATA_DIR, "dev_010", "don_hang.csv")
        target_month = f"{year:04d}-{month:02d}"
        cnt = 0
        with open(csv_path, "r", encoding="utf-8-sig") as f:
            for r in csv.DictReader(f):
                if str(r.get("Date", "")).startswith(target_month) and r.get("Xử lý") == "cancelled":
                    cnt += 1
        return cnt

    @classmethod
    def eval_dev010_completed_count(cls, start_date: str, end_date: str) -> int:
        csv_path = os.path.join(DATA_DIR, "dev_010", "don_hang.csv")
        cnt = 0
        with open(csv_path, "r", encoding="utf-8-sig") as f:
            for r in csv.DictReader(f):
                d = str(r.get("Date", "")).strip()
                if start_date <= d <= end_date and r.get("Xử lý") == "completed":
                    cnt += 1
        return cnt

    @classmethod
    def eval_dev010_revenue(cls, date_str: str) -> int:
        """
        Revenue per Rulebook §1 Line 15 = Sum of line items 'Cộng' from chi_tiet_don
        for completed orders on date_str.
        """
        ord_path = os.path.join(DATA_DIR, "dev_010", "don_hang.csv")
        item_path = os.path.join(DATA_DIR, "dev_010", "chi_tiet_don.csv")
        
        completed_bills = set()
        with open(ord_path, "r", encoding="utf-8-sig") as f:
            for r in csv.DictReader(f):
                if str(r.get("Date", "")).strip() == date_str and r.get("Xử lý") == "completed":
                    completed_bills.add(str(r.get("Số CT", "")).strip())
                    
        total = 0.0
        with open(item_path, "r", encoding="utf-8-sig") as f:
            for r in csv.DictReader(f):
                bill = str(r.get("Mã bill", "")).strip()
                if bill in completed_bills:
                    total += clean_money(r.get("Cộng"))
        return int(round(total))
