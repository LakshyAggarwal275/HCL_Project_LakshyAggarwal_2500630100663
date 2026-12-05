"""Comprehensive pytest suite for Project No. 6 — Loan Intelligence (Phase P15)."""

from __future__ import annotations

import csv
import sqlite3
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from src.config import (
    ALL_VALID_LOAN_STATUSES,
    APP_BRAND_NAME,
    BASE_DIR,
    CLASS_SECTION,
    CLEAN_LOANS_CSV,
    DATABASE_PATH,
    DATASET_DETAILS_PDF_PATH,
    DOCS_DIR,
    EXCEL_DASHBOARD_PATH,
    FINAL_REPORT_PDF_PATH,
    GITHUB_REPO_URL,
    INCOME_BAND_ORDER,
    KPIS_JSON_PATH,
    MAX_VALID_CREDIT_SCORE,
    MAX_VALID_LOAN_AMOUNT,
    MIN_VALID_CREDIT_SCORE,
    MIN_VALID_LOAN_AMOUNT,
    POWERBI_DIR,
    PROCESSED_LOANS_CSV,
    PROJECT_NUMBER,
    RAW_SYNTHETIC_CSV,
    RECONCILIATION_CSV_PATH,
    REJECTED_LOANS_CSV,
    REQUIRED_RAW_COLUMNS,
    RISK_CATEGORY_ORDER,
    ROLL_NUMBER,
    SQL_DIR,
    STUDENT_NAME,
    SUBMISSION_CLEAN_CSV,
    SUBMISSION_RAW_CSV,
    TEST_RESULTS_CSV_PATH,
    VALID_LOAN_GRADES,
)
from src.data_cleaning import (
    clean_loan_dataframe,
    detect_extreme_loan_amounts,
    standardize_loan_status,
)
from src.database import execute_readonly_query, validate_readonly_sql
from src.feature_engineering import engineer_features
from src.kpi_calculations import calculate_portfolio_kpis, compute_grouped_metrics
from src.risk_scoring import classify_risk_category, compute_prospective_risk_score_series, compute_single_risk_score


@pytest.fixture(scope="session")
def clean_df() -> pd.DataFrame:
    return pd.read_csv(CLEAN_LOANS_CSV)


@pytest.fixture(scope="session")
def processed_df() -> pd.DataFrame:
    return pd.read_csv(PROCESSED_LOANS_CSV)


@pytest.fixture(scope="session")
def rejected_df() -> pd.DataFrame:
    return pd.read_csv(REJECTED_LOANS_CSV)


# 1. Unique Primary Keys & Accounting Integrity
def test_unique_primary_keys_and_row_accounting(clean_df: pd.DataFrame, rejected_df: pd.DataFrame) -> None:
    raw_df = pd.read_csv(RAW_SYNTHETIC_CSV)
    assert len(clean_df) >= 10000
    assert clean_df["loan_id"].is_unique
    assert len(clean_df) + len(rejected_df) == len(raw_df)


# 2. Required Field Completeness
def test_required_fields_complete(clean_df: pd.DataFrame, processed_df: pd.DataFrame) -> None:
    for col in REQUIRED_RAW_COLUMNS:
        assert col in clean_df.columns
        assert clean_df[col].isna().sum() == 0, f"Null found in {col}"
    for derived_col in ("income_band", "credit_score_range", "is_eligible", "risk_score", "risk_category", "loan_to_income_ratio"):
        assert derived_col in processed_df.columns
        assert processed_df[derived_col].isna().sum() == 0


# 3. Valid Value Ranges
def test_valid_value_ranges(processed_df: pd.DataFrame) -> None:
    assert processed_df["credit_score"].between(MIN_VALID_CREDIT_SCORE, MAX_VALID_CREDIT_SCORE).all()
    assert processed_df["loan_amount"].between(MIN_VALID_LOAN_AMOUNT, MAX_VALID_LOAN_AMOUNT).all()
    assert processed_df["risk_score"].between(0.0, 100.0).all()
    assert processed_df["loan_grade"].isin(VALID_LOAN_GRADES).all()
    assert processed_df["loan_status"].isin(ALL_VALID_LOAN_STATUSES).all()
    assert processed_df["risk_category"].isin(RISK_CATEGORY_ORDER).all()
    assert processed_df["income_band"].isin(INCOME_BAND_ORDER).all()


