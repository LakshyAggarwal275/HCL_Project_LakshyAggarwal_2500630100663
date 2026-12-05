"""Grouped dark-navy sidebar navigation for Loan Intelligence."""

from __future__ import annotations

import streamlit as st

from app.theme import get_logo_data_uri
from src.config import (
    APP_BRAND_NAME,
    APP_SUBTITLE,
    CLASS_SECTION,
    EVALUATION_INSTITUTION,
    GITHUB_REPO_URL,
    GITHUB_USERNAME,
    ROLL_NUMBER,
    STUDENT_NAME,
)

NAV_GROUPS: list[tuple[str, list[tuple[str, str]]]] = [
    (
        "OVERVIEW",
        [
            ("Executive Overview", "Executive Overview"),
            ("Loan Portfolio Analysis", "Loan Portfolio Analysis"),
        ],
    ),
    (
        "RISK INTELLIGENCE",
        [
            ("Default Analysis", "Default Analysis"),
            ("Borrower Risk Analysis", "Borrower Risk Analysis"),
            ("Income and Loan Analysis", "Income and Loan Analysis"),
            ("Loan Purpose Analysis", "Loan Purpose Analysis"),
            ("Risk Segmentation", "Risk Segmentation"),
        ],
    ),
    (
        "DATA AND TOOLS",
        [
            ("Data Quality Monitor", "Data Quality Monitor"),
            ("SQL Analytics", "SQL Analytics"),
            ("Dataset Explorer", "Dataset Explorer"),
        ],
    ),
    (
        "PROJECT",
        [
            ("Reports and Downloads", "Reports and Downloads"),
            ("Project Information", "Project Information"),
        ],
    ),
]


def render_sidebar_navigation() -> str:
    """Render dark-navy sidebar with brand logo, grouped pages, and student attribution."""
    if "current_page" not in st.session_state:
        st.session_state["current_page"] = "Executive Overview"

    logo_uri = get_logo_data_uri()
    logo_html = f'<img src="{logo_uri}" width="40" height="40" alt="Loan Intelligence Logo" style="border-radius:10px;"/>' if logo_uri else ""

    with st.sidebar:
        st.markdown(
            f"""
            <div class="li-brand-box">
                {logo_html}
                <div>
                    <div class="li-brand-title">{APP_BRAND_NAME}</div>
                    <div class="li-brand-sub">{APP_SUBTITLE}</div>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        for group_label, items in NAV_GROUPS:
            st.markdown(f'<div class="li-nav-group">{group_label}</div>', unsafe_allow_html=True)
            for page_id, page_label in items:
                is_active = st.session_state["current_page"] == page_id
                btn_type = "primary" if is_active else "secondary"
                if st.button(page_label, key=f"nav_{page_id}", type=btn_type, use_container_width=True):
                    st.session_state["current_page"] = page_id
                    st.rerun()

        st.markdown(
            f"""
            <div class="li-student-card">
                <div class="li-st-name">Submitted by {STUDENT_NAME}</div>
                <div class="li-st-meta">Roll No: {ROLL_NUMBER} · {CLASS_SECTION}</div>
                <div class="li-st-meta">Project No. 6 · {EVALUATION_INSTITUTION}</div>
                <div class="li-st-meta">GitHub: {GITHUB_USERNAME}</div>
                <a href="{GITHUB_REPO_URL}" target="_blank" rel="noopener noreferrer">GitHub Repository &#8599;</a>
            </div>
            """,
            unsafe_allow_html=True,
        )

    return str(st.session_state["current_page"])
