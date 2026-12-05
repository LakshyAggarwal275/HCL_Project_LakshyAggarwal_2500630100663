# Loan Default Analysis and Risk Dashboard — Final Project Report (Phase P17)
**Platform Brand:** LOAN INTELLIGENCE (*Credit Risk & Portfolio Analytics*)  
**Official Project No. 6** | **Domain:** Banking and Finance  
**Submitted by Lakshy Aggarwal** | Roll Number: `2500320100663` | Class: `CSE-22` (`B.Tech 2nd Year CSE`)  
**Evaluation Institution:** HCLTech Career Shaper | **GitHub Username:** `LakshyAggarwal275`  
**GitHub Repository:** [**<u>https://github.com/LakshyAggarwal275/HCL_Project_LakshyAggarwal_2500630100663</u>**](https://github.com/LakshyAggarwal275/HCL_Project_LakshyAggarwal_2500630100663)

---

## 1. Abstract
**LOAN INTELLIGENCE** is an end-to-end credit risk analytics platform developed to process raw retail loan records, resolve data-quality anomalies transparently, model loan portfolios in a normalized relational star schema, and deliver unified analytical dashboards across Python, SQLite/Oracle SQL, Excel, Power BI, and Streamlit. Starting from `12,250` raw synthetic loan records injected with eight controlled defect classes, the reproducible Python ETL pipeline produces `12,000` validated loans across `8,554` unique borrowers while quarantining `250` unresolved or duplicate records with explicit audit logs. Across `9,414` matured eligible loans, `1,922` defaulted accounts yield a reconciled **`20.42%`** overall portfolio default rate—verified with `0.0000` variance between Python and SQL.

## 2. Introduction
Retail lending institutions evaluate default exposure across heterogeneous borrower incomes, underwriting grades, and loan purposes. Fragmented spreadsheet workflows frequently yield inconsistent metrics across risk teams—particularly when active loans (`Current`) are confused with matured cohorts or when raw status labels (`charged_off`, `Paid`, `UNKNOWN_CODE`) go unstandardized. This project resolves those gaps through unified metric governance, star-schema warehousing, and interactive multi-level drill-down visualizations.

## 3. Problem Statement
Retail lending institutions process thousands of loan applications across diverse borrower income tiers, credit grades, and loan purposes, yet fragmented spreadsheets and inconsistent status codes obscure true portfolio default exposure. Without an automated data-cleaning pipeline, standardized risk-band definitions, and reconciled analytical metrics across Python, SQL, Excel, and Business Intelligence dashboards, credit risk teams cannot accurately isolate high-risk borrower segments or track monthly delinquency trends. This project builds an end-to-end **Loan Intelligence** analytics platform that ingests raw loan records, resolves data-quality anomalies transparently, computes prospective risk bands without outcome leakage, and delivers interactive, cross-tool verified credit risk insights.

## 4. Objectives
1. **Automated Data Quality & Standardization:** Clean `12,000+` loan records and preserve `100%` of rejected rows with explicit reason codes (`Clean + Rejected == Raw`).
2. **Star-Schema Modeling & Cross-Tool Reconciliation:** Populate `FACT_LOANS` and 4 dimension tables in SQLite and Oracle 19c SQL with `0.0000` Python-vs-SQL discrepancy.
3. **Prospective Borrower Risk Segmentation:** Segment loans into `Low`, `Moderate`, `High`, and `Critical Risk` using strictly origination-stage inputs without demographic or outcome leakage.
4. **Enterprise Visualization & Delivery:** Build a 12-page Streamlit application featuring 3 interactive drill-downs alongside automated Excel, Jupyter, Power BI, and ReportLab PDF deliverables.

## 5. Data and Cleaning
- **Public Reference Review (`docs/public_datasets_review.md`):** Reviewed UCI Statlog German Credit (`CC BY 4.0`, downloaded strictly separately into `data/raw/public_reference/`), UCI Default of Credit Card Clients (`CC BY 4.0`), and Kaggle Credit Risk Dataset (`CC0`).
- **Primary Synthetic Dataset (`seed = 202606`):** Generated `12,250` raw records with 20 core fields (`loan_id` through `default_flag`).
- **Cleaning Audit Summary (`docs/data_quality_report.md`):**
  - `120` duplicate `loan_id` rows quarantined (`DUPLICATE_LOAN_ID`)
  - `35` extreme/invalid loan amounts (`<$500` or `>$100,000`) quarantined (`EXTREME_OR_INVALID_LOAN_AMOUNT`)
  - `35` invalid credit scores (`<300` or `>850`) quarantined (`INVALID_CREDIT_SCORE`)
  - `30` invalid/out-of-window issue dates quarantined (`INVALID_ISSUE_DATE`)
  - `30` unrecognized loan status strings quarantined (`UNRECOGNIZED_LOAN_STATUS`)
  - `180` missing annual incomes imputed via customer/employment median (`income_imputed_flag = 1`)
  - `110` missing loan grades derived deterministically from validated credit scores (`grade_imputed_flag = 1`)
  - `140` recoverable status aliases, `425` text formatting discrepancies, `60` alternate date strings, and `45` mismatched `default_flag` rows standardized cleanly.

## 6. Data Dictionary
Inspected dynamically from live CSVs and SQLite tables in [data_dictionary.md](data_dictionary.md) and [data_dictionary.xlsx](data_dictionary.xlsx) covering 96 verified column entries across raw, clean/analytics-ready, and all 5 star-schema tables.

## 7. Database Design
Implemented a 5-table Star Schema (`sql/schema.sql`, `sql/oracle/01_oracle_ddl.sql`, visual diagram `assets/diagrams/star_schema_diagram.png`, and Draw.io source `assets/diagrams/loan_star_schema.drawio`):
- `FACT_LOANS` (`12,000` rows)
- `DIM_CUSTOMER` (`8,554` unique borrowers)
- `DIM_DATE` (`1,096` calendar dates, 2023–2025)
- `DIM_LOAN_PURPOSE` (`7` categories)
- `DIM_LOAN_GRADE` (`7` underwriting tiers A–G)

## 8. Implementation
Modular Python pipeline in `src/` orchestrated cleanly by `python -m src.run_pipeline`, backed by `src/config.py` for centralized student details, design palette, and analytical constants.

## 9. Python Analysis
Portfolio KPIs computed dynamically in `reports/kpis.json` with high-resolution PNG charts in `assets/charts/`:
- **Total Loans:** `12,000` | **Eligible Loans:** `9,414` | **Total Borrowers:** `8,554`
- **Defaulted Loans:** `1,922` | **Default Rate:** `20.42%`
- **Total Loan Amount:** `$224,052,100.00` | **Outstanding Balance:** `$52,251,567.12`
- **Average Loan Amount:** `$18,671.01` | **Average Credit Score:** `691.7` | **High-Risk Loans:** `5,958`

## 10. SQL Analysis
Ten curated queries in `sql/queries.sql` (exported to `data/reports/sql_exports/`) and five views in `sql/views/analytical_views.sql` demonstrate `JOIN`, `GROUP BY`, `CASE`, subqueries, and `LAG()` month-over-month trend computation. Complete Oracle SQL 19c DDL, SQL*Loader control scripts, views, and queries reside in `sql/oracle/`.

## 11. Power BI Dashboard
Delivered in `powerbi/`: normalized star-schema CSVs (`powerbi/datasets/`), 14 standardized DAX measures (`dax_measures.dax`), custom fintech theme (`theme.json`), data-model steps (`data_model.md`), and 4-page layout/slicer/drill-through blueprint (`setup_guide.md`). No `.pbix` binary was fabricated because Power BI Desktop was absent in the environment.

## 12. Streamlit Dashboard (`LOAN INTELLIGENCE`)
Built a 12-page enterprise fintech web application (`app/streamlit_app.py`) with dark navy sidebar, persistent 9-dimension filter toolbar, numerator/denominator Plotly tooltips, read-only SQL workbench, educational risk simulator, and all 3 mandatory drill-down workflows:
1. `Loan Grade → Loan Status → Loan Details`
2. `Income Band → Loan Purpose → Loan Details`
3. `Risk Category → Credit Score Range → Loan Details`

## 13. Results & Cross-Tool Reconciliation
Verified in `reports/reconciliation_report.csv`: Python and SQLite match across **all 22 reconciled metrics** (`Total Loans`, `Eligible Loans`, `Defaulted Loans`, `Overall Default Rate`, Grades `A–G`, 4 Income Bands, and 7 Purposes) with **`0.0000` difference**. Excel formula evaluation and Power BI Desktop connections are honestly reported as `NOT VERIFIED` and `NOT CONNECTED` respectively.

## 14. Insights and Recommendations
1. Grade `G` (`69.51%`) and Grade `F` (`54.33%`) default rates exceed Grade `A` (`1.77%`) by over `30×`; enforce LTI caps (`<=0.35`) on Grades `E–G`.
2. `Low Income (<$35K)` borrowers (`35.14%`) default at `4.5×` the rate of `High Income ($100K+)` (`7.84%`).
3. `Small Business` (`28.07%`) and `Debt Consolidation` (`22.33%`) require tighter underwriting verification than `Auto` (`14.66%`).
4. Prospective risk bands cleanly stratify risk (`1.52%` Low → `7.23%` Moderate → `30.17%` High → `65.92%` Critical).

## 15. Testing
All 16 tests in `tests/test_pipeline.py` passed (`reports/test_results.csv`), covering primary keys, completeness, ranges, Python-vs-SQL matching, referential integrity, risk scoring non-leakage, all 3 mandatory defect cases (missing income, extreme loan amounts, inconsistent statuses), empty datasets, zero denominators, read-only SQL security, and headless 12-page Streamlit startup.

## 16. Limitations
- Primary dataset is synthetic (`seed=202606`) rather than live banking records.
- Oracle SQL 19c, Excel COM recalculation, and Power BI Desktop engines were not locally connected/verified in runtime.
- Risk Assessment Simulator is strictly educational.

## 17. Conclusion
The completed **LOAN INTELLIGENCE** platform fulfills every Project No. 6 analytical, architectural, testing, and BI requirement with full transparency and reproducibility.

## 18. References
1. UCI Statlog (German Credit Data), CC BY 4.0: [https://archive.ics.uci.edu/dataset/144/statlog+german+credit+data](https://archive.ics.uci.edu/dataset/144/statlog+german+credit+data)
2. UCI Default of Credit Card Clients, CC BY 4.0: [https://archive.ics.uci.edu/dataset/350/default+of+credit+card+clients](https://archive.ics.uci.edu/dataset/350/default+of+credit+card+clients)
3. Kaggle Credit Risk Dataset, CC0 Public Domain: [https://www.kaggle.com/datasets/laotse/credit-risk-dataset](https://www.kaggle.com/datasets/laotse/credit-risk-dataset)
4. Python, Pandas, NumPy, SQLite, Streamlit, Plotly, Matplotlib, Seaborn, OpenPyXL, ReportLab, Pytest.
5. AI Assistance Disclosure: AI coding assistance supported scaffolding, documentation synthesis, and automated QA under student authorship and verification.