# 4. Python and SQL Totals Match
def test_python_and_sql_totals_reconcile(processed_df: pd.DataFrame) -> None:
    py_kpis = calculate_portfolio_kpis(processed_df)
    sql_df = execute_readonly_query(
        """
        SELECT
            COUNT(*) AS total_loans,
            SUM(is_eligible) AS eligible_loans,
            COUNT(DISTINCT customer_id) AS total_borrowers,
            SUM(CASE WHEN is_eligible = 1 AND default_flag = 1 THEN 1 ELSE 0 END) AS defaulted_loans,
            ROUND(SUM(loan_amount), 2) AS total_loan_amount,
            ROUND(SUM(outstanding_balance), 2) AS outstanding_balance,
            ROUND(SUM(CASE WHEN is_eligible = 1 AND default_flag = 1 THEN 1 ELSE 0 END) * 100.0 / SUM(is_eligible), 2) AS default_rate
        FROM FACT_LOANS
        """
    )
    row = sql_df.iloc[0]
    assert int(row["total_loans"]) == py_kpis["total_loans"]
    assert int(row["eligible_loans"]) == py_kpis["eligible_loans"]
    assert int(row["total_borrowers"]) == py_kpis["total_borrowers"]
    assert int(row["defaulted_loans"]) == py_kpis["defaulted_loans"]
    assert pytest.approx(float(row["total_loan_amount"]), abs=0.01) == py_kpis["total_loan_amount"]
    assert pytest.approx(float(row["outstanding_balance"]), abs=0.01) == py_kpis["outstanding_balance"]
    assert pytest.approx(float(row["default_rate"]), abs=0.01) == py_kpis["default_rate"]

    # Grade-level match
    py_grade = compute_grouped_metrics(processed_df, "loan_grade", VALID_LOAN_GRADES).set_index("loan_grade")
    sql_grade = execute_readonly_query("SELECT loan_grade, default_rate_pct FROM VW_DEFAULT_BY_GRADE").set_index("loan_grade")
    for g in VALID_LOAN_GRADES:
        assert pytest.approx(float(sql_grade.loc[g, "default_rate_pct"]), abs=0.01) == float(py_grade.loc[g, "default_rate"])


# 5. Fact and Dimension Relationships Valid
def test_star_schema_referential_integrity() -> None:
    with sqlite3.connect(DATABASE_PATH) as conn:
        orphan_cust = conn.execute("SELECT COUNT(*) FROM FACT_LOANS f LEFT JOIN DIM_CUSTOMER c ON f.customer_id = c.customer_id WHERE c.customer_id IS NULL").fetchone()[0]
        orphan_date = conn.execute("SELECT COUNT(*) FROM FACT_LOANS f LEFT JOIN DIM_DATE d ON f.date_key = d.date_key WHERE d.date_key IS NULL").fetchone()[0]
        orphan_purp = conn.execute("SELECT COUNT(*) FROM FACT_LOANS f LEFT JOIN DIM_LOAN_PURPOSE p ON f.purpose_id = p.purpose_id WHERE p.purpose_id IS NULL").fetchone()[0]
        orphan_grade = conn.execute("SELECT COUNT(*) FROM FACT_LOANS f LEFT JOIN DIM_LOAN_GRADE g ON f.grade_code = g.grade_code WHERE g.grade_code IS NULL").fetchone()[0]
    assert orphan_cust == 0
    assert orphan_date == 0
    assert orphan_purp == 0
    assert orphan_grade == 0


# 6. Default Rate Calculations Correct
def test_default_rate_calculation_exact_formula() -> None:
    toy = pd.DataFrame({
        "loan_id": ["L1", "L2", "L3", "L4"],
        "customer_id": ["C1", "C2", "C3", "C4"],
        "loan_amount": [10000.0, 10000.0, 10000.0, 10000.0],
        "credit_score": [700, 620, 610, 750],
        "outstanding_balance": [0.0, 5000.0, 6000.0, 8000.0],
        "total_payment": [11000.0, 4000.0, 3000.0, 2000.0],
        "interest_rate": [10.0, 15.0, 18.0, 9.0],
        "debt_to_income_ratio": [15.0, 25.0, 30.0, 12.0],
        "is_eligible": [1, 1, 1, 0],  # L4 is Current (excluded)
        "default_flag": [0, 1, 0, 0],
        "risk_category": ["Low Risk", "High Risk", "Moderate Risk", "Low Risk"],
    })
    kpis = calculate_portfolio_kpis(toy)
    assert kpis["total_loans"] == 4
    assert kpis["eligible_loans"] == 3
    assert kpis["defaulted_loans"] == 1
    assert kpis["default_rate"] == 33.33


