"""Page 12 — Reports and Downloads."""

from __future__ import annotations

import pandas as pd
import streamlit as st

from app.components import render_download_card, render_page_header, render_section_header
from src.config import (
    DATASET_DETAILS_PDF_PATH,
    DATA_QUALITY_LOG_CSV,
    DOCS_DIR,
    EXCEL_DASHBOARD_PATH,
    FINAL_REPORT_PDF_PATH,
    POWERBI_DIR,
    RECONCILIATION_CSV_PATH,
    SQL_DIR,
    SUBMISSION_CLEAN_CSV,
    SUBMISSION_RAW_CSV,
    TEST_RESULTS_CSV_PATH,
)


def render(_df_clean: pd.DataFrame) -> None:
    """Render Reports and Downloads page with working verified file downloads."""
    render_page_header(
        title="Reports and Downloads",
        subtitle="Download verified PDF reports, Excel workbook, cleaned & raw datasets, SQL scripts, Data Dictionary, QA logs, and Power BI assets.",
        dataset_source="Project Deliverables Package",
        active_filter_count=0,
    )

    render_section_header("Academic PDF Reports & Business Intelligence Workbooks")
    c1, c2, c3 = st.columns(3, gap="medium")
    with c1:
        render_download_card(
            "Final Project Report (PDF)",
            "Comprehensive A4 technical & academic report with charts, screenshots, SQL/Python results, and methodology.",
            FINAL_REPORT_PDF_PATH, "application/pdf", "Download Final Report PDF", "dl_final_pdf",
        )
    with c2:
        render_download_card(
            "Dataset Details Report (PDF)",
            "Statistical summary, column schema, cleaning rules, sample records, and limitations.",
            DATASET_DETAILS_PDF_PATH, "application/pdf", "Download Dataset Report PDF", "dl_ds_pdf",
        )
    with c3:
        render_download_card(
            "Excel Analytics Dashboard (.xlsx)",
            "6-sheet formula-driven workbook with KPI Summary, Pivot Analysis tables, charts, and Data Quality audit.",
            EXCEL_DASHBOARD_PATH, "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            "Download Excel Dashboard", "dl_excel_wb",
        )

    render_section_header("Datasets & Data Dictionary")
    d1, d2, d3 = st.columns(3, gap="medium")
    with d1:
        render_download_card(
            "Raw Loan Dataset (CSV)",
            "Student submission raw dataset with 12,250 rows including injected controlled defects.",
            SUBMISSION_RAW_CSV, "text/csv", "Download Raw CSV", "dl_raw_sub",
        )
    with d2:
        render_download_card(
            "Cleaned Loan Dataset (CSV)",
            "Student submission cleaned & analytics-ready portfolio (12,000 validated loans).",
            SUBMISSION_CLEAN_CSV, "text/csv", "Download Cleaned CSV", "dl_clean_sub",
        )
    with d3:
        render_download_card(
            "Data Dictionary (.xlsx)",
            "Automatically inspected column inventory across CSVs and all 5 star-schema tables.",
            DOCS_DIR / "data_dictionary.xlsx", "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            "Download Data Dictionary", "dl_dict_xlsx",
        )

    render_section_header("Verification Logs, Reconciliation & Technical Scripts")
    v1, v2, v3 = st.columns(3, gap="medium")
    with v1:
        render_download_card(
            "Data Quality Report (Markdown)",
            "Plain-English summary of all 9 cleaning rules, before/after samples, and quarantine counts.",
            DOCS_DIR / "data_quality_report.md", "text/markdown", "Download Data Quality MD", "dl_dq_md",
        )
        render_download_card(
            "Data Quality Audit Log (CSV)",
            "Machine-readable rule-by-rule cleaning counts.",
            DATA_QUALITY_LOG_CSV, "text/csv", "Download DQ Log CSV", "dl_dq_csv",
        )
    with v2:
        render_download_card(
            "Automated Test Results (CSV)",
            "Actual pytest verification results covering integrity, edge cases, and reconciliation.",
            TEST_RESULTS_CSV_PATH, "text/csv", "Download Test Results CSV", "dl_test_csv",
        )
        render_download_card(
            "Cross-Tool Reconciliation (CSV)",
            "Python vs. SQL vs. Excel vs. Power BI metric verification report.",
            RECONCILIATION_CSV_PATH, "text/csv", "Download Reconciliation CSV", "dl_recon_csv",
        )
    with v3:
        render_download_card(
            "SQLite Star Schema & Queries",
            "Star-schema analytical SQL query suite (Q1–Q10) for SQLite 3.",
            SQL_DIR / "queries.sql", "text/plain", "Download SQL Queries", "dl_sql_q",
        )
        render_download_card(
            "Oracle 19c SQL Package",
            "Oracle SQL 19c-compatible DDL script with constraints and indexes.",
            SQL_DIR / "oracle" / "01_oracle_ddl.sql", "text/plain", "Download Oracle DDL", "dl_ora_ddl",
        )

    render_section_header("Power BI Resources")
    p1, p2, p3 = st.columns(3, gap="medium")
    with p1:
        render_download_card(
            "Power BI DAX Measures (.dax)",
            "All 14 standardized DAX measures including Eligible Loans & Default Rate (%).",
            POWERBI_DIR / "dax_measures.dax", "text/plain", "Download DAX Measures", "dl_pbi_dax",
        )
    with p2:
        render_download_card(
            "Power BI Design Theme (.json)",
            "JSON theme matching Navy/Teal/Blue fintech palette.",
            POWERBI_DIR / "theme.json", "application/json", "Download Theme JSON", "dl_pbi_theme",
        )
    with p3:
        render_download_card(
            "Power BI Report Setup Guide (.md)",
            "4-page layout spec, slicer blueprint, and drill-through instructions.",
            POWERBI_DIR / "setup_guide.md", "text/markdown", "Download Power BI Guide", "dl_pbi_guide",
        )
