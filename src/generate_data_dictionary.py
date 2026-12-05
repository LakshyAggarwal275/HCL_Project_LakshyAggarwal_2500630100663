"""Automated Data Dictionary generator inspecting actual CSVs and SQLite tables."""

from __future__ import annotations

import sqlite3
from pathlib import Path
from typing import Any

import openpyxl
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter
import pandas as pd

from src.config import (
    DATABASE_PATH,
    DOCS_DIR,
    PALETTE,
    PROCESSED_LOANS_CSV,
    RAW_SYNTHETIC_CSV,
    ensure_directories,
)

COLUMN_METADATA: dict[str, dict[str, str]] = {
    "loan_id": {
        "desc": "Unique primary identifier assigned to each retail loan account.",
        "valid": "Pattern LN-000001..LN-012130; unique in clean tables",
        "units": "Identifier",
        "calc": "Source primary key",
    },
    "customer_id": {
        "desc": "Unique borrower identifier linking loans to customer demographic profile.",
        "valid": "Pattern CUST-00001..CUST-08600",
        "units": "Identifier",
        "calc": "Foreign key to DIM_CUSTOMER",
    },
    "age": {
        "desc": "Borrower age in completed years.",
        "valid": "21 to 75",
        "units": "Years",
        "calc": "Reported borrower attribute",
    },
    "gender": {
        "desc": "Borrower gender classification (excluded from prospective risk scoring).",
        "valid": "Male, Female, Other",
        "units": "Category",
        "calc": "Standardized during cleaning (DQ-02)",
    },
    "employment_type": {
        "desc": "Primary employment arrangement of the borrower.",
        "valid": "Salaried, Self-Employed, Business Owner, Contract, Freelancer",
        "units": "Category",
        "calc": "Standardized during cleaning (DQ-02)",
    },
    "annual_income": {
        "desc": "Verified or imputed gross annual borrower income.",
        "valid": "> 0 USD",
        "units": "USD ($)",
        "calc": "Missing rows imputed via customer or employment_type median (DQ-07)",
    },
    "credit_score": {
        "desc": "Borrower credit bureau score (FICO-equivalent scale).",
        "valid": "300 to 850 (clean); out-of-bounds quarantined",
        "units": "Score Points",
        "calc": "Validated in [300, 850] (DQ-06)",
    },
    "loan_amount": {
        "desc": "Principal loan amount requested and funded at origination.",
        "valid": "$500.00 to $100,000.00 (clean)",
        "units": "USD ($)",
        "calc": "Out-of-range values quarantined (DQ-05)",
    },
    "loan_term_months": {
        "desc": "Contractual repayment duration of the loan.",
        "valid": "12, 24, 36, 48, 60",
        "units": "Months",
        "calc": "Source contractual term",
    },
    "interest_rate": {
        "desc": "Annual contractual interest rate charged on the loan.",
        "valid": "5.00% to 35.00%",
        "units": "Percent (%)",
        "calc": "Priced by grade tier with risk spread",
    },
    "loan_purpose": {
        "desc": "Declared borrowing purpose at loan application.",
        "valid": "Debt Consolidation, Home Improvement, Small Business, Education, Medical, Personal, Auto",
        "units": "Category",
        "calc": "Standardized during cleaning (DQ-02)",
    },
    "loan_grade": {
        "desc": "Assigned credit grade reflecting underwriting quality.",
        "valid": "A, B, C, D, E, F, G",
        "units": "Grade",
        "calc": "Missing grades imputed deterministically from credit_score (DQ-08)",
    },
    "debt_to_income_ratio": {
        "desc": "Ratio of borrower monthly debt obligations to monthly gross income.",
        "valid": "0.00% to 45.00%",
        "units": "Percent (%)",
        "calc": "Monthly Debt / Monthly Income * 100",
    },
    "existing_loans": {
        "desc": "Count of active open credit accounts held by borrower at origination.",
        "valid": "0 to 6",
        "units": "Count",
        "calc": "Credit bureau tradeline count",
    },
    "home_ownership": {
        "desc": "Borrower residential housing tenure status.",
        "valid": "MORTGAGE, RENT, OWN, OTHER",
        "units": "Category",
        "calc": "Standardized uppercase (DQ-02)",
    },
    "loan_issue_date": {
        "desc": "Origination date when loan funds were disbursed.",
        "valid": "2023-01-01 to 2025-12-31 (ISO YYYY-MM-DD)",
        "units": "Date",
        "calc": "Parsed from multi-format strings to YYYY-MM-DD (DQ-04A)",
    },
    "loan_status": {
        "desc": "Current or final performance state of the loan.",
        "valid": "Fully Paid, Current, Charged Off, Default, Late (31-120 days), In Grace Period",
        "units": "Status",
        "calc": "Aliases normalized; garbage codes quarantined (DQ-03A/B)",
    },
    "total_payment": {
        "desc": "Cumulative principal and interest payments collected to date.",
        "valid": ">= 0.00 USD",
        "units": "USD ($)",
        "calc": "Cumulative borrower repayments",
    },
    "outstanding_balance": {
        "desc": "Remaining unpaid principal balance at reporting snapshot.",
        "valid": ">= 0.00 USD (0 for Fully Paid)",
        "units": "USD ($)",
        "calc": "Unpaid principal balance",
    },
    "default_flag": {
        "desc": "Binary indicator denoting default outcome (1 = Charged Off or Default).",
        "valid": "0 or 1",
        "units": "Binary Flag",
        "calc": "1 if loan_status IN ('Charged Off', 'Default') else 0 (DQ-09)",
    },
    "income_imputed_flag": {
        "desc": "Audit flag marking records whose annual_income was imputed during cleaning.",
        "valid": "0 or 1",
        "units": "Binary Flag",
        "calc": "1 if raw annual_income was null/non-positive else 0",
    },
    "grade_imputed_flag": {
        "desc": "Audit flag marking records whose loan_grade was derived during cleaning.",
        "valid": "0 or 1",
        "units": "Binary Flag",
        "calc": "1 if raw loan_grade was missing/blank else 0",
    },
    "default_flag_corrected": {
        "desc": "Audit flag marking records where raw default_flag conflicted with loan_status.",
        "valid": "0 or 1",
        "units": "Binary Flag",
        "calc": "1 if raw default_flag != canonical default_flag else 0",
    },
    "loan_to_income_ratio": {
        "desc": "Loan affordability ratio comparing principal to annual income.",
        "valid": ">= 0.0000",
        "units": "Ratio",
        "calc": "loan_amount / annual_income",
    },
    "income_band": {
        "desc": "Categorical annual income bracket for segmented default analysis.",
        "valid": "Low Income (<$35K), Lower-Middle ($35K-$60K), Upper-Middle ($60K-$100K), High Income ($100K+)",
        "units": "Band",
        "calc": "Binned from annual_income",
    },
    "credit_score_range": {
        "desc": "Standardized FICO-style credit quality bracket.",
        "valid": "Poor (300-579), Fair (580-669), Good (670-739), Very Good (740-799), Excellent (800-850)",
        "units": "Band",
        "calc": "Binned from credit_score",
    },
    "is_eligible": {
        "desc": "Eligibility flag identifying matured loans included in Default Rate denominator.",
        "valid": "0 or 1",
        "units": "Binary Flag",
        "calc": "1 if loan_status IN ('Fully Paid', 'Charged Off', 'Default') else 0",
    },
    "issue_year": {
        "desc": "Four-digit calendar year of loan origination.",
        "valid": "2023, 2024, 2025",
        "units": "Year",
        "calc": "YEAR(loan_issue_date)",
    },
    "issue_month_num": {
        "desc": "Numeric calendar month (1–12) of loan origination.",
        "valid": "1 to 12",
        "units": "Month",
        "calc": "MONTH(loan_issue_date)",
    },
    "issue_year_month": {
        "desc": "Year-month period string used for monthly time-series trend analysis.",
        "valid": "YYYY-MM (2023-01..2025-12)",
        "units": "Period",
        "calc": "FORMAT(loan_issue_date, 'YYYY-MM')",
    },
    "issue_quarter": {
        "desc": "Calendar year and quarter label.",
        "valid": "YYYY-Q1..YYYY-Q4",
        "units": "Period",
        "calc": "CONCAT(issue_year, '-Q', QUARTER(loan_issue_date))",
    },
    "risk_score": {
        "desc": "Prospective underwriting risk score (higher = higher risk; excludes outcomes & demographics).",
        "valid": "0.00 to 100.00",
        "units": "Score Points",
        "calc": "Credit(40) + DTI(25) + LTI(15) + Grade(12) + DebtLoad/Term(8)",
    },
    "risk_category": {
        "desc": "Four-tier prospective risk classification derived from risk_score.",
        "valid": "Low Risk, Moderate Risk, High Risk, Critical Risk",
        "units": "Risk Tier",
        "calc": "<25 Low, 25-44.99 Moderate, 45-64.99 High, >=65 Critical",
    },
    "date_key": {
        "desc": "Surrogate integer date key (YYYYMMDD) linking FACT_LOANS to DIM_DATE.",
        "valid": "20230101 to 20251231",
        "units": "Key",
        "calc": "CAST(FORMAT(loan_issue_date, 'YYYYMMDD') AS INT)",
    },
    "full_date": {
        "desc": "ISO calendar date corresponding to date_key.",
        "valid": "YYYY-MM-DD",
        "units": "Date",
        "calc": "Unique loan_issue_date",
    },
    "month_name": {
        "desc": "Full English calendar month name.",
        "valid": "January..December",
        "units": "Text",
        "calc": "Derived from full_date",
    },
    "purpose_id": {
        "desc": "Surrogate integer primary key for DIM_LOAN_PURPOSE.",
        "valid": "1 to 7",
        "units": "Key",
        "calc": "Sequential integer ID per distinct loan_purpose",
    },
    "purpose_category": {
        "desc": "Higher-level grouping of retail vs. commercial loan purposes.",
        "valid": "Debt Restructuring, Property & Asset, Commercial, Human Capital, Personal Welfare, Personal Consumption, Vehicle & Mobility",
        "units": "Category",
        "calc": "Mapped from loan_purpose",
    },
    "grade_code": {
        "desc": "Primary key credit grade identifier (A-G) in DIM_LOAN_GRADE.",
        "valid": "A, B, C, D, E, F, G",
        "units": "Grade",
        "calc": "Matches loan_grade",
    },
    "grade_tier": {
        "desc": "Descriptive credit tier label for each loan grade.",
        "valid": "Prime, Near-Prime, Standard, Sub-Standard, Elevated Risk, High Risk, Speculative",
        "units": "Category",
        "calc": "Mapped from grade_code",
    },
    "grade_risk_weight": {
        "desc": "Points contributed by loan grade to prospective risk_score.",
        "valid": "1.0 to 12.0",
        "units": "Points",
        "calc": "Fixed underwriting lookup table",
    },
}


