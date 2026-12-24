# LOAN INTELLIGENCE — Credit Risk & Portfolio Analytics
**Project No. 6 — Loan Default Analysis and Risk Dashboard**  
**Domain:** Banking and Finance  | **Evaluation Institution:** HCLTech Career Shaper

> **Submitted by:** **Lakshy Aggarwal** | **Roll Number:** `2500320100663` | **Class / Section:** `CSE-22` (`B.Tech 2nd Year CSE`)  
> **GitHub Username:** `LakshyAggarwal275`  
> **GitHub Repository:** [**<u>https://github.com/LakshyAggarwal275/HCL_Project_LakshyAggarwal_2500630100663</u>**](https://github.com/LakshyAggarwal275/HCL_Project_LakshyAggarwal_2500630100663)

---

## 1. Problem Statement
Retail lending institutions process thousands of loan applications across diverse borrower income tiers, credit grades, and loan purposes, yet fragmented spreadsheets and inconsistent status codes obscure true portfolio default exposure. Without an automated data-cleaning pipeline, standardized risk-band definitions, and reconciled analytical metrics across Python, SQL, Excel, and Business Intelligence dashboards, credit risk teams cannot accurately isolate high-risk borrower segments or track monthly delinquency trends. This project builds an end-to-end **Loan Intelligence** analytics platform that ingests raw loan records, resolves data-quality anomalies transparently, computes prospective risk bands without outcome leakage, and delivers interactive, cross-tool verified credit risk insights.

---

## 2. Measurable Objectives
1. **Automated Data Quality & Standardization:** Process `12,250` raw synthetic loan rows, resolve fixable anomalies, and preserve `250` quarantined records in `data/rejected/rejected_loans.csv` (`12,000 + 250 = 12,250` — zero silent deletion).
2. **Star Schema Warehousing & Reconciliation:** Load `FACT_LOANS` and 4 dimension tables into SQLite (`database/loan_analytics.db`) plus Oracle 19c-compatible SQL scripts, verifying `0.0000` difference between Python and SQL across all 22 reconciled metrics.
3. **Prospective Risk Segmentation:** Score origination credit risk (`0–100`) strictly without outcome leakage (`loan_status`, `default_flag`) or sensitive demographics (`gender`, `age`) across four documented risk tiers (`Low`, `Moderate`, `High`, `Critical Risk`).
4. **Interactive Multi-Tool Analytics:** Deliver a 12-page Streamlit web dashboard featuring 3 functional drill-downs, a 6-sheet formula-driven Excel workbook, an executable Jupyter Notebook, Power BI assets, ReportLab PDFs, and automated `pytest` checks.

---

## 3. Verified Portfolio Results

| Metric | Value | Definition / Formula |
| :--- | ---: | :--- |
| **Total Loans** | `12,000` | Validated clean accounts (`12,250` raw minus `250` quarantined) |
| **Eligible Loans** | `9,414` | Matured loans (`Fully Paid`, `Charged Off`, `Default`) |
| **Total Borrowers** | `8,554` | Distinct `customer_id` accounts |
| **Total Loan Amount** | `$224,052,100.00` | Total disbursed principal (`USD`) |
| **Defaulted Loans** | `1,922` | Eligible loans ending in `Charged Off` or `Default` |
| **Overall Default Rate** | **`20.42%`** | `(1,922 / 9,414) × 100` |
| **Average Loan Amount** | `$18,671.01` | Mean originated principal |
| **Average Credit Score** | `691.7` | Mean borrower bureau score (`300–850`) |
| **Outstanding Balance** | `$52,251,567.12` | Remaining unpaid principal |
| **High-Risk Loans** | `5,958` | `High Risk` (`5,251`) + `Critical Risk` (`707`) |

---

## 4. Dashboard Screenshots

![Executive Overview](assets/screenshots/01_executive_overview_1920x1080.png)

| Default Analysis & Drill-Down | Risk Segmentation & Simulator |
| :---: | :---: |
| ![Default Analysis](assets/screenshots/02_default_analysis.png) | ![Risk Segmentation](assets/screenshots/05_risk_segmentation_simulator.png) |

| Data Quality Monitor | SQL Analytics Workbench |
| :---: | :---: |
| ![Data Quality Monitor](assets/screenshots/06_data_quality_monitor.png) | ![SQL Analytics](assets/screenshots/07_sql_analytics.png) |

---

## 5. Technology Stack
- **Backend & Analytics:** Python 3, Pandas, NumPy, SQLite 3, Oracle SQL 19c scripts, Pytest
- **Frontend & Visualization:** Streamlit, Plotly, Matplotlib, Seaborn, HTML5, CSS3, Custom SVG
- **Business Intelligence:** Microsoft Excel (OpenPyXL), Microsoft Power BI Desktop (DAX, Power Query, Theme JSON)
- **Reporting & Documentation:** ReportLab, Jupyter Notebook (`nbconvert`), Markdown, Mermaid, Draw.io

---

## 6. Dataset Sources & Separation Policy
1. **Primary Designated Analytical Dataset (Synthetic, Seed `202606`):** `data/raw/loans_raw_synthetic.csv` (`12,250` raw rows → `12,000` clean rows in `data/processed/loans_analytics_ready.csv`, USD currency, `2023-01-01` to `2025-12-31`). Submission copies live in `submission_data/`.
2. **Public Reference Datasets Reviewed (`docs/public_datasets_review.md`):**
   - **UCI Statlog (German Credit Data)** (*CC BY 4.0*, [link](https://archive.ics.uci.edu/dataset/144/statlog+german+credit+data)) — downloaded and stored strictly separately in `data/raw/public_reference/`.
   - **UCI Default of Credit Card Clients** (*CC BY 4.0*, [link](https://archive.ics.uci.edu/dataset/350/default+of+credit+card+clients)).
   - **Kaggle Credit Risk Dataset (`laotse/credit-risk-dataset`)** (*CC0 Public Domain*, [link](https://www.kaggle.com/datasets/laotse/credit-risk-dataset)).

---

## 7. Star-Schema Architecture & Folder Structure

![Star Schema Diagram](assets/diagrams/star_schema_diagram.png)

```text
├── app/                     # 12-page Streamlit fintech dashboard + CSS/theme/components
├── assets/                  # Custom SVG icons, charts/, diagrams/, and live screenshots/
├── data/                    # raw/, clean/, processed/, rejected/, and quality reports/
├── database/                # Embedded SQLite star schema (loan_analytics.db)
├── docs/                    # Problem statement, synopsis, SRS, data dictionary, QA & viva guides
├── excel/                   # 6-sheet formula-driven Excel workbook (loan_analysis_dashboard.xlsx)
├── notebooks/               # End-to-end executable Jupyter Notebook
├── powerbi/                 # Star-schema CSVs, DAX measures, theme.json, model & layout guides
├── reports/                 # PDFs (Final Report & Dataset Details), kpis.json, test & reconciliation CSVs
├── sql/                     # SQLite DDL/queries/views + Oracle SQL 19c package (sql/oracle/)
├── src/                     # Modular Python ETL, scoring, KPI, BI, and PDF pipeline
├── submission_data/         # Lakshy_Loan_Default_Dataset.csv & Lakshy_Loan_Default_Cleaned_Dataset.csv
├── tests/                   # Comprehensive Pytest verification suite
├── setup_project.bat        # Windows 11 one-click setup, pipeline, and test launcher
└── run_project.bat          # Windows 11 dashboard launcher
```

---

## 8. Five-Step Execution Guide

1. **Install Dependencies:**
   ```bash
   python -m pip install -r requirements.txt
   ```
2. **Execute Complete ETL, SQL, Chart, Excel & PDF Pipeline:**
   ```bash
   python -m src.run_pipeline
   ```
3. **Run Automated Verification Tests:**
   ```bash
   python -m pytest tests/ -v
   ```
4. **Launch Interactive Streamlit Dashboard:**
   ```bash
   python -m streamlit run app/streamlit_app.py --server.address 127.0.0.1 --server.port 8501
   ```
5. **Open in Browser:** Visit `http://localhost:8501` (or double-click `run_project.bat` on Windows 11).

---

## 9. Dashboard Features & Drill-Down Workflows
- **12 Organized Pages:** `Executive Overview`, `Loan Portfolio Analysis`, `Default Analysis`, `Borrower Risk Analysis`, `Income and Loan Analysis`, `Loan Purpose Analysis`, `Risk Segmentation` (with educational simulator), `Data Quality Monitor`, `SQL Analytics` (read-only SQL workbench), `Dataset Explorer`, `Reports and Downloads`, and `Project Information`.
- **Three Interactive Drill-Down Workflows:**
  1. `Loan Grade → Loan Status → Loan Details` (*Default Analysis*)
  2. `Income Band → Loan Purpose → Loan Details` (*Income and Loan Analysis*)
  3. `Risk Category → Credit Score Range → Loan Details` (*Risk Segmentation*)
- **Persistent 9-Dimension Global Filter Bar:** Synchronized via `st.session_state` with instant **Reset Filters** and CSV export.

---

## 10. SQL & Power BI Instructions
- **SQLite & Analytical Exports:** `python -m src.database` builds `database/loan_analytics.db` (`FACT_LOANS` + 4 dimension tables + 5 analytical views) and exports all 10 query results (`JOIN`, `GROUP BY`, `CASE`, subqueries, `LAG()` window) to `data/reports/sql_exports/`.
- **Oracle SQL 19c:** Run `sql/oracle/01_oracle_ddl.sql`, load `powerbi/datasets/*.csv` via `02_oracle_load_ctl.ctl`, and execute `03_oracle_views.sql` and `04_oracle_queries.sql`.
- **Power BI Desktop:** Follow [powerbi/data_model.md](powerbi/data_model.md) and [powerbi/setup_guide.md](powerbi/setup_guide.md) to import `powerbi/datasets/*.csv`, apply `powerbi/theme.json`, and paste measures from `powerbi/dax_measures.dax`.

---

## 11. KPI Definitions, Assumptions & Limitations
- **Default Rate Formula:** `Defaulted Eligible Loans / Total Eligible Loans × 100`, where Eligible Loans = `Fully Paid`, `Charged Off`, and `Default` (`Current`, `In Grace Period`, and `Late (31-120 days)` are excluded from the denominator).
- **Assumptions:** Primary currency is USD (`$`); prospective risk scoring excludes outcome variables and protected demographics (`age`, `gender`).
- **Limitations:** Primary portfolio is synthetic (`seed=202606`); Power BI Desktop and Oracle Database were unavailable locally so Power BI and Excel COM recalculation are honestly marked `NOT CONNECTED` / `NOT VERIFIED` in `reports/reconciliation_report.csv` while Python = SQL reconciles with `0.0000` difference.

---

## 12. Demo Video & Recording Guide
- **Demo Video Link:** *(Pending upload — record using the step-by-step 4-minute narration script in [docs/viva_questions.md](docs/viva_questions.md#part-d--demo-recording--presentation-script-45-minutes) and replace this placeholder link upon upload.)*

---

## 13. AI Usage & Resource Acknowledgments
- Public credit benchmarks acknowledged from UCI Machine Learning Repository (`CC BY 4.0`) and Kaggle (`CC0`).
- Open-source software stack: Python, Pandas, NumPy, SQLite, Streamlit, Plotly, Matplotlib, Seaborn, OpenPyXL, ReportLab, Pytest.
- AI coding assistance was used to accelerate scaffolding, UI styling, documentation drafting, and automated QA scripts; all code, data logic, statistical findings, and test validations were independently reviewed and verified by **Lakshy Aggarwal**.
