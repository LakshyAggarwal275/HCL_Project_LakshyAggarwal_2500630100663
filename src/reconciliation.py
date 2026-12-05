"""Cross-tool reconciliation comparing Python, SQLite SQL, Excel, and Power BI."""

from __future__ import annotations

import sqlite3
from pathlib import Path
from typing import Any

import openpyxl
import pandas as pd

from src.config import (
    DATABASE_PATH,
    EXCEL_DASHBOARD_PATH,
    INCOME_BAND_ORDER,
    PROCESSED_LOANS_CSV,
    RECONCILIATION_CSV_PATH,
    VALID_LOAN_GRADES,
    VALID_LOAN_PURPOSES,
    ensure_directories,
)
from src.kpi_calculations import calculate_portfolio_kpis, compute_grouped_metrics


def _read_excel_reconciled_values(excel_path: Path) -> dict[str, float] | None:
    """Read cached evaluated formula values from Excel if Excel calculation cache exists.

    Returns None when workbook formula cells have no cached evaluation values (i.e., Excel recalculation
    has not been executed/verified on the workbook).
    """
    if not excel_path.exists():
        return None
    try:
        wb = openpyxl.load_workbook(excel_path, data_only=True, read_only=True)
        ws_kpi = wb["KPI Summary"]
        elig_val = ws_kpi["B5"].value
        def_val = ws_kpi["B6"].value
        dr_val = ws_kpi["B7"].value
        if elig_val is None or def_val is None or dr_val is None:
            wb.close()
            return None

        vals: dict[str, float] = {
            "Total Loans": float(ws_kpi["B4"].value),
            "Total Eligible Loans": float(elig_val),
            "Total Defaulted Loans": float(def_val),
            "Overall Default Rate (%)": round(float(dr_val), 2),
        }

        ws_piv = wb["Pivot Analysis"]
        # Read Grade rows (6..12), Income rows (16..19), Purpose rows (23..29)
        for row in ws_piv.iter_rows(min_row=6, max_row=29, min_col=1, max_col=5, values_only=True):
            label, _, _, _, dr = row
            if label and dr is not None:
                vals[f"DR::{label}"] = round(float(dr), 2)
        wb.close()
        return vals
    except Exception:
        return None


def try_excel_com_recalculate(excel_path: Path = EXCEL_DASHBOARD_PATH) -> bool:
    """Attempt genuine Microsoft Excel COM recalculation so formula caches populate."""
    try:
        import win32com.client  # type: ignore
        excel = win32com.client.DispatchEx("Excel.Application")
        excel.Visible = False
        excel.DisplayAlerts = False
        wb = excel.Workbooks.Open(str(excel_path.resolve()))
        wb.RefreshAll()
        excel.CalculateFullRebuild()
        wb.Save()
        wb.Close(SaveChanges=True)
        excel.Quit()
        return True
    except Exception:
        return False