# 7. Risk Classification & Zero Leakage / Fairness Verification
def test_risk_classification_and_zero_leakage(processed_df: pd.DataFrame) -> None:
    assert classify_risk_category(12.0) == "Low Risk"
    assert classify_risk_category(25.0) == "Moderate Risk"
    assert classify_risk_category(45.0) == "High Risk"
    assert classify_risk_category(65.0) == "Critical Risk"

    # Mutate outcome and demographics; prospective risk score must stay identical
    sample = processed_df.head(50).copy()
    orig_scores = compute_prospective_risk_score_series(sample)
    mutated = sample.copy()
    mutated["default_flag"] = 1 - mutated["default_flag"]
    mutated["loan_status"] = "Default"
    mutated["gender"] = "Other"
    mutated["age"] = 70
    new_scores = compute_prospective_risk_score_series(mutated)
    assert np.allclose(orig_scores, new_scores)

    single = compute_single_risk_score(780, 12.0, 120000, 15000, "A", 0, 36)
    assert single["risk_category"] == "Low Risk"


def _make_sample_raw_row(**overrides) -> dict:
    base = {
        "loan_id": "LN-TEST-1",
        "customer_id": "CUST-TEST-1",
        "age": 34,
        "gender": "Male",
        "employment_type": "Salaried",
        "annual_income": 65000.0,
        "credit_score": 710.0,
        "loan_amount": 15000.0,
        "loan_term_months": 36,
        "interest_rate": 11.5,
        "loan_purpose": "Debt Consolidation",
        "loan_grade": "B",
        "debt_to_income_ratio": 18.0,
        "existing_loans": 1,
        "home_ownership": "MORTGAGE",
        "loan_issue_date": "2024-06-15",
        "loan_status": "Fully Paid",
        "total_payment": 16500.0,
        "outstanding_balance": 0.0,
        "default_flag": 0,
    }
    base.update(overrides)
    return base


# 8. Mandatory Test Case 1: Missing Annual Income
def test_missing_annual_income_handled() -> None:
    df = pd.DataFrame([
        _make_sample_raw_row(loan_id="LN-INC-1", customer_id="C1", annual_income=60000.0),
        _make_sample_raw_row(loan_id="LN-INC-2", customer_id="C2", annual_income=np.nan),
    ])
    res = clean_loan_dataframe(df)
    assert len(res.clean_df) == 2
    row2 = res.clean_df[res.clean_df["loan_id"] == "LN-INC-2"].iloc[0]
    assert row2["annual_income"] == 60000.0
    assert int(row2["income_imputed_flag"]) == 1


# 9. Mandatory Test Case 2: Extreme Loan Amounts
def test_extreme_loan_amounts_detected() -> None:
    df = pd.DataFrame([
        _make_sample_raw_row(loan_id="LN-AMT-OK", loan_amount=20000.0),
        _make_sample_raw_row(loan_id="LN-AMT-NEG", loan_amount=-5000.0),
        _make_sample_raw_row(loan_id="LN-AMT-BIG", loan_amount=950000.0),
    ])
    mask = detect_extreme_loan_amounts(df)
    assert list(mask) == [False, True, True]
    res = clean_loan_dataframe(df)
    assert len(res.clean_df) == 1
    assert len(res.rejected_df) == 2
    assert (res.rejected_df["rejection_reason"] == "EXTREME_OR_INVALID_LOAN_AMOUNT").all()


