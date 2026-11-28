# -*- coding: utf-8 -*-
"""Comprehensive unit tests for Wave 3 Phase B (Gate + Post-Checks) and Phase C (Verified Qwen SQL)."""
from __future__ import annotations

import datetime as dt
import json
import sqlite3
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT / "engine_v5"))
sys.path.insert(0, str(REPO_ROOT / "qwen_pipeline"))
sys.path.insert(0, str(REPO_ROOT / "eval"))

from dm.text import fold, nq  # noqa: E402
from gate_v2 import compute_loso_and_store_precision  # noqa: E402
from qwen_verifier import (  # noqa: E402
    RulebookIndex,
    WallClockStoppingCriteria,
    check_precision_gate,
    exec_sql_safe,
    extract_requested_top_n,
    format_schema_context,
    infer_expected_answer_type,
    inspect_db_schema_rich,
    load_gate_config,
    retrieve_readme_lines,
    run_qwen_self_consistency,
    semantic_post_check,
    verify_qwen_unanswerable,
    verify_sql_candidate,
)


def _create_fixture_db(db_path: Path, with_hour: bool = True, with_categories: bool = True) -> None:
    con = sqlite3.connect(str(db_path))
    con.executescript(
        """
        CREATE TABLE orders (
            order_id TEXT,
            date TEXT,
            hour INTEGER,
            revenue REAL,
            total_payable REAL,
            discount REAL,
            shipping_fee REAL,
            status TEXT,
            staff TEXT,
            customer TEXT,
            customer_group TEXT,
            channel TEXT,
            payment_method TEXT,
            shift TEXT,
            note TEXT,
            vehicle_model TEXT,
            plate TEXT
        );
        CREATE TABLE lines (
            order_id TEXT,
            date TEXT,
            item TEXT,
            category TEXT,
            unit TEXT,
            qty REAL,
            qty_sold REAL,
            qty_base REAL,
            unit_price REAL,
            money REAL,
            revenue REAL,
            cost_price REAL,
            discount REAL,
            status TEXT,
            staff TEXT,
            active_ingredient TEXT
        );
        CREATE TABLE item_categories (
            norm_item TEXT,
            category TEXT,
            item_code TEXT
        );
        CREATE TABLE meta (
            key TEXT PRIMARY KEY,
            value TEXT
        );
        """
    )
    h1 = 10 if with_hour else None
    h2 = 14 if with_hour else None
    con.execute(
        "INSERT INTO orders VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
        ("O1", "2025-05-01", h1, 1000000, 950000, 50000, 0, "completed", "NV01", "An", "VIP", "Tai quay", "Tien mat", "Sang", "giao gap", "Wave Alpha", "59A1-12345"),
    )
    con.execute(
        "INSERT INTO orders VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
        ("O2", "2025-05-02", h2, 2000000, 2000000, 0, 0, "completed", "NV02", "Binh", "Thuong", "Zalo OA", "Chuyen khoan", "Chieu", "", "", ""),
    )
    con.execute(
        "INSERT INTO orders VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
        ("O3", "2025-05-03", h1, 500000, 500000, 0, 0, "cancel", "NV01", "Cuong", "Thuong", "Tai quay", "Tien mat", "Sang", "", "", ""),
    )
    con.execute(
        "INSERT INTO lines VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
        ("O1", "2025-05-01", "iPhone 15 Pro 128GB", "Dien thoai", "chiec", 1, 1, 1, 1000000, 1000000, 1000000, 800000, 0, "completed", "NV01", ""),
    )
    con.execute(
        "INSERT INTO lines VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
        ("O2", "2025-05-02", "iPhone 15 Pro 256GB", "Dien thoai", "chiec", 2, 2, 2, 1000000, 2000000, 2000000, 1600000, 0, "completed", "NV02", ""),
    )
    con.execute(
        "INSERT INTO lines VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
        ("O3", "2025-05-03", "iPhone 14 128GB", "Dien thoai", "chiec", 1, 1, 1, 500000, 500000, 500000, 400000, 0, "cancel", "NV01", ""),
    )
    if with_categories:
        con.execute("INSERT INTO item_categories VALUES (?,?,?)", ("iphone 15 pro 128gb", "Dien thoai", "IP15"))
    flags = {
        "has_address": False,
        "has_cancel_reason": False,
        "has_channel": True,
        "has_import": False,
        "has_inventory": False,
        "has_expiry": False,
        "has_debt": False,
        "has_cost": True,
    }
    con.execute("INSERT INTO meta VALUES ('schema_flags', ?)", (json.dumps(flags),))
    con.commit()
    con.close()


