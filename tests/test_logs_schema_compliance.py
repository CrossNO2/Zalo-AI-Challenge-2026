# -*- coding: utf-8 -*-
"""Verify Guide §3.3 logs.jsonl schema compliance and config import hygiene."""
from __future__ import annotations

import json
import os
import sqlite3
import subprocess
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent


def test_config_no_import_side_effect(tmp_path: Path):
    report_dir = tmp_path / "dm_reports_lazy"
    env = dict(os.environ)
    env["DM_REPORT_DIR"] = str(report_dir)
    env["PYTHONPATH"] = str(REPO_ROOT / "engine_v5")
    proc = subprocess.run(
        [sys.executable, "-c", "import dm.config; print(dm.config.OUT)"],
        cwd=str(REPO_ROOT),
        env=env,
        capture_output=True,
        text=True,
        check=True,
    )
    assert str(report_dir) in proc.stdout
    assert not report_dir.exists()


def test_logs_jsonl_guide_33_schema(tmp_path: Path):
    norm_dir = tmp_path / "normalized"
    norm_dir.mkdir(parents=True, exist_ok=True)
    db_path = norm_dir / "biz_test.sqlite"
    con = sqlite3.connect(str(db_path))
    con.execute(
        "CREATE TABLE orders (order_id TEXT, date TEXT, revenue REAL, status TEXT, staff TEXT, customer TEXT)"
    )
    con.execute(
        "CREATE TABLE lines (order_id TEXT, date TEXT, item TEXT, qty_base REAL, qty_sold REAL, unit TEXT, revenue REAL, status TEXT, staff TEXT)"
    )
    con.execute("CREATE TABLE meta (key TEXT, value TEXT)")
    con.execute(
        "INSERT INTO orders VALUES ('o1', '2026-03-01', 150000, 'completed', 'An', 'Khach A')"
    )
    con.execute(
        "INSERT INTO lines VALUES ('o1', '2026-03-01', 'Ca phe sua', 1, 1, 'ly', 150000, 'completed', 'An')"
    )
    con.execute("INSERT INTO meta VALUES ('schema_flags', '{}')")
    con.commit()
    con.close()

    card = {
        "business_id": "biz_test",
        "date_min": "2026-03-01",
        "date_max": "2026-03-01",
        "n_orders": 1,
        "n_lines": 1,
        "statuses": ["completed"],
        "top_items": ["Ca phe sua"],
        "staff": ["An"],
    }
    (norm_dir / "biz_test.schema.json").write_text(json.dumps(card), encoding="utf-8")

    questions_path = tmp_path / "questions.jsonl"
    questions = [
        {
            "id": "q_eng",
            "business_id": "biz_test",
            "question": "Tong doanh thu ngay 2026-03-01 la bao nhieu?",
            "as_of_date": "2026-03-01",
        },
        {
            "id": "q_abs",
            "business_id": "biz_test",
            "question": "Cau hoi khong co trong du lieu xyz123?",
            "as_of_date": "2026-03-01",
        },
    ]
    questions_path.write_text(
        "\n".join(json.dumps(q, ensure_ascii=False) for q in questions) + "\n",
        encoding="utf-8",
    )

    result_dir = tmp_path / "result"
    out_path = result_dir / "submission.jsonl"
    log_dir = result_dir / "logs"

    env = dict(os.environ)
    env["ALLOW_QWEN_ACCEPT"] = "0"
    env["SKIP_QWEN_CHECK"] = "1"
    env["DM_REPORT_DIR"] = str(tmp_path / "dm_reports")

    subprocess.run(
        [
            sys.executable,
            str(REPO_ROOT / "qwen_pipeline" / "predict_hybrid.py"),
            "--data-root",
            str(tmp_path),
            "--questions",
            str(questions_path),
            "--norm",
            str(norm_dir),
            "--out",
            str(out_path),
            "--log-dir",
            str(log_dir),
            "--mode",
            "v16_max_pa",
            "--max-qwen",
            "0",
        ],
        cwd=str(REPO_ROOT),
        env=env,
        capture_output=True,
        text=True,
        check=True,
    )

    log_files = list(log_dir.iterdir())
    assert [p.name for p in log_files] == ["logs.jsonl"]
    assert (result_dir / "debug" / "summary.json").exists()

    sub_lines = [json.loads(l) for l in out_path.read_text(encoding="utf-8").splitlines() if l.strip()]
    log_lines = [json.loads(l) for l in (log_dir / "logs.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()]
    assert len(sub_lines) == 2
    assert len(log_lines) == 2

    required_keys = {"id", "answer", "elapsed_ms", "thinking", "code", "inputs", "output"}
    for sub, log in zip(sub_lines, log_lines):
        assert required_keys.issubset(log.keys())
        assert log["id"] == sub["id"]
        assert isinstance(log["answer"], dict)
        assert "type" in log["answer"]
        assert isinstance(log["elapsed_ms"], int) and log["elapsed_ms"] >= 0
        assert log["thinking"] is None or isinstance(log["thinking"], (str, list))
