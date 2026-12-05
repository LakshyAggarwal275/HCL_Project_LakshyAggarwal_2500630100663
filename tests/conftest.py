"""Pytest plugin hook to write genuine test execution results to reports/test_results.csv."""

from __future__ import annotations

import csv
from datetime import datetime, timezone
from pathlib import Path

from src.config import TEST_RESULTS_CSV_PATH

_COLLECTED_RESULTS: list[dict[str, str]] = []


def pytest_runtest_logreport(report) -> None:
    if report.when == "call" or (report.when == "setup" and report.failed):
        _COLLECTED_RESULTS.append({
            "test_id": report.nodeid,
            "outcome": report.outcome.upper(),
            "duration_sec": f"{report.duration:.4f}",
            "executed_at_utc": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S"),
            "details": str(report.longreprtext).splitlines()[-1] if report.failed and report.longreprtext else "OK",
        })


def pytest_sessionfinish(session, exitstatus) -> None:
    _ = (session, exitstatus)
    if not _COLLECTED_RESULTS:
        return
    TEST_RESULTS_CSV_PATH.parent.mkdir(parents=True, exist_ok=True)
    with TEST_RESULTS_CSV_PATH.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(
            f,
            fieldnames=["test_id", "outcome", "duration_sec", "executed_at_utc", "details"],
        )
        writer.writeheader()
        writer.writerows(_COLLECTED_RESULTS)