class TestPhaseBGateAndPostChecks(unittest.TestCase):
    def test_precision_gate_loso_store_and_feature_blocks(self):
        cfg = {
            "blocked_metric_store": [["ITEM_QTY", "store_bad"]],
            "metric_store_precision": {
                "REVENUE|store_low": {"n": 8, "correct": 3, "precision": 0.375, "wilson": 0.14},
                "REVENUE|store_ok": {"n": 8, "correct": 8, "precision": 1.0, "wilson": 0.68},
            },
            "blocked_metrics": ["BAD_METRIC|number"],
            "blocked_metric_features": ["PERCENT|percent|store_has_cancel=1"],
            "loso_metrics": {
                "REVENUE|number": {"n": 100, "correct": 99, "wilson": 0.94, "pass_loso_gate": True},
                "UNSTABLE|number": {"n": 20, "correct": 10, "wilson": 0.30, "pass_loso_gate": False},
            },
            "min_loso_precision": 0.60,
            "min_store_precision": 0.60,
            "min_store_n": 5,
        }
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "gate.json"
            p.write_text(json.dumps(cfg), encoding="utf-8")
            loaded = load_gate_config(p)

        ok, why = check_precision_gate("ITEM_QTY", "number", "store_bad", {}, loaded, "v16_max_pa")
        self.assertFalse(ok)
        self.assertIn("blocked_metric_store", why)

        ok, why = check_precision_gate("REVENUE", "number", "store_low", {}, loaded, "v16_max_pa")
        self.assertFalse(ok)
        self.assertIn("low_store_prec", why)

        ok, _ = check_precision_gate("REVENUE", "number", "store_ok", {}, loaded, "v16_max_pa")
        self.assertTrue(ok)

        ok, why = check_precision_gate("PERCENT", "percent", "store_ok", {"store_has_cancel": 1}, loaded, "v16_max_pa")
        self.assertFalse(ok)
        self.assertIn("blocked_feature", why)

        ok, why = check_precision_gate("UNSTABLE", "number", "store_ok", {}, loaded, "v16_max_pa")
        self.assertFalse(ok)
        self.assertIn("failed_loso", why)

        ok, why = check_precision_gate("ITEM_QTY", "number", "store_bad", {}, loaded, "v16_max_pa", no_gate=True)
        self.assertTrue(ok)
        self.assertEqual(why, "gate_off")

    def test_gate_v2_computes_loso_and_metric_store_blocks(self):
        rows = []
        for i in range(10):
            rows.append({"store": "s1", "route": "M1", "pred_type": "number", "gold_type": "number", "verdict": "correct", "feat": {"store_has_cancel": 0}})
            rows.append({"store": "s2", "route": "M1", "pred_type": "number", "gold_type": "number", "verdict": "wrong_value", "feat": {"store_has_cancel": 1}})
        for i in range(16):
            rows.append({"store": "s3", "route": "BAD_M", "pred_type": "number", "gold_type": "number", "verdict": "wrong_value" if i < 10 else "correct", "feat": {}})
        res = compute_loso_and_store_precision(rows, ["s1", "s2", "s3"])
        self.assertIn(["M1", "s2"], res["blocked_metric_store"])
        self.assertNotIn(["M1", "s1"], res["blocked_metric_store"])
        self.assertIn("BAD_M|number", res["blocked_metrics"])
        self.assertIn("M1|number|store_has_cancel=1", res["blocked_metric_features"])

    def test_semantic_post_check_all_rules(self):
        # Product % concentration must not require percent type
        ok, _, reason = semantic_post_check(
            "Tháng 7/2025 mặt hàng Otrivin 0,1% xịt mũi bán bao nhiêu chai?",
            nq("Tháng 7/2025 mặt hàng Otrivin 0,1% xịt mũi bán bao nhiêu chai?"),
            "number", 77, source="engine", metric="ITEM_QTY",
        )
        self.assertTrue(ok, reason)

        # Lookback 7 days must not trigger top-7 list expectation
        ok, _, reason = semantic_post_check(
            "7 ngày gần nhất cửa hàng bán được bao nhiêu tiền?",
            nq("7 ngày gần nhất cửa hàng bán được bao nhiêu tiền?"),
            "number", 5000000, source="engine", metric="REVENUE",
        )
        self.assertTrue(ok, reason)

        # Type mismatch rejected
        ok, _, reason = semantic_post_check(
            "Tháng 5/2025 tỷ lệ đơn huỷ là bao nhiêu %?",
            nq("Tháng 5/2025 tỷ lệ đơn huỷ là bao nhiêu %?"),
            "number", 4.5, source="qwen",
        )
        self.assertFalse(ok)
        self.assertIn("type_mismatch", reason)

        # Top-N exact length check
        q_top5 = "Top 5 mặt hàng bán chạy nhất tháng 5/2025?"
        self.assertEqual(extract_requested_top_n(q_top5), 5)
        ok, _, reason = semantic_post_check(q_top5, nq(q_top5), "list", ["A", "B", "C"], source="qwen")
        self.assertFalse(ok)
        self.assertIn("list_length_mismatch", reason)

        # Verified fewer unique items allowed only when verified_max_unique matches
        ok, _, _ = semantic_post_check(
            q_top5, nq(q_top5), "list", ["A", "B", "C"], source="qwen", verified_max_unique=3
        )
        self.assertTrue(ok)

        # Empty list for top-N rejected
        ok, _, _ = semantic_post_check(q_top5, nq(q_top5), "list", [], source="qwen")
        self.assertFalse(ok)

        # Integer count check (negative or fractional rejected, diff query allowed)
        q_cnt = "Tháng 5/2025 có bao nhiêu đơn hàng?"
        ok, _, r1 = semantic_post_check(q_cnt, nq(q_cnt), "number", -2, source="qwen")
        self.assertFalse(ok)
        self.assertIn("negative_count", r1)
        ok, _, r2 = semantic_post_check(q_cnt, nq(q_cnt), "number", 12.4, source="qwen")
        self.assertFalse(ok)
        self.assertIn("non_integer_count", r2)

        q_diff = "Tháng 3/2025 số nhập trừ số bán của thuốc A là bao nhiêu viên?"
        ok, _, r3 = semantic_post_check(q_diff, nq(q_diff), "number", -28, source="engine", metric="IMPORT_MINUS_SOLD")
        self.assertTrue(ok, r3)

        # Percent bounds [0, 100] unless growth/compare/change %
        q_share = "Doanh thu COD chiếm bao nhiêu % tổng doanh thu tháng 5/2025?"
        ok, _, _ = semantic_post_check(q_share, nq(q_share), "percent", 120.5, source="qwen")
        self.assertFalse(ok)
        ok, _, _ = semantic_post_check(q_share, nq(q_share), "percent", -5.0, source="qwen")
        self.assertFalse(ok)

        q_growth = "Doanh thu tháng 5/2025 hơn hay kém tháng trước bao nhiêu %?"
        ok, _, rg = semantic_post_check(q_growth, nq(q_growth), "percent", -12.34, source="qwen")
        self.assertTrue(ok, rg)
        ok, _, _ = semantic_post_check(q_growth, nq(q_growth), "percent", 150.0, source="qwen")
        self.assertTrue(ok)

        # Extreme magnitude and confidence threshold
        ok, _, _ = semantic_post_check("Doanh thu tháng 5/2025?", nq("Doanh thu tháng 5/2025?"), "number", 1e15, source="qwen")
        self.assertFalse(ok)
        ok, _, rc = semantic_post_check("Doanh thu tháng 5/2025?", nq("Doanh thu tháng 5/2025?"), "number", 1000000, source="qwen", confidence=0.55)
        self.assertFalse(ok)
        self.assertIn("below_confidence_threshold", rc)

    def test_suspicious_zero_relaxed_where(self):
        with tempfile.TemporaryDirectory() as td:
            db = Path(td) / "store.sqlite"
            _create_fixture_db(db)
            # Filter literal fails ("Samsung"), relaxing WHERE reveals 3,000,000 -> rejected!
            sql_miss = "SELECT COALESCE(SUM(revenue), 0) FROM lines WHERE status NOT IN ('cancel','return') AND date >= '2025-05-01' AND date <= '2025-05-31' AND FOLD(item) LIKE '%samsung%'"
            ok, _, reason = semantic_post_check(
                "Tháng 5/2025 doanh thu Samsung là bao nhiêu?",
                nq("Tháng 5/2025 doanh thu Samsung là bao nhiêu?"),
                "number", 0, source="qwen", sql_str=sql_miss, db_path=db,
            )
            self.assertFalse(ok)
            self.assertIn("relaxed_where_nonzero", reason)

            # Empty date range returns 0 -> rejected!
            sql_empty_date = "SELECT COALESCE(SUM(revenue), 0) FROM orders WHERE status NOT IN ('cancel','return') AND date >= '2026-01-01' AND date <= '2026-01-31'"
            ok, _, reason = semantic_post_check(
                "Tháng 1/2026 doanh thu bao nhiêu?",
                nq("Tháng 1/2026 doanh thu bao nhiêu?"),
                "number", 0, source="qwen", sql_str=sql_empty_date, db_path=db,
            )
            self.assertFalse(ok)
            self.assertIn("empty_date_range", reason)

            # Legitimate zero count in valid range ("hủy" for customer An) -> passes!
            sql_legit_zero = "SELECT COUNT(*) FROM orders WHERE status = 'cancel' AND date >= '2025-05-01' AND date <= '2025-05-31' AND staff = 'NV02'"
            ok, _, reason = semantic_post_check(
                "Tháng 5/2025 nhân viên NV02 có bao nhiêu đơn bị huỷ?",
                nq("Tháng 5/2025 nhân viên NV02 có bao nhiêu đơn bị huỷ?"),
                "number", 0, source="qwen", sql_str=sql_legit_zero, db_path=db,
            )
            self.assertTrue(ok, reason)

    def test_max_pa_never_runs_fallback_even_with_no_abstain_flag(self):
        with tempfile.TemporaryDirectory() as td:
            td_p = Path(td)
            norm_dir = td_p / "norm"
            data_dir = td_p / "data"
            store_dir = data_dir / "dev_test"
            norm_dir.mkdir()
            store_dir.mkdir(parents=True)
            db = norm_dir / "dev_test.sqlite"
            _create_fixture_db(db, with_hour=True)
            card = {
                "business_id": "dev_test",
                "n_orders": 3,
                "n_lines": 3,
                "date_min": "2025-05-01",
                "date_max": "2025-05-03",
                "statuses": ["completed", "cancel"],
                "staff": ["NV01", "NV02"],
                "top_items": ["iPhone 15 Pro 128GB"],
            }
            (norm_dir / "dev_test.schema.json").write_text(json.dumps(card), encoding="utf-8")
            q_file = td_p / "questions.jsonl"
            # Genuine engine-abstained question -> must remain abstain in v16_max_pa even if --no-abstain is passed
            q_rec = {
                "id": "q_guard_001",
                "business_id": "dev_test",
                "as_of_date": "2025-05-05",
                "question": "Tháng 5/2025 đơn hàng ghi chú giao gấp và tiền khách phải trả ở mức nào là trung vị?",
            }
            q_file.write_text(json.dumps(q_rec, ensure_ascii=False) + "\n", encoding="utf-8")
            out_file = td_p / "sub_max_pa.jsonl"
            log_dir = td_p / "logs"

            cmd = [
                sys.executable,
                str(REPO_ROOT / "qwen_pipeline" / "predict_hybrid.py"),
                "--data-root", str(data_dir),
                "--questions", str(q_file),
                "--norm", str(norm_dir),
                "--out", str(out_file),
                "--log-dir", str(log_dir),
                "--mode", "v16_max_pa",
                "--no-abstain",
                "--max-qwen", "0",
                "--rulebook", str(REPO_ROOT / "qwen_pipeline" / "train_rulebook.md"),
            ]
            subprocess.run(cmd, capture_output=True, text=True, check=True)
            debug_dir = out_file.parent / "debug"
            summary = json.loads((debug_dir / "summary.json").read_text(encoding="utf-8"))
            self.assertEqual(summary["fallback"], 0)
            self.assertEqual(summary["engine_ungated"], 0)
            self.assertTrue(summary["max_pa_primary"])
            lines = [json.loads(l) for l in out_file.read_text(encoding="utf-8").splitlines() if l.strip()]
            self.assertEqual(len(lines), 1)
            self.assertEqual(lines[0]["type"], "abstain")
            pq = [json.loads(l) for l in (debug_dir / "per_question.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()]
            self.assertEqual(pq[0]["source"], "abstain")


class TestPhaseCRetrievalVerifierAndSelfConsistency(unittest.TestCase):
    def test_rulebook_bm25_and_readme_retrieval(self):
        rb_path = REPO_ROOT / "public_test" / "public_test" / "rulebook.md"
        idx = RulebookIndex(rb_path)
        hits_phone = idx.retrieve("Tháng 5/2025 dòng máy nào bán chạy nhất?", top_k=4)
        self.assertTrue(any("dòng máy" in h.lower() or "gb" in h.lower() for h in hits_phone), hits_phone)

        hits_hour = idx.retrieve("Giờ nào đông khách nhất?", top_k=4)
        self.assertTrue(any("giờ" in h.lower() or "không trả lời" in h.lower() for h in hits_hour), hits_hour)

        with tempfile.TemporaryDirectory() as td:
            data_root = Path(td)
            (data_root / "store_x").mkdir()
            (data_root / "store_x" / "README.md").write_text(
                "# Store X\n- Cột `hour` không được thu thập.\n- Quy đổi 1 thùng = 24 lon.\n- Kênh bán: Tại quầy, Zalo OA.\n",
                encoding="utf-8",
            )
            rm = retrieve_readme_lines(data_root, "store_x", "Giờ cao điểm của cửa hàng là mấy giờ?")
            self.assertTrue(any("hour" in line.lower() for line in rm), rm)

    def test_rich_schema_inspection_detects_wave1_cols_and_empty(self):
        with tempfile.TemporaryDirectory() as td:
            db = Path(td) / "s.sqlite"
            _create_fixture_db(db, with_hour=False, with_categories=False)
            info = inspect_db_schema_rich(db)
            self.assertIn("hour", info["empty_cols"].get("orders", []))
            self.assertIn("item_categories", info["empty_tables"])
            for wave1_col in ("note", "vehicle_model", "plate", "customer_group", "total_payable"):
                self.assertIn(wave1_col, info["base"])
            ctx = format_schema_context(info, fq=nq("Doanh thu iPhone 15 Pro bao nhiêu?"))
            self.assertIn("matching_items_in_db", ctx)
            self.assertIn("iPhone 15 Pro", ctx)

    def test_sql_safety_and_trap_rejections(self):
        with tempfile.TemporaryDirectory() as td:
            db = Path(td) / "s.sqlite"
            _create_fixture_db(db)
            info = inspect_db_schema_rich(db)
            asof = dt.date(2025, 5, 10)

            # Reject DDL / DML / multi-statement
            v, _, _, _, err = exec_sql_safe(db, "DROP TABLE orders", typ="number")
            self.assertIsNone(v)
            self.assertIsNotNone(err)
            v, _, _, _, err = exec_sql_safe(db, "SELECT 1; SELECT 2", typ="number")
            self.assertIsNone(v)

            # Reject unaggregated multi-row scalar
            sql_multi = "SELECT revenue FROM orders WHERE status NOT IN ('cancel','return') AND date >= '2025-05-01' AND date <= '2025-05-03'"
            val, cols, rows, _, err = exec_sql_safe(db, sql_multi, typ="number")
            self.assertIsNone(err)
            ok, reason = verify_sql_candidate(sql_multi, "Doanh thu tháng 5/2025?", nq("Doanh thu tháng 5/2025?"), "number", cols, rows, val, db, info, asof)
            self.assertFalse(ok)
            self.assertIn("unaggregated_multi_row_scalar", reason)

            # Reject CASE WHEN identical branches bug
            sql_cw = "SELECT SUM(CASE WHEN unit='chiec' THEN qty_sold ELSE qty_sold END) FROM lines WHERE status NOT IN ('cancel','return') AND date >= '2025-05-01' AND date <= '2025-05-03'"
            val, cols, rows, _, err = exec_sql_safe(db, sql_cw, typ="number")
            ok, reason = verify_sql_candidate(sql_cw, "Tháng 5/2025 bán bao nhiêu chiếc?", nq("Tháng 5/2025 bán bao nhiêu chiếc?"), "number", cols, rows, val, db, info, asof)
            self.assertFalse(ok)
            self.assertEqual(reason, "case_when_identical_branches")

            # Reject mixed-grain orders JOIN lines summing o.revenue
            sql_mg = "SELECT SUM(o.revenue) FROM orders o JOIN lines l ON o.order_id = l.order_id WHERE o.status NOT IN ('cancel','return') AND o.date >= '2025-05-01' AND o.date <= '2025-05-03'"
            val, cols, rows, _, err = exec_sql_safe(db, sql_mg, typ="number")
            ok, reason = verify_sql_candidate(sql_mg, "Doanh thu tháng 5/2025?", nq("Doanh thu tháng 5/2025?"), "number", cols, rows, val, db, info, asof)
            self.assertFalse(ok)
            self.assertEqual(reason, "mixed_grain_orders_lines_sum")

            # Reject missing date filter when question has period
            sql_nodate = "SELECT SUM(revenue) FROM orders WHERE status NOT IN ('cancel','return')"
            val, cols, rows, _, _ = exec_sql_safe(db, sql_nodate, typ="number")
            ok, reason = verify_sql_candidate(sql_nodate, "Doanh thu tháng 5/2025?", nq("Doanh thu tháng 5/2025?"), "number", cols, rows, val, db, info, asof)
            self.assertFalse(ok)
            self.assertEqual(reason, "missing_date_filter")

            # Reject missing status filter on sales query
            sql_nostatus = "SELECT SUM(revenue) FROM orders WHERE date >= '2025-05-01' AND date <= '2025-05-03'"
            val, cols, rows, _, _ = exec_sql_safe(db, sql_nostatus, typ="number")
            ok, reason = verify_sql_candidate(sql_nostatus, "Doanh thu tháng 5/2025?", nq("Doanh thu tháng 5/2025?"), "number", cols, rows, val, db, info, asof)
            self.assertFalse(ok)
            self.assertEqual(reason, "missing_status_filter")

            # Reject dong_may without GB strip
            sql_dm = "SELECT item FROM lines WHERE status NOT IN ('cancel','return') AND date >= '2025-05-01' AND date <= '2025-05-03' GROUP BY item ORDER BY SUM(qty_base) DESC LIMIT 1"
            val, cols, rows, _, _ = exec_sql_safe(db, sql_dm, typ="string")
            ok, reason = verify_sql_candidate(sql_dm, "Tháng 5/2025 dòng máy nào bán chạy nhất?", nq("Tháng 5/2025 dòng máy nào bán chạy nhất?"), "string", cols, rows, val, db, info, asof)
            self.assertFalse(ok)
            self.assertEqual(reason, "dong_may_missing_gb_strip")

            # Reject missing customer_group & total_payable columns
            sql_cg = "SELECT SUM(revenue) FROM orders WHERE status NOT IN ('cancel','return') AND date >= '2025-05-01' AND date <= '2025-05-03'"
            val, cols, rows, _, _ = exec_sql_safe(db, sql_cg, typ="number")
            ok, reason = verify_sql_candidate(sql_cg, "Doanh thu nhóm khách VIP tháng 5/2025?", nq("Doanh thu nhóm khách VIP tháng 5/2025?"), "number", cols, rows, val, db, info, asof)
            self.assertFalse(ok)
            self.assertEqual(reason, "missing_customer_group_col")

            # Reject missing total_payable on "khách phải trả"
            sql_cg = "SELECT SUM(revenue) FROM orders WHERE status NOT IN ('cancel','return') AND date >= '2025-05-01' AND date <= '2025-05-03'"
            val, cols, rows, _, _ = exec_sql_safe(db, sql_cg, typ="number")
            ok, reason = verify_sql_candidate(sql_cg, "Tháng 5/2025 tổng tiền khách phải trả là bao nhiêu?", nq("Tháng 5/2025 tổng tiền khách phải trả là bao nhiêu?"), "number", cols, rows, val, db, info, asof)
            self.assertFalse(ok)
            self.assertEqual(reason, "missing_total_payable_col")

            # Reject YoY continuous date window that leaks intermediate months
            sql_yoy = "SELECT ROUND(SUM(CASE WHEN date >= '2026-05-01' THEN revenue ELSE -revenue END)*100.0/SUM(CASE WHEN date < '2026-05-01' THEN revenue END), 2) FROM orders WHERE date >= '2025-05-01' AND date <= '2026-05-31' AND status NOT IN ('cancel','return')"
            ok, reason = verify_sql_candidate(sql_yoy, "So cùng kỳ năm trước, doanh thu tháng 5/2026 tăng/giảm mấy %?", nq("So cùng kỳ năm trước, doanh thu tháng 5/2026 tăng/giảm mấy %?"), "percent", ["c"], [(10.0,)], 10.0, db, info, dt.date(2026, 7, 28))
            self.assertFalse(ok)
            self.assertEqual(reason, "disjoint_two_period_continuous_date_range")

            # Reject cancel rate that includes 'return' in numerator
            sql_cr = "SELECT ROUND(SUM(CASE WHEN status IN ('cancel','return') THEN 1.0 ELSE 0.0 END)*100.0/COUNT(*), 2) FROM orders WHERE date >= '2025-05-01' AND date <= '2025-05-03'"
            val, cols, rows, _, _ = exec_sql_safe(db, sql_cr, typ="percent")
            ok, reason = verify_sql_candidate(sql_cr, "Tỉ lệ huỷ đơn tháng 5/2025 là bao nhiêu %?", nq("Tỉ lệ huỷ đơn tháng 5/2025 là bao nhiêu %?"), "percent", cols, rows, val, db, info, asof)
            self.assertFalse(ok)
            self.assertEqual(reason, "cancel_rate_includes_return")

            # Reject walk-in "Khách lẻ" returned as top named customer
            ok, reason = verify_sql_candidate(
                "SELECT customer FROM orders WHERE status NOT IN ('cancel','return') AND date >= '2025-05-01' AND date <= '2025-05-03' GROUP BY customer ORDER BY SUM(revenue) DESC LIMIT 1",
                "Tháng 5/2025 khách nào mua nhiều nhất?", nq("Tháng 5/2025 khách nào mua nhiều nhất?"),
                "string", ["customer"], [("Khách lẻ",)], "Khách lẻ", db, info, asof,
            )
            self.assertFalse(ok)
            self.assertEqual(reason, "walk_in_customer_returned")

            # Reject missing product category filter on "nhóm X"
            ok, reason = verify_sql_candidate(
                "SELECT item FROM lines WHERE status NOT IN ('cancel','return') AND date >= '2025-05-01' AND date <= '2025-05-03' GROUP BY item ORDER BY SUM(revenue) DESC LIMIT 1",
                "Mặt hàng doanh thu cao nhất nhóm sơn tháng 5/2025?", nq("Mặt hàng doanh thu cao nhất nhóm sơn tháng 5/2025?"),
                "string", ["item"], [("iPhone 15",)], "iPhone 15", db, info, asof,
            )
            self.assertFalse(ok)
            self.assertEqual(reason, "missing_category_filter")

            # Reject missing note/reason check on reason questions
            ok, reason = verify_sql_candidate(
                "SELECT COUNT(*) FROM lines WHERE status = 'return' AND date >= '2025-05-01' AND date <= '2025-05-03'",
                "Tháng 5/2025 có mấy đơn khách trả lại vì gọi nhầm món?", nq("Tháng 5/2025 có mấy đơn khách trả lại vì gọi nhầm món?"),
                "number", ["c"], [(3,)], 3, db, info, asof,
            )
            self.assertFalse(ok)
            self.assertEqual(reason, "missing_reason_or_note_filter")

            # Reject revenue query using total_payable instead of revenue
            ok, reason = verify_sql_candidate(
                "SELECT SUM(total_payable) FROM orders WHERE status NOT IN ('cancel','return') AND date >= '2025-05-01' AND date <= '2025-05-03'",
                "Doanh thu tháng 5/2025 là bao nhiêu?", nq("Doanh thu tháng 5/2025 là bao nhiêu?"),
                "number", ["s"], [(3000000,)], 3000000, db, info, asof,
            )
            self.assertFalse(ok)
            self.assertEqual(reason, "revenue_query_uses_total_payable")

            # Reject SQL hallucination on subjective / external queries
            ok, reason = verify_sql_candidate(
                "SELECT item FROM lines WHERE status NOT IN ('cancel','return') AND date >= '2025-05-01' AND date <= '2025-05-03' GROUP BY item ORDER BY COUNT(*) DESC LIMIT 1",
                "Sản phẩm nào ngon nhất tháng 5/2025?", nq("Sản phẩm nào ngon nhất tháng 5/2025?"),
                "string", ["item"], [("iPhone 15",)], "iPhone 15", db, info, asof,
            )
            self.assertFalse(ok)
            self.assertIn("sql_for_unanswerable_question", reason)

            # Reject label strings interleaved inside numeric pair list
            ok, reason = verify_sql_candidate(
                "SELECT 'cod', 100, 'ewallet', 200 FROM orders WHERE status NOT IN ('cancel','return') AND date >= '2025-05-01' AND date <= '2025-05-03' LIMIT 1",
                "Th3/2026, dthu các đơn trả xi ô đi và các đơn trả ví điện tử lần lượt là bnhiu?",
                nq("Th3/2026, dthu các đơn trả xi ô đi và các đơn trả ví điện tử lần lượt là bnhiu?"),
                "list", ["c1", "c2", "c3", "c4"], [("cod", 100, "ewallet", 200)], ["cod", 100, "ewallet", 200], db, info, asof,
            )
            self.assertFalse(ok)
            self.assertEqual(reason, "list_expected_numbers_got_strings")

    def test_wall_clock_stopping_criteria_and_timeout(self):
        sc_past = WallClockStoppingCriteria(time.monotonic() - 0.1)
        self.assertTrue(sc_past(None, None))
        sc_future = WallClockStoppingCriteria(time.monotonic() + 5.0)
        self.assertFalse(sc_future(None, None))

        with tempfile.TemporaryDirectory() as td:
            db = Path(td) / "s.sqlite"
            _create_fixture_db(db)
            # Slow recursive CTE must be aborted cleanly by SQLite timeout/progress handler
            slow_sql = "WITH RECURSIVE cnt(x) AS (SELECT 1 UNION ALL SELECT x+1 FROM cnt WHERE x < 100000000) SELECT MAX(x) FROM cnt"
            t0 = time.monotonic()
            val, _, _, _, err = exec_sql_safe(db, slow_sql, typ="number", timeout_s=0.15)
            elapsed = time.monotonic() - t0
            self.assertIsNone(val)
            self.assertIsNotNone(err)
            self.assertLess(elapsed, 2.0)

    def test_self_consistency_short_circuit_vote_abstain_unanswerable_and_arbiter(self):
        with tempfile.TemporaryDirectory() as td:
            td_p = Path(td)
            db = td_p / "s.sqlite"
            _create_fixture_db(db, with_hour=False, with_categories=False)
            info = inspect_db_schema_rich(db)
            card = {"business_id": "s", "date_min": "2025-05-01", "date_max": "2025-05-03", "n_orders": 3, "n_lines": 3, "statuses": ["completed", "cancel"], "top_items": [], "staff": ["NV01"]}

            q_simple = {"id": "q1", "business_id": "s", "as_of_date": "2025-05-05", "question": "Doanh thu tháng 5/2025 là bao nhiêu?"}
            good_sql = json.dumps({"sql": "SELECT CAST(ROUND(SUM(revenue)) AS INTEGER) FROM orders WHERE status NOT IN ('cancel','return') AND date >= '2025-05-01' AND date <= '2025-05-03'", "type": "number"})

            # 1. Stratified short-circuit on 2/2 agreement for simple query
            calls = []
            def gen_short(msgs, idx, temp, seed, rem):
                calls.append((idx, temp, seed))
                return good_sql

            res = run_qwen_self_consistency(
                q_simple, nq(q_simple["question"]), "number", db, card, info, gen_short, n_samples=3
            )
            self.assertTrue(res["accepted"])
            self.assertTrue(res["short_circuited"])
            self.assertEqual(res["n_attempted"], 2)
            self.assertEqual(res["rec"]["answer"], 3000000)

            # 2. List query does NOT short-circuit at 2/2; takes all 3 samples
            q_list = {"id": "q2", "business_id": "s", "as_of_date": "2025-05-05", "question": "Tháng 5/2025 doanh thu tại quầy và doanh thu Zalo OA là bao nhiêu?"}
            list_sql = json.dumps({
                "sql": "SELECT COALESCE(SUM(CASE WHEN FOLD(channel) LIKE '%tai quay%' THEN revenue ELSE 0 END), 0), COALESCE(SUM(CASE WHEN FOLD(channel) LIKE '%zalo%' THEN revenue ELSE 0 END), 0) FROM orders WHERE status NOT IN ('cancel','return') AND date >= '2025-05-01' AND date <= '2025-05-03'",
                "type": "list",
            })
            res_list = run_qwen_self_consistency(
                q_list, nq(q_list["question"]), "list", db, card, info, lambda *a: list_sql, n_samples=3
            )
            self.assertTrue(res_list["accepted"])
            self.assertFalse(res_list["short_circuited"])
            self.assertEqual(res_list["n_attempted"], 3)
            self.assertEqual(res_list["rec"]["answer"], [1000000, 2000000])

            # 3. Disagreement (no >= 60% consensus) -> abstain
            disagree_outputs = [
                json.dumps({"sql": "SELECT 100 FROM orders WHERE status NOT IN ('cancel','return') AND date >= '2025-05-01' AND date <= '2025-05-03' LIMIT 1", "type": "number"}),
                json.dumps({"sql": "SELECT 200 FROM orders WHERE status NOT IN ('cancel','return') AND date >= '2025-05-01' AND date <= '2025-05-03' LIMIT 1", "type": "number"}),
                json.dumps({"sql": "SELECT 300 FROM orders WHERE status NOT IN ('cancel','return') AND date >= '2025-05-01' AND date <= '2025-05-03' LIMIT 1", "type": "number"}),
            ]
            res_dis = run_qwen_self_consistency(
                q_simple, nq(q_simple["question"]), "number", db, card, info, lambda m, idx, *r: disagree_outputs[idx], n_samples=3
            )
            self.assertFalse(res_dis["accepted"])
            self.assertEqual(res_dis["rec"]["type"], "abstain")

            # 4. Verified unanswerable vs unverified refusal
            q_peak_hr = {"id": "q3", "business_id": "s", "as_of_date": "2025-05-05", "question": "Giờ cao điểm của cửa hàng là mấy giờ?"}
            unref = json.dumps({"type": "unanswerable", "reason": "Cột hour trong bảng orders bị trống hoàn toàn."})
            res_u_ok = run_qwen_self_consistency(
                q_peak_hr, nq(q_peak_hr["question"]), "number", db, card, info, lambda *a: unref, n_samples=3
            )
            self.assertTrue(res_u_ok["accepted"])
            self.assertEqual(res_u_ok["rec"]["type"], "unanswerable")

            # Unverified refusal on answerable revenue query -> rejected!
            u_ok, u_why = verify_qwen_unanswerable(db, q_simple["question"], nq(q_simple["question"]), dt.date(2025, 5, 5), "Khong tinh duoc", info)
            self.assertFalse(u_ok)
            self.assertEqual(u_why, "unverified_unanswerable_refusal")

            # 5. Arbiter hook veto overrides accepted prediction to abstain
            res_veto = run_qwen_self_consistency(
                q_simple, nq(q_simple["question"]), "number", db, card, info,
                lambda *a: good_sql, n_samples=3,
                arbiter_hook=lambda q, rec, meta: {"veto": True, "reason": "arbiter_test"},
            )
            self.assertFalse(res_veto["accepted"])
            self.assertEqual(res_veto["rec"]["type"], "abstain")

            # 6. Batched generate_batch_fn executes samples 1..n-1 in one call for non-simple queries
            batch_calls = []
            def gen_single_once(msgs, idx, temp, seed, rem):
                self.assertEqual(idx, 0)
                return list_sql
            def gen_batch(msgs, n_ret, temp, seed, rem):
                batch_calls.append((n_ret, temp, seed))
                return [list_sql] * n_ret
            res_batched = run_qwen_self_consistency(
                q_list, nq(q_list["question"]), "list", db, card, info,
                gen_single_once, n_samples=3, generate_batch_fn=gen_batch
            )
            self.assertTrue(res_batched["accepted"])
            self.assertEqual(batch_calls, [(2, 0.3, 43)])
            self.assertEqual(res_batched["n_attempted"], 3)

    def test_public_phrasing_disambiguation_regressions(self):
        # 1. "lần lượt" COD vs e-wallet MUST infer list and reject wrong scalar number
        q_cod = "Th3/2026, dthu các đơn trả xi ô đi và các đơn trả ví điện tử lần lượt là bnhiu?"
        self.assertEqual(infer_expected_answer_type(q_cod), "list")
        ok, _, why = semantic_post_check(q_cod, nq(q_cod), "number", 123456, "list", source="engine")
        self.assertFalse(ok)
        self.assertIn("type_mismatch", why)

        # 2. Average count ("trung bình ... mấy đơn") allows non-integer float 13.5
        q_avg = "Tháng 10/2025 trung bình mỗi ngày có mấy đơn?"
        ok, _, why = semantic_post_check(q_avg, nq(q_avg), "number", 13.5, "number", source="engine")
        self.assertTrue(ok, why)

        # 3. Growth/change ("lên hay xuống") allows negative % like -6.28
        q_chg = "Doanh thu tháng 11/2025 so với tháng 10/2025 lên hay xuống bao nhiêu %?"
        ok, _, why = semantic_post_check(q_chg, nq(q_chg), "percent", -6.28, "percent", source="engine")
        self.assertTrue(ok, why)

        # 4. Phone domain "máy cũ / máy mới" stays scalar/percent instead of false list
        self.assertEqual(infer_expected_answer_type("Bỏ phụ kiện ra thì dthu máy mới th này chiếm bnhiu % tổng dthu máy?"), "percent")
        self.assertEqual(infer_expected_answer_type("Tháng 11/2025 bán máy cũ ít hơn máy mới bao nhiêu tiền?"), "number")

        # 5. Aging debt: threshold scalar vs 3-bucket split list
        self.assertEqual(infer_expected_answer_type("Đến hết 17/12/2025 tổng nợ có tuổi nợ quá 7 ngày là bao nhiêu?"), "number")
        self.assertEqual(extract_requested_top_n("Đến hết 17/12/2025 chia tiền nợ còn lại theo tuổi nợ 0–7 ngày, 8–15 ngày và trên 15 ngày, từng nhóm có bao nhiêu tiền?"), 3)

        # 6. Dialectal & typo variants on Public test
        self.assertEqual(infer_expected_answer_type("tíh tới ngày 8/5/2026, 3 khách nợ nhìu nhứt là ai, từg ngừi kòn nợ bnhiu giùm nhoa"), "table")
        self.assertEqual(infer_expected_answer_type("Tháng 10/2025 ngàynào doanh thu cao nhất?"), "date")
        self.assertEqual(infer_expected_answer_type("10/2025 dòng xe mô đem lại nhiều tiền sửa nhất?"), "string")
        self.assertEqual(infer_expected_answer_type("Dịp Tết Nguyên đán 2026 mặt hàng chi bán chạy nhất rứa?"), "string")
        self.assertEqual(infer_expected_answer_type("Dip Tet 2026 hang ban nhieu nhat la hang chi?"), "string")
        self.assertEqual(extract_requested_top_n("Th3/2026, dthu các đơn trả xi ô đi và các đơn trả ví điện tử lần lượt là bnhiu?"), 2)
        self.assertEqual(infer_expected_answer_type("Khách hàng nào mua nhiều lần nhất (đếm theo số đơn) trong tháng 9/2025?"), "string")
        self.assertEqual(infer_expected_answer_type("Những khách VIP chiếm bao nhiêu % doanh thu tháng 10/2025?"), "percent")
        self.assertEqual(infer_expected_answer_type("Doanh thu T11/2025, T12/2025, T1/2026?"), "list")
        self.assertEqual(extract_requested_top_n("Doanh thu T11/2025, T12/2025, T1/2026?"), 3)

    def test_dong_xe_and_all_zero_list_traps(self):
        from qwen_pipeline.qwen_verifier import inspect_db_schema_rich, verify_sql_candidate

        with tempfile.TemporaryDirectory() as td:
            db = Path(td) / "store.sqlite"
            _create_fixture_db(db, with_hour=True)
            info = inspect_db_schema_rich(db)

            # 1. Garage "dòng xe": querying lines.item without orders.vehicle / vehicle_model -> rejected!
            q_veh = "05/2025 dòng xe mô đem lại nhiều tiền sửa nhất?"
            bad_sql = (
                "SELECT l.item FROM lines l "
                "WHERE l.date >= '2025-05-01' AND l.date <= '2025-05-31' "
                "AND l.status != 'cancel' GROUP BY l.item ORDER BY SUM(l.revenue) DESC LIMIT 1"
            )
            ok, reason = verify_sql_candidate(bad_sql, q_veh, nq(q_veh), "string", ["item"], [("Loc gio",)], "Loc gio", db, schema_info=info)
            self.assertFalse(ok)
            self.assertEqual(reason, "dong_xe_missing_vehicle_col")

            good_sql = (
                "SELECT o.vehicle_model FROM orders o "
                "WHERE o.date >= '2025-05-01' AND o.date <= '2025-05-31' "
                "AND o.status != 'cancel' AND o.vehicle_model != '' "
                "GROUP BY o.vehicle_model ORDER BY SUM(o.revenue) DESC LIMIT 1"
            )
            ok, reason = verify_sql_candidate(good_sql, q_veh, nq(q_veh), "string", ["vehicle_model"], [("Wave Alpha",)], "Wave Alpha", db, schema_info=info)
            self.assertTrue(ok, reason)

            # Plate question must not be blocked for missing vehicle col
            q_plate = "05/2025 biển số xe nào sửa nhiều tiền nhất?"
            plate_sql = (
                "SELECT o.plate FROM orders o "
                "WHERE o.date >= '2025-05-01' AND o.date <= '2025-05-31' "
                "AND o.status != 'cancel' AND o.plate != '' "
                "GROUP BY o.plate ORDER BY SUM(o.revenue) DESC LIMIT 1"
            )
            ok, reason = verify_sql_candidate(plate_sql, q_plate, nq(q_plate), "string", ["plate"], [("59A1-12345",)], "59A1-12345", db, schema_info=info)
            self.assertTrue(ok, reason)

            # 2. All-zero numeric list via CASE WHEN mismatch -> rejected!
            q_cod = "Th5/2025, dthu các đơn trả xi ô đi và các đơn trả ví điện tử lần lượt là bnhiu?"
            bad_zero_list_sql = (
                "SELECT COALESCE(SUM(CASE WHEN FOLD(payment_method) LIKE '%xi o di%' THEN revenue ELSE 0 END), 0), "
                "COALESCE(SUM(CASE WHEN FOLD(payment_method) LIKE '%vi dien tu%' THEN revenue ELSE 0 END), 0) "
                "FROM orders WHERE date >= '2025-05-01' AND date <= '2025-05-31' AND status != 'cancel'"
            )
            ok, _, reason = semantic_post_check(
                q_cod, nq(q_cod), "list", [0, 0], "list", source="qwen", sql_str=bad_zero_list_sql, db_path=db
            )
            self.assertFalse(ok)
            self.assertIn("suspicious_all_zero_list", reason)

            # Non-zero list passes cleanly
            ok, _, reason = semantic_post_check(
                q_cod, nq(q_cod), "list", [1000000, 2000000], "list", source="qwen", sql_str=bad_zero_list_sql, db_path=db
            )
            self.assertTrue(ok, reason)

            # Legitimate cancel/return [0, 0] passes cleanly
            q_cancel_cmp = "Th5/2025 số đơn huỷ qua xi ô đi và ví điện tử lần lượt là bao nhiêu?"
            ok, _, reason = semantic_post_check(
                q_cancel_cmp, nq(q_cancel_cmp), "list", [0, 0], "list", source="qwen", sql_str=bad_zero_list_sql, db_path=db
            )
            self.assertTrue(ok, reason)

    def test_qwen_audit_k_selection_and_zero_regression_shadow_arbiter(self):
        import os
        from predict_hybrid import _answers_agree, _select_qwen_audit_ids

        qs = [
            {"id": "q_s2_b", "business_id": "store_2"},
            {"id": "q_s1_unans", "business_id": "store_1"},
            {"id": "q_s1_a", "business_id": "store_1"},
            {"id": "q_s1_b", "business_id": "store_1"},
            {"id": "q_s2_a", "business_id": "store_2"},
            {"id": "q_s3_a", "business_id": "store_3"},
        ]
        answers = {
            "q_s1_unans": {"id": "q_s1_unans", "type": "unanswerable", "reason": "no data"},
            "q_s1_a": {"id": "q_s1_a", "type": "number", "answer": 3000000},
            "q_s1_b": {"id": "q_s1_b", "type": "number", "answer": 2},
            "q_s2_a": {"id": "q_s2_a", "type": "number", "answer": 5000000},
            "q_s2_b": {"id": "q_s2_b", "type": "number", "answer": 10},
            "q_s3_a": {"id": "q_s3_a", "type": "percent", "answer": 25.0},
        }
        routes = {
            "q_s1_unans": "UNANSWERABLE",
            "q_s1_a": "REVENUE",
            "q_s1_b": "ORDER_COUNT",
            "q_s2_a": "REVENUE",
            "q_s2_b": "ORDER_COUNT",
            "q_s3_a": "PERCENT",
        }
        cards = {"store_1": {}, "store_2": {}, "store_3": {}}

        # Pass 1 picks 1 per store across distinct routes in deterministic (business_id, id) order:
        # store_1 -> q_s1_a (REVENUE), store_2 -> q_s2_b (ORDER_COUNT, since q_s2_a is also REVENUE), store_3 -> q_s3_a (PERCENT)
        sel = _select_qwen_audit_ids(qs, answers, routes, cards, 3)
        self.assertEqual(sel, ["q_s1_a", "q_s2_b", "q_s3_a"])
        self.assertEqual(_select_qwen_audit_ids(list(reversed(qs)), answers, routes, cards, 3), ["q_s1_a", "q_s2_b", "q_s3_a"])

        self.assertTrue(_answers_agree({"type": "number", "answer": 3000000}, {"type": "number", "answer": 3000000}))
        self.assertFalse(_answers_agree({"type": "number", "answer": 3000000}, {"type": "number", "answer": 1000000}))

        # End-to-end shadow-arbiter execution with 3 questions (agree, diverge, abstain) -> 0 regression on engine answers!
        with tempfile.TemporaryDirectory() as td:
            td_p = Path(td)
            norm_dir = td_p / "norm"
            data_dir = td_p / "data"
            norm_dir.mkdir()
            for sid in ("s_01", "s_02", "s_03"):
                (data_dir / sid).mkdir(parents=True)
                _create_fixture_db(norm_dir / f"{sid}.sqlite", with_hour=True)
                card = {
                    "business_id": sid,
                    "n_orders": 3,
                    "n_lines": 3,
                    "date_min": "2025-05-01",
                    "date_max": "2025-05-03",
                    "statuses": ["completed", "cancel"],
                    "staff": ["NV01", "NV02"],
                    "top_items": ["iPhone 15 Pro 128GB"],
                }
                (norm_dir / f"{sid}.schema.json").write_text(json.dumps(card), encoding="utf-8")

            q_file = td_p / "questions.jsonl"
            q_rows = [
                {"id": "qa_1", "business_id": "s_01", "as_of_date": "2025-05-05", "question": "Doanh thu tháng 5/2025 là bao nhiêu?"},
                {"id": "qa_2", "business_id": "s_02", "as_of_date": "2025-05-05", "question": "Tháng 5/2025 có bao nhiêu đơn hàng thành công?"},
                {"id": "qa_3", "business_id": "s_03", "as_of_date": "2025-05-05", "question": "Tháng 5/2025 có bao nhiêu đơn bị hủy?"},
            ]
            q_file.write_text("\n".join(json.dumps(r, ensure_ascii=False) for r in q_rows) + "\n", encoding="utf-8")
            out_file = td_p / "sub_v17.jsonl"
            log_dir = td_p / "logs"

            mock_map = {
                # qa_1 agrees with Engine (3,000,000)
                "qa_1": {"sql": "SELECT CAST(ROUND(SUM(revenue)) AS INTEGER) FROM orders WHERE status NOT IN ('cancel','return') AND date >= '2025-05-01' AND date <= '2025-05-03'", "type": "number"},
                # qa_2 diverges (returns 99 instead of 2) -> keep engine!
                "qa_2": {"sql": "SELECT 99 FROM orders WHERE status NOT IN ('cancel','return') AND date >= '2025-05-01' AND date <= '2025-05-03' LIMIT 1", "type": "number"},
                # qa_3 abstains/invalid SQL -> keep engine!
                "qa_3": {"sql": "SELECT invalid_col FROM orders", "type": "number"},
            }
            env = dict(os.environ)
            env["QWEN_MOCK_AUDIT_JSON"] = json.dumps(mock_map)
            cmd = [
                sys.executable,
                str(REPO_ROOT / "qwen_pipeline" / "predict_hybrid.py"),
                "--data-root", str(data_dir),
                "--questions", str(q_file),
                "--norm", str(norm_dir),
                "--out", str(out_file),
                "--log-dir", str(log_dir),
                "--mode", "v16_max_pa",
                "--max-qwen", "1000",
                "--qwen-audit-k", "3",
                "--rulebook", str(REPO_ROOT / "qwen_pipeline" / "train_rulebook.md"),
            ]
            subprocess.run(cmd, capture_output=True, text=True, check=True, env=env)
            debug_dir = out_file.parent / "debug"
            summary = json.loads((debug_dir / "summary.json").read_text(encoding="utf-8"))
            self.assertEqual(summary["engine"], 3)
            self.assertEqual(summary["qwen"], 0)
            self.assertEqual(summary["qwen_audited"], 3)
            self.assertEqual(summary["qwen_agreed"], 1)
            self.assertEqual(summary["abstain"], 0)

            sub_recs = {json.loads(l)["id"]: json.loads(l) for l in out_file.read_text(encoding="utf-8").splitlines() if l.strip()}
            self.assertEqual(sub_recs["qa_1"]["answer"], 3000000)
            self.assertEqual(sub_recs["qa_2"]["answer"], 2)
            self.assertEqual(sub_recs["qa_3"]["answer"], 1)

            pq_recs = {json.loads(l)["id"]: json.loads(l) for l in (debug_dir / "per_question.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()}
            self.assertEqual(pq_recs["qa_1"]["model_decision"], "qwen_arbiter_agree")
            self.assertEqual(pq_recs["qa_2"]["model_decision"], "qwen_arbiter_diverged_keep_engine")
            self.assertEqual(pq_recs["qa_3"]["model_decision"], "qwen_arbiter_abstain_keep_engine")
            for qid in ("qa_1", "qa_2", "qa_3"):
                self.assertEqual(pq_recs[qid]["source"], "engine")
                self.assertEqual(pq_recs[qid]["code"], "")
                self.assertEqual(pq_recs[qid]["output"], "")
                self.assertIsNotNone(pq_recs[qid]["qwen_meta"])

            cand_lines = [json.loads(l) for l in (debug_dir / "qwen_candidates.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()]
            self.assertEqual(len(cand_lines), 3)


if __name__ == "__main__":
    unittest.main()
