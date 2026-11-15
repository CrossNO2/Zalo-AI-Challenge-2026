# -*- coding: utf-8 -*-
"""
Metrics Calculator for DataMate Deterministic Semantic Engine.
Calculates gross_revenue, cancellation_rate, order_count, quantity_sold, receivables_balance.
"""
import sqlite3
from typing import Dict, Any, List, Optional, Tuple

class MetricsCalculator:
    @staticmethod
    def _build_time_clause(time_window: Optional[Dict[str, Any]], date_col: str = "date(dh.ThoiGianLap)") -> Tuple[str, List[Any]]:
        if not time_window or time_window.get("type") == "NONE":
            return "1=1", []
        
        tw_type = time_window.get("type")
        start_d = time_window.get("start_date")
        end_d = time_window.get("end_date")

        if tw_type == "CUMULATIVE_AS_OF" and end_d:
            return f"{date_col} <= ?", [end_d]

        if start_d and end_d:
            if start_d == end_d:
                return f"{date_col} = ?", [start_d]
            return f"{date_col} BETWEEN ? AND ?", [start_d, end_d]
        elif end_d:
            return f"{date_col} <= ?", [end_d]
        elif start_d:
            return f"{date_col} >= ?", [start_d]
        return "1=1", []

    @staticmethod
    def _build_filter_clause(filters: Optional[List[Dict[str, Any]]]) -> Tuple[str, List[Any]]:
        if not filters:
            return "1=1", []
        clauses = []
        params = []
        for f in filters:
            field = f.get("field")
            op = f.get("operator")
            val = f.get("value")

            col_map = {
                "order_status": "dh.TinhTrang",
                "payment_method": "dh.PhuongThucTT",
                "customer_id": "dh.MaKhachHang",
                "prescription_required": "tt.BanTheoDon",
                "category": "sp.DanhMuc",
                "product_id": "ct.MaHangHoa"
            }
            col = col_map.get(field, f"dh.{field}")

            if op == "EQUALS":
                clauses.append(f"{col} = ?")
                params.append(val)
            elif op == "NOT_EQUALS":
                clauses.append(f"{col} != ?")
                params.append(val)
            elif op == "GREATER_THAN":
                clauses.append(f"{col} > ?")
                params.append(val)
            elif op == "GREATER_THAN_OR_EQUALS":
                clauses.append(f"{col} >= ?")
                params.append(val)
            elif op == "LESS_THAN":
                clauses.append(f"{col} < ?")
                params.append(val)
            elif op == "LESS_THAN_OR_EQUALS":
                clauses.append(f"{col} <= ?")
                params.append(val)
            elif op == "IN" and isinstance(val, (list, tuple)):
                placeholders = ",".join("?" for _ in val)
                clauses.append(f"{col} IN ({placeholders})")
                params.extend(val)

        return " AND ".join(clauses) if clauses else "1=1", params

    def calculate_gross_revenue(self, conn: sqlite3.Connection, time_window: Optional[Dict[str, Any]], filters: Optional[List[Dict[str, Any]]]) -> float:
        tw_clause, tw_params = self._build_time_clause(time_window)
        f_clause, f_params = self._build_filter_clause(filters)

        # Check if item-level filter (like prescription_required) is used
        has_item_filter = any(f.get("field") in ["prescription_required", "category", "product_id"] for f in (filters or []))

        if has_item_filter:
            sql = f"""
                SELECT COALESCE(SUM(ct.TriGia), 0)
                FROM chi_tiet_don ct
                JOIN don_hang dh ON ct.MaHoaDon = dh.MaHoaDon
                LEFT JOIN thong_tin_thuoc tt ON ct.MaHangHoa = tt.MaHangHoa
                LEFT JOIN san_pham sp ON ct.MaHangHoa = sp.MaHangHoa
                WHERE {tw_clause} AND {f_clause}
                AND dh.TinhTrang = 'completed'
            """
        else:
            sql = f"""
                SELECT COALESCE(SUM(dh.TongTienHang), 0)
                FROM don_hang dh
                WHERE {tw_clause} AND {f_clause}
                AND dh.TinhTrang = 'completed'
            """

        cur = conn.cursor()
        cur.execute(sql, tw_params + f_params)
        row = cur.fetchone()
        return float(row[0]) if row and row[0] is not None else 0.0

    def calculate_order_count(self, conn: sqlite3.Connection, time_window: Optional[Dict[str, Any]], filters: Optional[List[Dict[str, Any]]]) -> int:
        tw_clause, tw_params = self._build_time_clause(time_window)
        f_clause, f_params = self._build_filter_clause(filters)

        sql = f"""
            SELECT COUNT(DISTINCT dh.MaHoaDon)
            FROM don_hang dh
            WHERE {tw_clause} AND {f_clause}
            AND dh.TinhTrang = 'completed'
        """
        cur = conn.cursor()
        cur.execute(sql, tw_params + f_params)
        row = cur.fetchone()
        return int(row[0]) if row and row[0] is not None else 0

    def calculate_cancellation_rate(self, conn: sqlite3.Connection, time_window: Optional[Dict[str, Any]], filters: Optional[List[Dict[str, Any]]]) -> float:
        tw_clause, tw_params = self._build_time_clause(time_window)
        f_clause, f_params = self._build_filter_clause(filters)

        sql = f"""
            SELECT 
                COUNT(*) as total_orders,
                SUM(CASE WHEN dh.TinhTrang = 'cancelled' THEN 1 ELSE 0 END) as cancelled_orders
            FROM don_hang dh
            WHERE {tw_clause} AND {f_clause}
        """
        cur = conn.cursor()
        cur.execute(sql, tw_params + f_params)
        row = cur.fetchone()
        if not row or row[0] == 0:
            return 0.0
        total, cancelled = row[0], row[1] or 0
        rate = (cancelled / total) * 100.0
        return round(rate, 2)

    def calculate_quantity_sold(self, conn: sqlite3.Connection, time_window: Optional[Dict[str, Any]], filters: Optional[List[Dict[str, Any]]]) -> float:
        tw_clause, tw_params = self._build_time_clause(time_window)
        f_clause, f_params = self._build_filter_clause(filters)

        sql = f"""
            SELECT COALESCE(SUM(ct.SLQuyDoi), 0)
            FROM chi_tiet_don ct
            JOIN don_hang dh ON ct.MaHoaDon = dh.MaHoaDon
            LEFT JOIN thong_tin_thuoc tt ON ct.MaHangHoa = tt.MaHangHoa
            LEFT JOIN san_pham sp ON ct.MaHangHoa = sp.MaHangHoa
            WHERE {tw_clause} AND {f_clause}
            AND dh.TinhTrang = 'completed'
        """
        cur = conn.cursor()
        cur.execute(sql, tw_params + f_params)
        row = cur.fetchone()
        return float(row[0]) if row and row[0] is not None else 0.0

    def calculate_receivables_balance(self, conn: sqlite3.Connection, time_window: Optional[Dict[str, Any]], filters: Optional[List[Dict[str, Any]]]) -> float:
        tw_clause, tw_params = self._build_time_clause(time_window, date_col="date(dh.ThoiGianLap)")
        f_clause, f_params = self._build_filter_clause(filters)

        sql = f"""
            SELECT COALESCE(SUM(dh.ConPhaiThu), 0)
            FROM don_hang dh
            WHERE {tw_clause} AND {f_clause}
        """
        cur = conn.cursor()
        cur.execute(sql, tw_params + f_params)
        row = cur.fetchone()
        return float(row[0]) if row and row[0] is not None else 0.0
