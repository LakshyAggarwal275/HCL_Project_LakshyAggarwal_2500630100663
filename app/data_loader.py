"""Cached data loaders for the Streamlit Loan Intelligence dashboard."""

from __future__ import annotations

import json
import sqlite3
from typing import Any

import pandas as pd
import streamlit as st

from src.config import (
    DATABASE_PATH,
    DATA_QUALITY_LOG_CSV,
    KPIS_JSON_PATH,
    PROCESSED_LOANS_CSV,
    PUBLIC_GERMAN_CREDIT_CSV,
    RAW_SYNTHETIC_CSV,
    RECONCILIATION_CSV_PATH,
    REJECTED_LOANS_CSV,
    TEST_RESULTS_CSV_PATH,
)
from src.database import NamedSQLQuery, execute_readonly_query, load_named_queries


@st.cache_data(show_spinner=False)
def load_processed_loans() -> pd.DataFrame:
    """Load analytics-ready loan portfolio dataset."""
    df = pd.read_csv(PROCESSED_LOANS_CSV)
    df["loan_issue_date_dt"] = pd.to_datetime(df["loan_issue_date"])
    return df


@st.cache_data(show_spinner=False)
def load_raw_loans() -> pd.DataFrame:
    """Load raw synthetic loan dataset."""
    return pd.read_csv(RAW_SYNTHETIC_CSV)


@st.cache_data(show_spinner=False)
def load_rejected_loans() -> pd.DataFrame:
    """Load quarantined/rejected records with rejection reasons."""
    return pd.read_csv(REJECTED_LOANS_CSV)


@st.cache_data(show_spinner=False)
def load_quality_log() -> pd.DataFrame:
    """Load structured data-quality cleaning rule audit table."""
    return pd.read_csv(DATA_QUALITY_LOG_CSV)


@st.cache_data(show_spinner=False)
def load_public_reference() -> pd.DataFrame:
    """Load separate UCI Statlog German Credit public reference dataset if present."""
    if PUBLIC_GERMAN_CREDIT_CSV.exists():
        return pd.read_csv(PUBLIC_GERMAN_CREDIT_CSV)
    return pd.DataFrame()


@st.cache_data(show_spinner=False)
def load_kpis_json() -> dict[str, Any]:
    """Load precomputed baseline KPI summary JSON."""
    if KPIS_JSON_PATH.exists():
        return json.loads(KPIS_JSON_PATH.read_text(encoding="utf-8"))
    return {}


@st.cache_data(show_spinner=False)
def load_reconciliation_report() -> pd.DataFrame:
    """Load cross-tool reconciliation CSV."""
    if RECONCILIATION_CSV_PATH.exists():
        return pd.read_csv(RECONCILIATION_CSV_PATH)
    return pd.DataFrame()


@st.cache_data(show_spinner=False)
def load_test_results() -> pd.DataFrame:
    """Load pytest execution summary CSV."""
    if TEST_RESULTS_CSV_PATH.exists():
        return pd.read_csv(TEST_RESULTS_CSV_PATH)
    return pd.DataFrame()


@st.cache_data(show_spinner=False)
def get_named_sql_queries() -> list[NamedSQLQuery]:
    """Load named SQL queries from sql/queries.sql."""
    return load_named_queries()


@st.cache_data(show_spinner=False)
def run_cached_readonly_sql(sql_text: str) -> pd.DataFrame:
    """Execute read-only SQL query against SQLite database with caching."""
    return execute_readonly_query(sql_text, db_path=DATABASE_PATH)


@st.cache_data(show_spinner=False)
def load_sql_table_counts() -> dict[str, int]:
    """Inspect row counts across star-schema tables."""
    counts: dict[str, int] = {}
    with sqlite3.connect(f"file:{DATABASE_PATH}?mode=ro", uri=True) as conn:
        for tbl in ("FACT_LOANS", "DIM_CUSTOMER", "DIM_DATE", "DIM_LOAN_PURPOSE", "DIM_LOAN_GRADE"):
            counts[tbl] = int(pd.read_sql_query(f"SELECT COUNT(*) AS cnt FROM {tbl}", conn).iloc[0]["cnt"])
    return counts
