"""Page 11 — Project Information."""

from __future__ import annotations

import pandas as pd
import streamlit as st

from app.components import render_page_header, render_section_header
from src.config import DIAGRAMS_DIR, STUDENT_INFO


def render(_df_clean: pd.DataFrame) -> None:
    """Render Project Information, Architecture, Student Details, and Limitations."""
    render_page_header(
        title="Project Information",
        subtitle="Academic attribution, technology stack, star-schema architecture, dataset provenance, and scope limitations.",
        dataset_source="Project Configuration (src/config.py)",
        active_filter_count=0,
    )

    c1, c2 = st.columns(2, gap="medium")
    with c1:
        with st.container(border=True):
            st.markdown("### Student & Academic Attribution")
            st.markdown(
                f"""
                - **Submitted by:** {STUDENT_INFO['student_name']}
                - **Roll Number:** `{STUDENT_INFO['roll_number']}`
                - **Class / Section:** `{STUDENT_INFO['class_section']}`
                - **Academic Level:** {STUDENT_INFO['academic_level']}
                - **Official Project No.:** `Project No. {STUDENT_INFO['project_number']}`
                - **Project Title:** {STUDENT_INFO['project_title']}
                - **Domain:** {STUDENT_INFO['domain']}
                - **Evaluation Institution:** {STUDENT_INFO['evaluation_institution']}
                - **GitHub Username:** `{STUDENT_INFO['github_username']}`
                """
            )
            repo_url = str(STUDENT_INFO["github_repo_url"])
            st.markdown(
                f"""
                <div class="li-repo-callout">
                    <div style="font-size:12px;font-weight:700;color:#0F172A;margin-bottom:4px;">Official GitHub Repository</div>
                    <a href="{repo_url}" target="_blank" rel="noopener noreferrer">{repo_url}</a>
                </div>
                """,
                unsafe_allow_html=True,
            )
    with c2:
        with st.container(border=True):
            st.markdown("### Technology Stack")
            st.markdown(
                """
                - **Backend & Analytics:** Python 3, Pandas, NumPy, SQLite 3, Oracle SQL 19c scripts, Pytest
                - **Frontend & Visualization:** Streamlit, Plotly, Matplotlib, Seaborn, HTML5/CSS3, Custom SVG
                - **Business Intelligence:** Microsoft Excel (OpenPyXL), Power BI Desktop (DAX, Power Query, JSON Theme)
                - **Documentation & Reporting:** ReportLab PDFs, Jupyter Notebook, Markdown, Mermaid, Draw.io
                """
            )

    render_section_header("Star-Schema Warehouse Architecture", "5-table dimensional design reconciled across Python, SQLite, Oracle 19c, Excel, and Power BI.")
    diagram_path = DIAGRAMS_DIR / "star_schema_diagram.png"
    if diagram_path.exists():
        st.image(str(diagram_path), caption="Loan Intelligence Star Schema (FACT_LOANS + 4 Dimension Tables)", use_container_width=True)

    c3, c4 = st.columns(2, gap="medium")
    with c3:
        with st.container(border=True):
            st.markdown("### Dataset Sources & Separation Policy")
            st.markdown(
                """
                1. **Primary Analytical Dataset (Synthetic, Fixed Seed `202606`):** `12,250` raw records (`12,000` clean validated loans + `250` quarantined anomalies across `8,554` unique borrowers) covering 2023–2025.
                2. **Public Reference Benchmarks (Reviewed & Separated):**
                   - UCI Statlog (German Credit Data) — *CC BY 4.0* (downloaded separately in `data/raw/public_reference/`)
                   - UCI Default of Credit Card Clients — *CC BY 4.0*
                   - Kaggle Credit Risk Dataset (`laotse/credit-risk-dataset`) — *CC0: Public Domain*
                """
            )
    with c4:
        with st.container(border=True):
            st.markdown("### Project Limitations & Disclosures")
            st.markdown(
                """
                - **Synthetic Primary Data:** Primary 12,000-loan portfolio is simulated for academic reproducibility rather than live bank customer data.
                - **Educational Risk Simulator:** The prospective risk model demonstrates underwriting concepts and is **not** a production loan approval engine.
                - **Local Execution Scope:** Embedded SQLite powers live queries; Oracle SQL 19c scripts and Power BI DAX/theme assets are provided ready-to-run where Oracle/Power BI Desktop binaries are installed.
                - **Attribution & AI Assistance:** External UCI/Kaggle references and AI development assistance are explicitly acknowledged in `README.md` and `docs/final_report.md`.
                """
            )
