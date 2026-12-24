"""Centralized configuration, student metadata, analytical rules, and palette definitions."""

from __future__ import annotations

from pathlib import Path
from typing import Final

# ==============================================================================
# DIRECTORY STRUCTURE
# ==============================================================================
BASE_DIR: Final[Path] = Path(__file__).resolve().parent.parent

DATA_DIR: Final[Path] = BASE_DIR / "data"
RAW_DATA_DIR: Final[Path] = DATA_DIR / "raw"
PUBLIC_REF_DATA_DIR: Final[Path] = RAW_DATA_DIR / "public_reference"
CLEAN_DATA_DIR: Final[Path] = DATA_DIR / "clean"
PROCESSED_DATA_DIR: Final[Path] = DATA_DIR / "processed"
REJECTED_DATA_DIR: Final[Path] = DATA_DIR / "rejected"
DATA_REPORTS_DIR: Final[Path] = DATA_DIR / "reports"

DATABASE_DIR: Final[Path] = BASE_DIR / "database"
DATABASE_PATH: Final[Path] = DATABASE_DIR / "loan_analytics.db"

SQL_DIR: Final[Path] = BASE_DIR / "sql"
ORACLE_SQL_DIR: Final[Path] = SQL_DIR / "oracle"
SQL_VIEWS_DIR: Final[Path] = SQL_DIR / "views"

POWERBI_DIR: Final[Path] = BASE_DIR / "powerbi"
POWERBI_DATASETS_DIR: Final[Path] = POWERBI_DIR / "datasets"

EXCEL_DIR: Final[Path] = BASE_DIR / "excel"
EXCEL_DASHBOARD_PATH: Final[Path] = EXCEL_DIR / "loan_analysis_dashboard.xlsx"

REPORTS_DIR: Final[Path] = BASE_DIR / "reports"
DOCS_DIR: Final[Path] = BASE_DIR / "docs"
ASSETS_DIR: Final[Path] = BASE_DIR / "assets"
ICONS_DIR: Final[Path] = ASSETS_DIR / "icons"
CHARTS_DIR: Final[Path] = ASSETS_DIR / "charts"
DIAGRAMS_DIR: Final[Path] = ASSETS_DIR / "diagrams"
SCREENSHOTS_DIR: Final[Path] = ASSETS_DIR / "screenshots"
SUBMISSION_DATA_DIR: Final[Path] = BASE_DIR / "submission_data"

# ==============================================================================
# DATA FILE PATHS
# ==============================================================================
RAW_SYNTHETIC_CSV: Final[Path] = RAW_DATA_DIR / "loans_raw_synthetic.csv"
PUBLIC_GERMAN_CREDIT_CSV: Final[Path] = PUBLIC_REF_DATA_DIR / "german_credit_public_reference.csv"
CLEAN_LOANS_CSV: Final[Path] = CLEAN_DATA_DIR / "loans_clean.csv"
PROCESSED_LOANS_CSV: Final[Path] = PROCESSED_DATA_DIR / "loans_analytics_ready.csv"
REJECTED_LOANS_CSV: Final[Path] = REJECTED_DATA_DIR / "rejected_loans.csv"
DATA_QUALITY_LOG_CSV: Final[Path] = DATA_REPORTS_DIR / "data_quality_log.csv"

SUBMISSION_RAW_CSV: Final[Path] = SUBMISSION_DATA_DIR / "Lakshy_Loan_Default_Dataset.csv"
SUBMISSION_CLEAN_CSV: Final[Path] = SUBMISSION_DATA_DIR / "Lakshy_Loan_Default_Cleaned_Dataset.csv"

KPIS_JSON_PATH: Final[Path] = REPORTS_DIR / "kpis.json"
RECONCILIATION_CSV_PATH: Final[Path] = REPORTS_DIR / "reconciliation_report.csv"
TEST_RESULTS_CSV_PATH: Final[Path] = REPORTS_DIR / "test_results.csv"
FINAL_REPORT_PDF_PATH: Final[Path] = REPORTS_DIR / "Loan_Default_Analysis_Report.pdf"
DATASET_DETAILS_PDF_PATH: Final[Path] = REPORTS_DIR / "Dataset_Details_Report.pdf"

