# Software Requirements Specification (SRS)
**Project No. 6 — Loan Default Analysis and Risk Dashboard (`LOAN INTELLIGENCE`)**  
**Submitted by Lakshy Aggarwal** | Roll No: `2500320100663` | Class: `CSE-22` | Domain: `Banking and Finance`  
**GitHub Repository (`LakshyAggarwal275`):** [**<u>https://github.com/LakshyAggarwal275/HCL_Project_LakshyAggarwal_2500630100663</u>**](https://github.com/LakshyAggarwal275/HCL_Project_LakshyAggarwal_2500630100663)

---

## 1. Introduction

### 1.1 Purpose
This Software Requirements Specification (SRS) defines the functional, non-functional, data, and acceptance requirements for **LOAN INTELLIGENCE**, an end-to-end banking loan default analysis and credit risk dashboard created for HCLTech Career Shaper evaluation.

### 1.2 Scope
The system covers synthetic raw loan generation, automated data quality validation, star-schema warehousing (SQLite + Oracle 19c SQL scripts), prospective risk band computation, interactive web visualization (Streamlit), workbook reporting (Excel), Business Intelligence preparation (Power BI), PDF reporting, and automated `pytest` verification.

### 1.3 Definitions & Key Formula
- **Eligible Loans:** Matured loans with `loan_status IN ('Fully Paid', 'Charged Off', 'Default')`.
- **Excluded Loans:** In-flight loans (`Current`, `In Grace Period`, `Late (31-120 days)`).
- **Defaulted Eligible Loans:** Loans with `loan_status IN ('Charged Off', 'Default')`.
- **Default Rate (%):** `(Defaulted Eligible Loans / Total Eligible Loans) × 100`.

---

## 2. Overall Description

### 2.1 User Types
1. **Credit Risk Analyst:** Explores default rates across grades, income tiers, loan purposes, and risk segments using interactive filters and drill-down workflows.
2. **Portfolio Manager / Executive:** Reviews summary KPIs, monthly origination vs. default trends, and outstanding principal concentration.
3. **Data Quality & SQL Engineer:** Inspects rejected loan records, cleaning audit logs, star-schema integrity, and executes read-only analytical SQL queries.
4. **Academic Evaluator:** Downloads packaged PDFs, datasets, Excel workbooks, SQL scripts, and verifies test and reconciliation evidence.

### 2.2 Assumptions
- The primary designated analytical dataset is an original fixed-seed (`202606`) synthetic portfolio denominated in USD (`$`), strictly separated from the public UCI German Credit reference dataset.
- Prospective risk scoring uses strictly origination-stage credit indicators without post-origination payment fields or protected demographic inputs.
- Local runtime operates self-contained on Windows 11 without requiring paid APIs, live Oracle server connectivity, or cloud subscriptions.

### 2.3 Constraints
- Python 3.x standard open-source analytics stack (`pandas`, `numpy`, `streamlit`, `plotly`, `openpyxl`, `reportlab`, `pytest`, `sqlite3`).
- Offline-safe Windows 11 execution via relative paths (`setup_project.bat`, `run_project.bat`).
- Oracle SQL 19c scripts and Power BI PBIX model specifications must align identically with SQLite/Python calculations even where local Oracle/Power BI Desktop binaries are unavailable.

---

## 3. Functional Requirements

| ID | Requirement Description |
| :--- | :--- |
| **FR1** | **Centralized Configuration:** The system shall store all student metadata, design tokens, paths, and analytical rules in `src/config.py`. |
| **FR2** | **Dataset Generation:** The system shall generate at least 10,000 valid loan records (target: 12,000 clean from 12,250 raw) using a fixed random seed and inject 8 controlled defect classes (duplicates, missing income, extreme loan amounts, invalid credit scores, inconsistent statuses, invalid dates, missing grades, inconsistent text). |
| **FR3** | **Public Dataset Separation:** The system shall store reviewed public reference data strictly separately from the synthetic analytical dataset. |
| **FR4** | **Data Cleaning & Audit Trail:** The system shall clean all resolvable defects, quarantine unrecoverable or duplicate records into `data/rejected/rejected_loans.csv`, and record rule-level before/after counts in `data/reports/data_quality_log.csv`. |
| **FR5** | **Feature Engineering & Risk Bands:** The system shall derive `income_band`, `loan_to_income_ratio`, `credit_score_range`, `is_eligible`, `risk_score` (0–100), and `risk_category` (`Low`, `Moderate`, `High`, `Critical Risk`) without using outcome leakage or sensitive demographics. |
| **FR6** | **Star Schema & SQL Analytics:** The system shall build `FACT_LOANS`, `DIM_CUSTOMER`, `DIM_DATE`, `DIM_LOAN_PURPOSE`, and `DIM_LOAN_GRADE` in SQLite and provide Oracle 19c-compatible DDL, views, and >=7 analytical queries (`JOIN`, `GROUP BY`, `CASE`, aggregates, `LAG`, subqueries). |
| **FR7** | **KPI Engine & Reconciliation:** The system shall compute dynamic KPIs (`reports/kpis.json`) and reconcile Python, SQL, Excel, and Power BI-ready aggregates in `reports/reconciliation_report.csv`. |
| **FR8** | **Interactive 12-Page Streamlit App:** The system shall provide 12 structured dashboard pages with persistent session-state global filters, filter reset, KPI cards, Plotly charts with numerator/denominator tooltips, and searchable/exportable data tables. |
| **FR9** | **Three Interactive Drill-Downs:** The system shall implement: (1) `Loan Grade → Loan Status → Loan Details`, (2) `Income Band → Loan Purpose → Loan Details`, and (3) `Risk Category → Credit Score Range → Loan Details`. |
| **FR10** | **Read-Only SQL Explorer:** The SQL Analytics page shall permit running curated analytical SQL queries and safe read-only `SELECT` statements while blocking destructive DML/DDL commands (`DROP`, `DELETE`, `UPDATE`, `INSERT`, `ALTER`). |
| **FR11** | **Educational Risk Simulator:** The Risk Segmentation page shall include an interactive credit risk simulator clearly labeled as educational and free of demographic features. |
| **FR12** | **BI & Reporting Deliverables:** The system shall generate `excel/loan_analysis_dashboard.xlsx`, `notebooks/loan_default_analysis.ipynb`, `powerbi/` resources, `reports/Loan_Default_Analysis_Report.pdf`, `reports/Dataset_Details_Report.pdf`, and downloadable submission CSVs. |

---

## 4. Non-Functional Requirements & Measurable Verification

| ID | Category | Requirement | Measurable Verification Method |
| :--- | :--- | :--- | :--- |
| **NFR1** | **Determinism** | Repeating data generation and cleaning with fixed seed `202606` shall yield identical row counts and KPIs. | Run `src.run_pipeline` twice and assert hash/KPI equality in `pytest`. |
| **NFR2** | **Accuracy** | Python and SQLite totals for Eligible Loans, Defaulted Loans, and Default Rates shall match with `0.00` variance. | Automated comparison assertions in `tests/test_pipeline.py` and `reports/reconciliation_report.csv`. |
| **NFR3** | **Performance** | Streamlit page rendering and filter updates on 12,000 rows shall execute within `<= 2.0 seconds` after initial cache load. | Measure `st.cache_data` load and inspect interactive latency across pages in headless browser QA. |
| **NFR4** | **Usability & Responsiveness** | The dashboard shall render cleanly without overlapping KPIs, clipped headings, or horizontal overflow at `1920×1080`, `1366×768`, `1024×768`, and `390×844`. | Inspect live rendered pages across all 4 viewports using Chrome DevTools / browser testing and save screenshots. |
| **NFR5** | **Reliability** | Zero-row filter results and zero-denominator eligible cohorts shall never raise runtime exceptions. | Dedicated empty-dataframe and zero-denominator unit tests in `tests/test_pipeline.py`. |
| **NFR6** | **Security** | SQL Analytics input shall enforce strict read-only query validation and reject non-SELECT keywords. | Unit test malicious/write query rejection and verify HTTP 200 dashboard execution. |
| **NFR7** | **Portability** | All scripts, launchers, and reports shall use relative workspace paths and run on Windows 11 without paid dependencies. | Execute `python -m src.run_pipeline`, `python -m pytest`, and `.bat` launchers from workspace root. |

---

## 5. Data Requirements

- **Raw Volume:** `12,250` synthetic records containing 20 mandatory fields (`loan_id` through `default_flag`).
- **Clean Volume:** `12,000` validated records (`>= 10,000` minimum threshold) with zero null required keys, unique `loan_id` primary keys, credit scores within `[300, 850]`, loan amounts within `[$500, $100,000]`, and standardized ISO dates (`YYYY-MM-DD`).
- **Mandatory Defect Test Cases:**
  1. Missing annual income (`annual_income IS NULL`).
  2. Extreme loan amounts (`loan_amount <= 0` or `loan_amount > $100,000`).
  3. Inconsistent loan status codes (case variants, aliases, and unrecognized status strings).

---

## 6. Acceptance Criteria

1. **AC1 — Default Rate by Loan Grade:** Correctly computed and verified across Grades `A–G` in Python, SQL, Excel, Streamlit, and Power BI datasets (`0.00` discrepancy).
2. **AC2 — Default Rate by Income Band:** Correctly computed across all 4 income tiers.
3. **AC3 — Default Rate by Loan Purpose:** Correctly computed across all 7 loan purposes.
4. **AC4 — Documented Risk Bands:** `Low Risk`, `Moderate Risk`, `High Risk`, and `Critical Risk` defined mathematically, documented in `docs/risk_band_documentation.md`, and demonstrated without outcome leakage.
5. **AC5 — Three Functional Drill-Downs:** All three multi-level drill-down workflows interactively filter charts, KPIs, and loan records in Streamlit.
6. **AC6 — Automated QA Passing:** All executable `pytest` tests pass (`reports/test_results.csv`) and all deliverables exist with non-empty verified outputs.