def _collect_table_entries(table_name: str, df: pd.DataFrame, dtype_override: dict[str, str] | None = None) -> list[dict[str, Any]]:
    """Inspect real DataFrame columns, types, non-null state, and sample values."""
    rows: list[dict[str, Any]] = []
    for col in df.columns:
        meta = COLUMN_METADATA.get(col, {})
        non_null = df[col].dropna()
        example = str(non_null.iloc[0]) if len(non_null) > 0 else "NULL"
        null_count = int(df[col].isna().sum())
        nullability = f"Nullable ({null_count:,} nulls)" if null_count > 0 else "NOT NULL"
        dtype_str = dtype_override.get(col, str(df[col].dtype)) if dtype_override else str(df[col].dtype)
        rows.append({
            "Table": table_name,
            "Column": col,
            "Data type": dtype_str,
            "Description": meta.get("desc", f"Column {col} in {table_name}"),
            "Example": example,
            "Valid values": meta.get("valid", "Observed dataset domain"),
            "Nullability": nullability,
            "Units": meta.get("units", "N/A"),
            "Calculation rules": meta.get("calc", "Direct field"),
        })
    return rows


def generate_data_dictionary(
    raw_path: Path = RAW_SYNTHETIC_CSV,
    processed_path: Path = PROCESSED_LOANS_CSV,
    db_path: Path = DATABASE_PATH,
    md_out: Path = DOCS_DIR / "data_dictionary.md",
    xlsx_out: Path = DOCS_DIR / "data_dictionary.xlsx",
) -> pd.DataFrame:
    """Inspect actual CSVs and SQLite tables to generate docs/data_dictionary.md and .xlsx."""
    ensure_directories()
    entries: list[dict[str, Any]] = []

    raw_df = pd.read_csv(raw_path)
    entries.extend(_collect_table_entries("raw_synthetic_loans (CSV)", raw_df))

    proc_df = pd.read_csv(processed_path)
    entries.extend(_collect_table_entries("loans_analytics_ready (CSV)", proc_df))

    with sqlite3.connect(db_path) as conn:
        for table in ("FACT_LOANS", "DIM_CUSTOMER", "DIM_DATE", "DIM_LOAN_PURPOSE", "DIM_LOAN_GRADE"):
            pragma = pd.read_sql_query(f"PRAGMA table_info({table});", conn)
            sql_types = dict(zip(pragma["name"], pragma["type"]))
            tbl_df = pd.read_sql_query(f"SELECT * FROM {table} LIMIT 500;", conn)
            entries.extend(_collect_table_entries(f"{table} (SQLite/Oracle)", tbl_df, dtype_override=sql_types))

    dict_df = pd.DataFrame(entries)

    # Save Markdown
    md_lines = [
        "# Automated Data Dictionary (Phase P5)",
        "**Project No. 6 — Loan Default Analysis and Risk Dashboard (`LOAN INTELLIGENCE`)**",
        "**Submitted by Lakshy Aggarwal** | Roll No: `2500320100663` | Class: `CSE-22`",
        "",
        "> Automatically generated by inspecting actual column schemas, SQL types, null counts, and observed sample records from `loans_raw_synthetic.csv`, `loans_analytics_ready.csv`, and the SQLite star-schema tables.",
        "",
    ]

    for tbl_name, grp in dict_df.groupby("Table", sort=False):
        md_lines.extend([
            f"## Table: `{tbl_name}`",
            "",
            "| Column | Data type | Description | Example | Valid values | Nullability | Units | Calculation rules |",
            "| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |",
        ])
        for _, r in grp.iterrows():
            md_lines.append(
                f"| `{r['Column']}` | `{r['Data type']}` | {r['Description']} | `{r['Example']}` | {r['Valid values']} | {r['Nullability']} | {r['Units']} | {r['Calculation rules']} |"
            )
        md_lines.append("")

    md_out.write_text("\n".join(md_lines), encoding="utf-8")

    # Save styled Excel workbook
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Data_Dictionary"

    navy_fill = PatternFill(start_color=PALETTE["primary_navy"].lstrip("#"), end_color=PALETTE["primary_navy"].lstrip("#"), fill_type="solid")
    alt_fill = PatternFill(start_color="F8FAFC", end_color="F8FAFC", fill_type="solid")
    header_font = Font(name="Calibri", size=11, bold=True, color="FFFFFF")
    body_font = Font(name="Calibri", size=10, color="0F172A")
    thin_border = Border(
        left=Side(style="thin", color="CBD5E1"),
        right=Side(style="thin", color="CBD5E1"),
        top=Side(style="thin", color="CBD5E1"),
        bottom=Side(style="thin", color="CBD5E1"),
    )

    ws.append(list(dict_df.columns))
    for col_idx in range(1, len(dict_df.columns) + 1):
        cell = ws.cell(row=1, column=col_idx)
        cell.fill = navy_fill
        cell.font = header_font
        cell.alignment = Alignment(horizontal="left", vertical="center", wrap_text=True)
        cell.border = thin_border

    for row_idx, row in enumerate(dict_df.itertuples(index=False), start=2):
        ws.append(list(row))
        for col_idx in range(1, len(dict_df.columns) + 1):
            cell = ws.cell(row=row_idx, column=col_idx)
            cell.font = body_font
            cell.border = thin_border
            cell.alignment = Alignment(horizontal="left", vertical="top", wrap_text=True)
            if row_idx % 2 == 0:
                cell.fill = alt_fill

    col_widths = [26, 24, 14, 46, 20, 38, 22, 14, 44]
    for idx, w in enumerate(col_widths, start=1):
        ws.column_dimensions[get_column_letter(idx)].width = w

    ws.freeze_panes = "A2"
    ws.auto_filter.ref = f"A1:{get_column_letter(len(dict_df.columns))}{len(dict_df) + 1}"
    wb.save(xlsx_out)
    return dict_df


if __name__ == "__main__":
    out_df = generate_data_dictionary()
    print(f"Data dictionary rows generated: {len(out_df)}")
