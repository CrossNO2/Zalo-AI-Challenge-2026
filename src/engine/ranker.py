# -*- coding: utf-8 -*-
"""
Ranker for DataMate Deterministic Semantic Engine.
Executes deterministic group-by ranking with strict tie-breaking:
1st: metric value DESC
2nd: code/id ASC
3rd: name ASC
"""
import sqlite3
from typing import Dict, Any, List, Optional
from .metrics_calculator import MetricsCalculator

class Ranker:
    def __init__(self, metrics_calculator: Optional[MetricsCalculator] = None):
        self.calc = metrics_calculator or MetricsCalculator()

    def execute_ranking(
        self,
        conn: sqlite3.Connection,
        dimension: str,
        metric: str,
        time_window: Optional[Dict[str, Any]],
        filters: Optional[List[Dict[str, Any]]],
        ranking_spec: Optional[Dict[str, Any]]
    ) -> List[str]:
        tw_clause, tw_params = self.calc._build_time_clause(time_window)
        f_clause, f_params = self.calc._build_filter_clause(filters)
        limit = (ranking_spec or {}).get("limit", 5)

        if dimension == "product":
            if metric == "gross_revenue":
                metric_expr = "SUM(ct.TriGia)"
            else:
                metric_expr = "SUM(ct.SLQuyDoi)"

            sql = f"""
                SELECT sp.TenGoi, sp.MaHangHoa, {metric_expr} as metric_val
                FROM chi_tiet_don ct
                JOIN don_hang dh ON ct.MaHoaDon = dh.MaHoaDon
                JOIN san_pham sp ON ct.MaHangHoa = sp.MaHangHoa
                LEFT JOIN thong_tin_thuoc tt ON ct.MaHangHoa = tt.MaHangHoa
                WHERE {tw_clause} AND {f_clause}
                AND dh.TinhTrang = 'completed'
                GROUP BY sp.MaHangHoa, sp.TenGoi
                ORDER BY metric_val DESC, sp.MaHangHoa ASC, sp.TenGoi ASC
                LIMIT ?
            """
            cur = conn.cursor()
            cur.execute(sql, tw_params + f_params + [limit])
            rows = cur.fetchall()
            return [r[0] for r in rows]

        elif dimension == "customer":
            sql = f"""
                SELECT kh.TenGoi, kh.MaKhachHang, SUM(dh.TongTienHang) as metric_val
                FROM don_hang dh
                JOIN khach_hang kh ON dh.MaKhachHang = kh.MaKhachHang
                WHERE {tw_clause} AND {f_clause}
                AND dh.TinhTrang = 'completed'
                GROUP BY kh.MaKhachHang, kh.TenGoi
                ORDER BY metric_val DESC, kh.MaKhachHang ASC, kh.TenGoi ASC
                LIMIT ?
            """
            cur = conn.cursor()
            cur.execute(sql, tw_params + f_params + [limit])
            rows = cur.fetchall()
            return [r[0] for r in rows]

        return []