# ==============================================================================
# STUDENT & PROJECT METADATA (SECTION A — CENTRALIZED)
# ==============================================================================
STUDENT_INFO: Final[dict[str, str | int]] = {
    "student_name": "Lakshy Aggarwal",
    "roll_number": "2500320100663",
    "class_section": "CSE-22",
    "academic_level": "B.Tech 2nd Year CSE",
    "project_number": 6,
    "project_title": "Loan Default Analysis and Risk Dashboard",
    "domain": "Banking and Finance",
    "evaluation_institution": "HCLTech Career Shaper",
    "github_username": "LakshyAggarwal275",
    "github_repo_url": "https://github.com/LakshyAggarwal275/HCL_Project_LakshyAggarwal_2500630100663",
    "app_brand_name": "LOAN INTELLIGENCE",
    "app_subtitle": "Credit Risk & Portfolio Analytics",
    "academic_attribution": "Submitted by Lakshy Aggarwal",
    "zip_package_name": "Lakshy_Aggarwal_2500320100663_CSE22_HCL_Project06.zip",
}

STUDENT_NAME: Final[str] = str(STUDENT_INFO["student_name"])
ROLL_NUMBER: Final[str] = str(STUDENT_INFO["roll_number"])
CLASS_SECTION: Final[str] = str(STUDENT_INFO["class_section"])
ACADEMIC_LEVEL: Final[str] = str(STUDENT_INFO["academic_level"])
PROJECT_NUMBER: Final[int] = int(STUDENT_INFO["project_number"])
PROJECT_TITLE: Final[str] = str(STUDENT_INFO["project_title"])
DOMAIN: Final[str] = str(STUDENT_INFO["domain"])
EVALUATION_INSTITUTION: Final[str] = str(STUDENT_INFO["evaluation_institution"])
GITHUB_USERNAME: Final[str] = str(STUDENT_INFO["github_username"])
GITHUB_REPO_URL: Final[str] = str(STUDENT_INFO["github_repo_url"])
APP_BRAND_NAME: Final[str] = str(STUDENT_INFO["app_brand_name"])
APP_SUBTITLE: Final[str] = str(STUDENT_INFO["app_subtitle"])
ACADEMIC_ATTRIBUTION: Final[str] = str(STUDENT_INFO["academic_attribution"])

# ==============================================================================
# DESIGN SYSTEM PALETTE (SECTION D1)
# ==============================================================================
PALETTE: Final[dict[str, str]] = {
    "primary_navy": "#0F172A",
    "secondary_navy": "#1E293B",
    "primary_blue": "#2563EB",
    "accent_teal": "#0D9488",
    "light_background": "#F1F5F9",
    "card_background": "#FFFFFF",
    "primary_text": "#0F172A",
    "secondary_text": "#64748B",
    "border": "#E2E8F0",
    "success": "#16A34A",
    "warning": "#F59E0B",
    "danger": "#DC2626",
}

CHART_COLOR_SEQUENCE: Final[list[str]] = [
    PALETTE["primary_blue"],
    PALETTE["accent_teal"],
    PALETTE["primary_navy"],
    PALETTE["warning"],
    PALETTE["danger"],
    PALETTE["success"],
    "#6366F1",
]

RISK_COLORS: Final[dict[str, str]] = {
    "Low Risk": PALETTE["success"],
    "Moderate Risk": PALETTE["primary_blue"],
    "High Risk": PALETTE["warning"],
    "Critical Risk": PALETTE["danger"],
}

STATUS_COLORS: Final[dict[str, str]] = {
    "Fully Paid": PALETTE["success"],
    "Current": PALETTE["primary_blue"],
    "In Grace Period": PALETTE["accent_teal"],
    "Late (31-120 days)": PALETTE["warning"],
    "Charged Off": PALETTE["danger"],
    "Default": "#991B1B",
}

# ==============================================================================
# ANALYTICAL RULES, GENERATION CONSTANTS & DOMAIN DEFINITIONS (SECTION F)
# ==============================================================================
RANDOM_SEED: Final[int] = 202606
TARGET_CLEAN_RECORDS: Final[int] = 12000
TARGET_BORROWERS: Final[int] = 8600
DATASET_START_DATE: Final[str] = "2023-01-01"
DATASET_END_DATE: Final[str] = "2025-12-31"
CURRENCY_SYMBOL: Final[str] = "$"
CURRENCY_CODE: Final[str] = "USD"

