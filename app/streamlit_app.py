"""Main Streamlit entry point for LOAN INTELLIGENCE — Credit Risk & Portfolio Analytics."""

from __future__ import annotations

import sys
from pathlib import Path

import streamlit as st

# Ensure workspace root is importable regardless of working directory
ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from app.components import render_footer
from app.data_loader import load_processed_loans
from app.navigation import render_sidebar_navigation
from app.pages import (
    page_01_executive_overview,
    page_02_portfolio,
    page_03_default_analysis,
    page_04_borrower_risk,
    page_05_income_loan,
    page_06_loan_purpose,
    page_07_risk_segmentation,
    page_08_data_quality,
    page_09_sql_analytics,
    page_10_dataset_explorer,
    page_11_project_info,
    page_12_reports_downloads,
)
from src.config import APP_BRAND_NAME, APP_SUBTITLE

st.set_page_config(
    page_title=f"{APP_BRAND_NAME} | {APP_SUBTITLE}",
    page_icon=str(ROOT_DIR / "assets" / "icons" / "favicon.png"),
    layout="wide",
    initial_sidebar_state="expanded",
)

# Inject external CSS design system cleanly
css_path = ROOT_DIR / "app" / "styles.css"
if css_path.exists():
    st.markdown(f"<style>{css_path.read_text(encoding='utf-8')}</style>", unsafe_allow_html=True)

PAGE_ROUTER = {
    "Executive Overview": page_01_executive_overview.render,
    "Loan Portfolio Analysis": page_02_portfolio.render,
    "Default Analysis": page_03_default_analysis.render,
    "Borrower Risk Analysis": page_04_borrower_risk.render,
    "Income and Loan Analysis": page_05_income_loan.render,
    "Loan Purpose Analysis": page_06_loan_purpose.render,
    "Risk Segmentation": page_07_risk_segmentation.render,
    "Data Quality Monitor": page_08_data_quality.render,
    "SQL Analytics": page_09_sql_analytics.render,
    "Dataset Explorer": page_10_dataset_explorer.render,
    "Reports and Downloads": page_12_reports_downloads.render,
    "Project Information": page_11_project_info.render,
}


def main() -> None:
    """Render sidebar navigation, dispatch selected page, and render footer."""
    current_page = render_sidebar_navigation()

    with st.spinner("Loading credit portfolio analytics..."):
        df_clean = load_processed_loans()

    page_fn = PAGE_ROUTER.get(current_page, page_01_executive_overview.render)
    page_fn(df_clean)
    render_footer()


if __name__ == "__main__":
    main()