def generate_reconciliation_report(
    processed_path: Path = PROCESSED_LOANS_CSV,
    db_path: Path = DATABASE_PATH,
    excel_path: Path = EXCEL_DASHBOARD_PATH,
    output_path: Path = RECONCILIATION_CSV_PATH,
    attempt_excel_recalc: bool = False,
) -> pd.DataFrame:
    """Compare Python, SQLite SQL, Excel (if evaluated), and Power BI across all required metrics."""
    ensure_directories()
    df = pd.read_csv(processed_path)
    py_kpis = calculate_portfolio_kpis(df)
    py_grade = compute_grouped_metrics(df, "loan_grade", VALID_LOAN_GRADES).set_index("loan_grade")
    py_inc = compute_grouped_metrics(df, "income_band", INCOME_BAND_ORDER).set_index("income_band")
    py_purp = compute_grouped_metrics(df, "loan_purpose").set_index("loan_purpose")

    with sqlite3.connect(db_path) as conn:
        sql_summary = pd.read_sql_query(
            """
            SELECT
                COUNT(*) AS total_loans,
                SUM(is_eligible) AS eligible_loans,
                SUM(CASE WHEN is_eligible = 1 AND default_flag = 1 THEN 1 ELSE 0 END) AS defaulted_loans,
                ROUND(CASE WHEN SUM(is_eligible) > 0
                      THEN SUM(CASE WHEN is_eligible = 1 AND default_flag = 1 THEN 1 ELSE 0 END) * 100.0 / SUM(is_eligible)
                      ELSE 0 END, 2) AS default_rate_pct
            FROM FACT_LOANS
            """,
            conn,
        ).iloc[0]
        sql_grade = pd.read_sql_query("SELECT loan_grade, default_rate_pct FROM VW_DEFAULT_BY_GRADE", conn).set_index("loan_grade")
        sql_inc = pd.read_sql_query("SELECT income_band, default_rate_pct FROM VW_DEFAULT_BY_INCOME_BAND", conn).set_index("income_band")
        sql_purp = pd.read_sql_query("SELECT loan_purpose, default_rate_pct FROM VW_DEFAULT_BY_PURPOSE", conn).set_index("loan_purpose")

    if attempt_excel_recalc:
        try_excel_com_recalculate(excel_path)

    excel_vals = _read_excel_reconciled_values(excel_path)
    powerbi_status = "NOT CONNECTED"

    rows: list[dict[str, Any]] = []

    def add_row(metric: str, py_val: float, sql_val: float, xl_key: str, is_int: bool = False) -> None:
        diff_py_sql = round(float(py_val) - float(sql_val), 4)
        py_fmt = f"{int(py_val):,}" if is_int else f"{py_val:.2f}%"
        sql_fmt = f"{int(sql_val):,}" if is_int else f"{sql_val:.2f}%"

        if excel_vals is not None and xl_key in excel_vals:
            xl_num = excel_vals[xl_key]
            xl_fmt = f"{int(round(xl_num)):,}" if is_int else f"{xl_num:.2f}%"
            diff_xl = round(float(py_val) - float(xl_num), 4)
            all_match = (abs(diff_py_sql) < 0.01) and (abs(diff_xl) < 0.01)
            status = "MATCHED (Python = SQL = Excel; Power BI NOT CONNECTED)" if all_match else "DISCREPANCY DETECTED"
            diff_str = f"{max(abs(diff_py_sql), abs(diff_xl)):.4f}"
        else:
            xl_fmt = "NOT VERIFIED"
            status = "MATCHED (Python = SQL; Excel/Power BI NOT VERIFIED)" if abs(diff_py_sql) < 0.01 else "DISCREPANCY DETECTED"
            diff_str = f"{abs(diff_py_sql):.4f}"

        rows.append({
            "Metric": metric,
            "Python": py_fmt,
            "SQL": sql_fmt,
            "Excel": xl_fmt,
            "Power BI": powerbi_status,
            "Difference": diff_str,
            "Status": status,
        })

    add_row("Total Loans", py_kpis["total_loans"], float(sql_summary["total_loans"]), "Total Loans", is_int=True)
    add_row("Total Eligible Loans", py_kpis["eligible_loans"], float(sql_summary["eligible_loans"]), "Total Eligible Loans", is_int=True)
    add_row("Total Defaulted Loans", py_kpis["defaulted_loans"], float(sql_summary["defaulted_loans"]), "Total Defaulted Loans", is_int=True)
    add_row("Overall Default Rate (%)", py_kpis["default_rate"], float(sql_summary["default_rate_pct"]), "Overall Default Rate (%)")

    for g in VALID_LOAN_GRADES:
        add_row(
            f"Default Rate — Grade {g}",
            float(py_grade.loc[g, "default_rate"]),
            float(sql_grade.loc[g, "default_rate_pct"]),
            f"DR::{g}",
        )

    for band in INCOME_BAND_ORDER:
        add_row(
            f"Default Rate — {band}",
            float(py_inc.loc[band, "default_rate"]),
            float(sql_inc.loc[band, "default_rate_pct"]),
            f"DR::{band}",
        )

    for purp in VALID_LOAN_PURPOSES:
        add_row(
            f"Default Rate — {purp}",
            float(py_purp.loc[purp, "default_rate"]),
            float(sql_purp.loc[purp, "default_rate_pct"]),
            f"DR::{purp}",
        )

    rec_df = pd.DataFrame(rows)
    rec_df.to_csv(output_path, index=False)
    return rec_df


if __name__ == "__main__":
    rec = generate_reconciliation_report(attempt_excel_recalc=True)
    print(rec.to_string(index=False))