# Eligible loans: matured/resolved cohort used as denominator for Default Rate
ELIGIBLE_LOAN_STATUSES: Final[tuple[str, ...]] = ("Fully Paid", "Charged Off", "Default")
DEFAULT_LOAN_STATUSES: Final[tuple[str, ...]] = ("Charged Off", "Default")
EXCLUDED_LOAN_STATUSES: Final[tuple[str, ...]] = (
    "Current",
    "In Grace Period",
    "Late (31-120 days)",
)
ALL_VALID_LOAN_STATUSES: Final[tuple[str, ...]] = ELIGIBLE_LOAN_STATUSES + EXCLUDED_LOAN_STATUSES

VALID_LOAN_GRADES: Final[tuple[str, ...]] = ("A", "B", "C", "D", "E", "F", "G")
VALID_LOAN_PURPOSES: Final[tuple[str, ...]] = (
    "Debt Consolidation",
    "Home Improvement",
    "Small Business",
    "Education",
    "Medical",
    "Personal",
    "Auto",
)
VALID_EMPLOYMENT_TYPES: Final[tuple[str, ...]] = (
    "Salaried",
    "Self-Employed",
    "Business Owner",
    "Contract",
    "Freelancer",
)
VALID_HOME_OWNERSHIP: Final[tuple[str, ...]] = ("MORTGAGE", "RENT", "OWN", "OTHER")
VALID_GENDERS: Final[tuple[str, ...]] = ("Male", "Female", "Other")
VALID_LOAN_TERMS: Final[tuple[int, ...]] = (12, 24, 36, 48, 60)

# Cleaning thresholds
MIN_VALID_CREDIT_SCORE: Final[int] = 300
MAX_VALID_CREDIT_SCORE: Final[int] = 850
MIN_VALID_LOAN_AMOUNT: Final[float] = 500.0
MAX_VALID_LOAN_AMOUNT: Final[float] = 100000.0
EXTREME_LOAN_AMOUNT_THRESHOLD: Final[float] = 100000.0
MIN_VALID_AGE: Final[int] = 21
MAX_VALID_AGE: Final[int] = 75
MIN_VALID_DATE: Final[str] = "2020-01-01"
MAX_VALID_DATE: Final[str] = "2026-12-31"

# Income band thresholds (USD annual income)
INCOME_BAND_ORDER: Final[tuple[str, ...]] = (
    "Low Income (<$35K)",
    "Lower-Middle ($35K-$60K)",
    "Upper-Middle ($60K-$100K)",
    "High Income ($100K+)",
)

# Risk category thresholds (prospective risk score 0-100)
RISK_CATEGORY_ORDER: Final[tuple[str, ...]] = (
    "Low Risk",
    "Moderate Risk",
    "High Risk",
    "Critical Risk",
)

CREDIT_SCORE_RANGE_ORDER: Final[tuple[str, ...]] = (
    "Poor (300-579)",
    "Fair (580-669)",
    "Good (670-739)",
    "Very Good (740-799)",
    "Excellent (800-850)",
)

REQUIRED_RAW_COLUMNS: Final[tuple[str, ...]] = (
    "loan_id",
    "customer_id",
    "age",
    "gender",
    "employment_type",
    "annual_income",
    "credit_score",
    "loan_amount",
    "loan_term_months",
    "interest_rate",
    "loan_purpose",
    "loan_grade",
    "debt_to_income_ratio",
    "existing_loans",
    "home_ownership",
    "loan_issue_date",
    "loan_status",
    "total_payment",
    "outstanding_balance",
    "default_flag",
)


def ensure_directories() -> None:
    """Create all required project directories if they do not exist."""
    for path in (
        RAW_DATA_DIR,
        PUBLIC_REF_DATA_DIR,
        CLEAN_DATA_DIR,
        PROCESSED_DATA_DIR,
        REJECTED_DATA_DIR,
        DATA_REPORTS_DIR,
        DATABASE_DIR,
        SQL_DIR,
        ORACLE_SQL_DIR,
        SQL_VIEWS_DIR,
        POWERBI_DIR,
        POWERBI_DATASETS_DIR,
        EXCEL_DIR,
        REPORTS_DIR,
        DOCS_DIR,
        ICONS_DIR,
        CHARTS_DIR,
        DIAGRAMS_DIR,
        SCREENSHOTS_DIR,
        SUBMISSION_DATA_DIR,
    ):
        path.mkdir(parents=True, exist_ok=True)
