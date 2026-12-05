# Project Synopsis
**Project No. 6 — Loan Default Analysis and Risk Dashboard**  
**Domain:** Banking and Finance | **Platform Brand:** LOAN INTELLIGENCE (*Credit Risk & Portfolio Analytics*)  
**Submitted by Lakshy Aggarwal** | Roll No: `2500320100663` | Class: `CSE-22` | `B.Tech 2nd Year CSE`  
**Evaluation Institution:** HCLTech Career Shaper | **GitHub Username:** `LakshyAggarwal275`  
**GitHub Repository:** [**<u>https://github.com/LakshyAggarwal275/HCL_Project_LakshyAggarwal_2500630100663</u>**](https://github.com/LakshyAggarwal275/HCL_Project_LakshyAggarwal_2500630100663)

---

## 1. Problem
Financial institutions evaluate thousands of retail loans across varying credit grades, income tiers, and loan purposes. When raw operational records contain missing incomes, duplicate IDs, extreme loan amounts, invalid dates, and inconsistent status labels, manual spreadsheet reporting produces conflicting default rates across departments. This project creates a unified, reproducible analytics system that cleans raw loan data transparently, structures it in a star-schema warehouse, and provides reconciled risk dashboards across Python, SQL, Excel, Streamlit, and Power BI.

## 2. Objectives
1. Build an automated Python ETL pipeline that logs every data quality issue and preserves rejected rows separately rather than deleting them silently.
2. Design and populate a 5-table star schema (`FACT_LOANS` with four dimensions) compatible with both SQLite and Oracle SQL 19c.
3. Compute accurate KPIs and a transparent 4-tier prospective risk segmentation model (`Low`, `Moderate`, `High`, `Critical Risk`) free of data leakage and demographic bias.
4. Deliver a modern 12-page Streamlit web application (`LOAN INTELLIGENCE`), an automated Excel dashboard, Power BI assets, PDF reports, and verified `pytest` coverage.

## 3. In-Scope and Out-of-Scope Features
- **In-Scope:** Public loan dataset review, 12,000+ synthetic loan generation with controlled defects, automated Python cleaning, feature engineering, prospective risk scoring, SQLite & Oracle 19c SQL queries/views, cross-tool reconciliation, interactive Streamlit app with 3 drill-down workflows, Excel workbook, Jupyter Notebook, Power BI data model/DAX/theme, ReportLab PDFs, and unit/integration tests.
- **Out-of-Scope:** Live bank database connectivity, automated real-world credit approvals, paid cloud infrastructure, and unverified third-party APIs.

## 4. Data Source
- **Public Reference Review:** Three verified public datasets reviewed (UCI Statlog German Credit Data under CC BY 4.0, UCI Default of Credit Card Clients under CC BY 4.0, and Kaggle Credit Risk Dataset under CC0 Public Domain), with the official UCI German Credit dataset stored strictly separately in `data/raw/public_reference/`.
- **Primary Analytical Dataset:** An original, fixed-seed (`202606`) synthetic retail loan dataset (`Lakshy_Loan_Default_Dataset.csv`, 12,250 raw rows yielding 12,000 clean records and ~250 audited rejected rows) modeling realistic correlations among credit score, annual income, loan grade, interest rate, debt-to-income ratio, and default behavior.

## 5. Tools and Technologies
- **Analytics & Backend:** Python 3, Pandas, NumPy, SQLite3, Oracle SQL 19c scripts, Pytest.
- **Visualization & UI:** Streamlit, Plotly, Matplotlib, Seaborn, HTML5, CSS3, custom SVG icons.
- **BI & Reporting:** Microsoft Excel (OpenPyXL), Microsoft Power BI Desktop (DAX, Power Query, JSON theme), ReportLab, Jupyter Notebook, Mermaid & Draw.io diagrams.

## 6. Deliverables
- Problem statement, Synopsis, SRS, Data Dictionary (Markdown + Excel), Risk Band Documentation, Data Quality Report, Insights Summary, Viva Question Bank (50+ Q&A), and Final Evaluation Checklist.
- Modular `src/` pipeline scripts, `sql/` schema/queries/Oracle package, `database/loan_analytics.db`, `powerbi/` datasets/DAX/theme, `excel/loan_analysis_dashboard.xlsx`, `notebooks/loan_default_analysis.ipynb`, `app/` 12-page Streamlit app, `reports/` PDFs/JSON/CSVs, `tests/test_pipeline.py`, Windows `.bat` launchers, and final submission `.zip`.

## 7. Six-Week Project Plan

| Week | Phase Focus | Key Milestones |
| :--- | :--- | :--- |
| **Week 1** | Problem Definition & Planning (P1–P3) | Finalize problem statement, measurable objectives, synopsis, and full SRS with acceptance criteria |
| **Week 2** | Dataset Engineering & Data Dictionary (P4–P5) | Review public datasets, build seeded synthetic generator with defects, inspect and document schema |
| **Week 3** | Data Cleaning & Star Schema Modeling (P6–P8) | Implement Pandas cleaning rules, rejected log, SQLite & Oracle 19c star schema, 7+ analytical SQL queries |
| **Week 4** | Python KPIs, Notebook & BI Assets (P9–P10, P12–P14) | Compute KPIs, export PNG charts, author executable Jupyter Notebook, build Power BI assets & Excel dashboard |
| **Week 5** | Streamlit Enterprise UI & Drill-Downs (P11, D1–D10) | Build 12-page Loan Intelligence fintech dashboard, custom sidebar, persistent filters, and 3 drill-downs |
| **Week 6** | QA Testing, Reporting & Final Packaging (P15–P20) | Run `pytest`, verify cross-tool reconciliation, inspect UI viewports, compile PDF reports, viva guide & ZIP |

## 8. Expected Outcome
A fully tested, reproducible banking analytics platform whose default rates and portfolio KPIs reconcile identically across Python, SQL, Streamlit, Excel, and Power BI resources, providing actionable lending risk insights and complete academic evaluation readiness.