# 10. Mandatory Test Case 3: Inconsistent Loan Status Codes
def test_inconsistent_loan_status_codes_detected() -> None:
    raw_statuses = pd.Series(["charged_off", "Paid", "curr", "UNKNOWN_CODE"])
    mapped = standardize_loan_status(raw_statuses)
    assert mapped.iloc[0] == "Charged Off"
    assert mapped.iloc[1] == "Fully Paid"
    assert mapped.iloc[2] == "Current"
    assert pd.isna(mapped.iloc[3])

    df = pd.DataFrame([
        _make_sample_raw_row(loan_id="LN-ST-1", loan_status="charged_off", default_flag=0),
        _make_sample_raw_row(loan_id="LN-ST-2", loan_status="UNKNOWN_CODE"),
    ])
    res = clean_loan_dataframe(df)
    assert len(res.clean_df) == 1
    assert res.clean_df.iloc[0]["loan_status"] == "Charged Off"
    assert int(res.clean_df.iloc[0]["default_flag"]) == 1
    assert len(res.rejected_df) == 1
    assert res.rejected_df.iloc[0]["rejection_reason"] == "UNRECOGNIZED_LOAN_STATUS"


# 11. Empty Datasets Handling
def test_empty_dataset_graceful() -> None:
    empty_raw = pd.DataFrame(columns=list(REQUIRED_RAW_COLUMNS))
    cleaned = clean_loan_dataframe(empty_raw)
    assert cleaned.clean_df.empty
    featured = engineer_features(cleaned.clean_df)
    assert featured.empty
    kpis = calculate_portfolio_kpis(featured)
    assert kpis["total_loans"] == 0
    assert kpis["default_rate"] == 0.0
    grouped = compute_grouped_metrics(featured, "loan_grade")
    assert grouped.empty


# 12. Filter Combinations & Zero Denominators
def test_filter_combinations_and_zero_denominator(processed_df: pd.DataFrame) -> None:
    active_only = processed_df[processed_df["loan_status"] == "Current"]
    assert len(active_only) > 0
    kpis = calculate_portfolio_kpis(active_only)
    assert kpis["eligible_loans"] == 0
    assert kpis["default_rate"] == 0.0

    # Non-matching filter combo
    none_df = processed_df[(processed_df["loan_grade"] == "A") & (processed_df["credit_score"] < 350)]
    assert none_df.empty
    assert calculate_portfolio_kpis(none_df)["default_rate"] == 0.0


# 13. Download File Existence
def test_required_deliverable_files_exist() -> None:
    required = [
        RAW_SYNTHETIC_CSV,
        CLEAN_LOANS_CSV,
        PROCESSED_LOANS_CSV,
        REJECTED_LOANS_CSV,
        SUBMISSION_RAW_CSV,
        SUBMISSION_CLEAN_CSV,
        DATABASE_PATH,
        KPIS_JSON_PATH,
        RECONCILIATION_CSV_PATH,
        EXCEL_DASHBOARD_PATH,
        DOCS_DIR / "data_dictionary.md",
        DOCS_DIR / "data_dictionary.xlsx",
        DOCS_DIR / "data_quality_report.md",
        DOCS_DIR / "risk_band_documentation.md",
        SQL_DIR / "schema.sql",
        SQL_DIR / "queries.sql",
        SQL_DIR / "oracle" / "01_oracle_ddl.sql",
        POWERBI_DIR / "dax_measures.dax",
        POWERBI_DIR / "theme.json",
        FINAL_REPORT_PDF_PATH,
        DATASET_DETAILS_PDF_PATH,
        BASE_DIR / "notebooks" / "loan_default_analysis.ipynb",
        BASE_DIR / "README.md",
        BASE_DIR / "setup_project.bat",
        BASE_DIR / "run_project.bat",
        DOCS_DIR / "viva_questions.md",
        DOCS_DIR / "evaluation_checklist.md",
    ]
    for p in required:
        assert p.exists(), f"Missing required deliverable: {p}"
        assert p.stat().st_size > 0, f"Empty deliverable file: {p}"


# 14. Student Configuration Verification
def test_student_configuration() -> None:
    assert STUDENT_NAME == "Lakshy Aggarwal"
    assert ROLL_NUMBER == "2500320100663"
    assert CLASS_SECTION == "CSE-22"
    assert PROJECT_NUMBER == 6
    assert APP_BRAND_NAME == "LOAN INTELLIGENCE"
    assert GITHUB_REPO_URL == "https://github.com/LakshyAggarwal275/HCL_Project_LakshyAggarwal_2500630100663"


