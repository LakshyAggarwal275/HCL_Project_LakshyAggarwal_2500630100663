# Problem Statement, Objectives & KPI Definitions
**Project No. 6 — Loan Default Analysis and Risk Dashboard**  
**Domain:** Banking and Finance  
**Submitted by Lakshy Aggarwal** | Roll No: `2500320100663` | Class: `CSE-22` (`B.Tech 2nd Year CSE`) | Evaluation: `HCLTech Career Shaper`  
**GitHub Repository (`LakshyAggarwal275`):** [**<u>https://github.com/LakshyAggarwal275/HCL_Project_LakshyAggarwal_2500630100663</u>**](https://github.com/LakshyAggarwal275/HCL_Project_LakshyAggarwal_2500630100663)

---

## 1. Problem Statement

Retail lending institutions process thousands of loan applications across diverse borrower income tiers, credit grades, and loan purposes, yet fragmented spreadsheets and inconsistent status codes obscure true portfolio default exposure. Without an automated data-cleaning pipeline, standardized risk-band definitions, and reconciled analytical metrics across Python, SQL, Excel, and Business Intelligence dashboards, credit risk teams cannot accurately isolate high-risk borrower segments or track monthly delinquency trends. This project builds an end-to-end **Loan Intelligence** analytics platform that ingests raw loan records, resolves data-quality anomalies transparently, computes prospective risk bands without outcome leakage, and delivers interactive, cross-tool verified credit risk insights.

*(Strictly three sentences as specified in Phase P1.)*

---

## 2. Measurable Objectives

1. **Automated Data Quality & Standardization (100% Traceability):** Construct a reproducible Python cleaning pipeline that processes 12,000+ raw loan records, detects and handles 100% of injected anomalies (missing income, extreme loan amounts, invalid credit scores, duplicate IDs, invalid dates, missing grades, inconsistent statuses, and text formatting errors), and preserves every rejected record with explicit reason codes.
2. **Unified Star-Schema Modeling & Cross-Tool Reconciliation (0.00% Variance):** Implement a normalized 5-table star schema (`FACT_LOANS` plus 4 dimension tables) in SQLite and Oracle 19c-compatible SQL, ensuring 100% numeric reconciliation of Eligible Loans, Defaulted Loans, and Default Rates across Python, SQL, Streamlit, Excel, and Power BI-ready datasets.
3. **Prospective Borrower Risk Segmentation (4 Documented Tiers):** Engineer an underwriting risk-scoring model (0–100 scale) using strictly origination attributes—excluding post-origination payment outcomes and sensitive demographic attributes—to segment borrowers into four documented risk tiers (`Low Risk`, `Moderate Risk`, `High Risk`, and `Critical Risk`).
4. **Interactive Decision Support & BI Delivery (12 Dashboard Pages, 3 Drill-Downs):** Deliver an enterprise-grade Streamlit dashboard (`LOAN INTELLIGENCE — Credit Risk & Portfolio Analytics`) featuring 12 functional pages, 3 multi-level drill-down workflows, automated Excel and PDF reporting, and Power BI implementation assets passing all automated `pytest` checks.

---

## 3. Key Business Questions

1. **Which loan grades have the highest default rates?**  
   Evaluate eligible default rates across Grades `A` through `G` to validate whether credit pricing and grade assignments reflect actual realized credit losses.
2. **How does annual income relate to defaults?**  
   Analyze default rates, average loan amounts, loan-to-income (LTI) ratios, and debt-to-income (DTI) burdens across four standardized income brackets.
3. **Which loan purposes have the highest default rates?**  
   Identify high-loss borrowing categories (e.g., Small Business, Personal, Debt Consolidation, Medical, Education, Home Improvement, Auto) and compare total principal exposure against default incidence.
4. **Which borrower characteristics are associated with higher risk?**  
   Examine relationships between credit score ranges, DTI ratios, existing loan counts, home ownership, employment type, and prospective risk bands.
5. **How are loan portfolios and default trends changing over time?**  
   Track monthly origination volume, total principal disbursed, monthly eligible default rate, and month-over-month (MoM) shifts using SQL `LAG()` window functions and time-series visualizations.

---

## 4. Project Scope

### In-Scope
- Public loan dataset review (3 verified sources) and reproducible 12,000+ synthetic loan dataset generation with controlled quality defects.
- Python ETL pipeline (`data_generator`, `data_cleaning`, `feature_engineering`, `risk_scoring`, `kpi_calculations`, `database`, `reconciliation`).
- SQLite database with full star schema (`FACT_LOANS`, `DIM_CUSTOMER`, `DIM_DATE`, `DIM_LOAN_PURPOSE`, `DIM_LOAN_GRADE`), plus Oracle 19c-compatible DDL, SQL*Loader templates, views, and analytical queries.
- 12-page responsive Streamlit application (`LOAN INTELLIGENCE`) with persistent global filters, 3 multi-step drill-downs, read-only SQL explorer, educational risk simulator, and downloadable reports.
- Automated OpenPyXL Excel workbook, Jupyter Notebook, Power BI theme/DAX/datasets, ReportLab PDFs, `pytest` suite, and academic viva preparation pack.

### Out-of-Scope
- Live core-banking API integration or automated credit bureau pulls (Experian/Equifax/CIBIL).
- Real-time automated loan underwriting approvals or binding credit decisions (the Risk Assessment Simulator is explicitly labeled educational).
- Cloud deployment, paid SaaS BI subscriptions, or live Oracle Cloud instance hosting (local execution uses embedded SQLite while keeping Oracle SQL 19c scripts production-ready).

---

## 5. Intended Users & Business Value

| User Persona | Primary Use Case | Expected Business Value |
| :--- | :--- | :--- |
| **Chief Risk Officer / Credit Head** | Monitor portfolio-wide default rates, grade migration, and monthly origination trends | Early detection of deteriorating underwriting cohorts and capital-at-risk concentration |
| **Credit Risk Analyst** | Run SQL segmentations, inspect grade/income/purpose drill-downs, validate borrower ratios | Reduces manual spreadsheet reporting time and eliminates metric discrepancies across teams |
| **Data Engineer / QA Reviewer** | Track missing values, duplicates, outlier rejections, and Python-vs-SQL reconciliation | Enforces auditability and prevents silent data drops in regulatory risk reporting |
| **Academic Evaluators (HCLTech Career Shaper)** | Inspect full SDLC documentation, reproducibility, testing rigor, and BI architecture | Demonstrates end-to-end industry readiness across Python, SQL, Power BI, Excel, and UI/UX |

---

## 6. Standardized KPI Definitions & Reconciliation Policy

- **Analytical Currency:** US Dollars (`USD`, `$`)
- **Eligible Loans (`is_eligible = 1`):** Loans that have reached a definitive performance outcome (`Fully Paid`, `Charged Off`, or `Default`). Active in-flight loans (`Current`, `In Grace Period`, `Late (31-120 days)`) are tracked in portfolio exposure (`Total Loans`, `Outstanding Balance`) but excluded from the matured default-rate denominator to avoid understating defaults on newly issued loans.
- **Defaulted Eligible Loans (`default_flag = 1 AND is_eligible = 1`):** Loans with `loan_status IN ('Charged Off', 'Default')`.
- **Default Rate (%):**  
  `Default Rate = (Defaulted Eligible Loans / Total Eligible Loans) × 100`
- **Zero-Denominator Rule:** When active user filters yield `0` eligible loans, Default Rate safely evaluates to `0.00%` (displayed with an explicit `0 eligible loans` indicator) without division-by-zero failures.