# 15. Database Connectivity & Read-Only SQL Security Guard
def test_database_connectivity_and_readonly_sql_guard() -> None:
    for unsafe_sql in (
        "DROP TABLE FACT_LOANS;",
        "DELETE FROM FACT_LOANS WHERE 1=1;",
        "INSERT INTO DIM_LOAN_GRADE VALUES ('Z','Test',1.0);",
        "UPDATE FACT_LOANS SET default_flag = 0;",
        "SELECT * FROM FACT_LOANS; DROP TABLE FACT_LOANS;",
    ):
        ok, _ = validate_readonly_sql(unsafe_sql)
        assert not ok, f"Unsafe SQL was not blocked: {unsafe_sql}"
        with pytest.raises(ValueError):
            execute_readonly_query(unsafe_sql)

    safe_res = execute_readonly_query("SELECT COUNT(*) AS cnt FROM VW_LOAN_ANALYTICS_FULL;")
    assert int(safe_res.iloc[0]["cnt"]) == 12000


# 16. Application Startup & Multi-Page Smoke Test
def test_streamlit_application_startup() -> None:
    from streamlit.testing.v1 import AppTest

    app_path = Path(__file__).resolve().parent.parent / "app" / "streamlit_app.py"
    at = AppTest.from_file(str(app_path), default_timeout=25)
    at.run()
    assert not at.exception, f"Streamlit startup raised exception: {at.exception}"

    # Verify switching across all 12 navigation pages
    all_pages = (
        "nav_Loan Portfolio Analysis",
        "nav_Default Analysis",
        "nav_Borrower Risk Analysis",
        "nav_Income and Loan Analysis",
        "nav_Loan Purpose Analysis",
        "nav_Risk Segmentation",
        "nav_Data Quality Monitor",
        "nav_SQL Analytics",
        "nav_Dataset Explorer",
        "nav_Reports and Downloads",
        "nav_Project Information",
        "nav_Executive Overview",
    )
    for btn_key in all_pages:
        matches = [b for b in at.button if b.key == btn_key]
        assert matches, f"Navigation button missing: {btn_key}"
        matches[0].click().run()
        assert not at.exception, f"Page {btn_key} raised exception: {at.exception}"


# 17. Interactive Global Filter Reset & Mandatory Three Drill-Down Workflows
def test_filters_and_three_drilldowns_interactive() -> None:
    from streamlit.testing.v1 import AppTest

    app_path = Path(__file__).resolve().parent.parent / "app" / "streamlit_app.py"
    at = AppTest.from_file(str(app_path), default_timeout=25).run()

    # Global Filter + Reset Filters
    at.multiselect(key="_ui_grade_p1").select("E").run()
    assert at.session_state["flt_grades"] == ["E"]
    at.button(key="_btn_reset_p1").click().run()
    assert at.session_state["flt_grades"] == []
    assert at.multiselect(key="_ui_grade_p1").value == []

    # Drill-Down 1: Loan Grade -> Loan Status -> Loan Details
    at.button(key="nav_Default Analysis").click().run()
    at.selectbox(key="dd1_grade").select("D").run()
    at.selectbox(key="dd1_status").select("Charged Off").run()
    assert not at.exception

    # Drill-Down 2: Income Band -> Loan Purpose -> Loan Details
    at.button(key="nav_Income and Loan Analysis").click().run()
    at.selectbox(key="dd2_band").select("Low Income (<$35K)").run()
    at.selectbox(key="dd2_purpose").select("Small Business").run()
    assert not at.exception

    # Drill-Down 3: Risk Category -> Credit Score Range -> Loan Details
    at.button(key="nav_Risk Segmentation").click().run()
    at.selectbox(key="dd3_risk").select("High Risk").run()
    at.selectbox(key="dd3_cs").select("Fair (580-669)").run()
    assert not at.exception


# 18. PDF Hyperlink Annotation Verification
def test_pdf_reports_contain_clickable_github_annotations() -> None:
    expected_uri = GITHUB_REPO_URL.encode("ascii")
    for pdf_path in (FINAL_REPORT_PDF_PATH, DATASET_DETAILS_PDF_PATH):
        raw = pdf_path.read_bytes()
        assert b"/Subtype /Link" in raw or b"/Subtype/Link" in raw, f"Missing PDF Link annotation in {pdf_path.name}"
        assert expected_uri in raw, f"Missing GitHub URI target in {pdf_path.name}"
        assert raw.count(expected_uri) >= 2, f"Expected multiple GitHub hyperlink annotations in {pdf_path.name}"
