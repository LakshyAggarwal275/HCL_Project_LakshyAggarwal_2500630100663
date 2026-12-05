# Viva Preparation, Beginner Explanations & Demo Presentation Script (Phase P18)
**Project No. 6 — Loan Default Analysis and Risk Dashboard (`LOAN INTELLIGENCE`)**  
**Submitted by Lakshy Aggarwal** | Roll No: `2500320100663` | Class: `CSE-22` (`B.Tech 2nd Year CSE`)  
**Evaluation Institution:** HCLTech Career Shaper | **GitHub Username:** `LakshyAggarwal275`  
**GitHub Repository:** [**<u>https://github.com/LakshyAggarwal275/HCL_Project_LakshyAggarwal_2500630100663</u>**](https://github.com/LakshyAggarwal275/HCL_Project_LakshyAggarwal_2500630100663)

---

## Part A — Beginner-Friendly Concept Explanations

### 1. Python Code Architecture
The project is structured into modular scripts inside `src/` rather than one giant script. `src/config.py` holds centralized constants (student details, color palette, thresholds, file paths), while dedicated modules handle dataset generation (`data_generator.py`), cleaning (`data_cleaning.py`), feature engineering (`feature_engineering.py`), risk scoring (`risk_scoring.py`), KPI aggregation (`kpi_calculations.py`), database loading (`database.py`), Excel creation (`create_excel_dashboard.py`), reconciliation (`reconciliation.py`), PDF reporting (`generate_reports.py`), and orchestration (`run_pipeline.py`).

### 2. Pandas Operations
Pandas treats tabular CSV data like programmable Excel tables called **DataFrames**. We use:
- `pd.read_csv()` and `.to_csv()` for ingestion and output.
- `.duplicated(subset=["loan_id"], keep="first")` to isolate duplicate IDs.
- `.groupby()` + `.agg()` to summarize loan counts, eligible defaults, and dollar principal by grade, income, and purpose.
- `.cut()` to convert continuous numbers (`annual_income`, `credit_score`, `risk_score`) into categorical bands (`income_band`, `credit_score_range`, `risk_category`).

### 3. Data Cleaning Rules
Raw financial datasets have errors. Rather than silently deleting bad rows, our cleaning script separates anomalies into two streams:
- **Fixable anomalies** (standardized in-place with audit flags): missing income imputed by employment-type median (`income_imputed_flag`), missing loan grade derived from validated credit score (`grade_imputed_flag`), status aliases (`"Paid"` → `"Fully Paid"`), casing/whitespace typos, alternate date formats, and out-of-sync `default_flag`.
- **Unrecoverable anomalies** (moved to `data/rejected/rejected_loans.csv` with explicit `rejection_reason`): duplicate `loan_id`, negative/extreme `loan_amount` (`<$500` or `>$100,000`), invalid credit scores (`<300` or `>850`), unparseable dates, and unrecognized status strings (`UNKNOWN_CODE`).

### 4. Feature Engineering & Prospective Risk Bands
We derive `loan_to_income_ratio` (`loan_amount / annual_income`), `income_band`, `credit_score_range`, `is_eligible`, and `risk_score` (`0–100`). To prevent **data leakage** and **demographic bias**, `risk_score` only uses origination credit traits (`credit_score`, `debt_to_income_ratio`, `loan_to_income_ratio`, `loan_grade`, `existing_loans`, `loan_term_months`), never `loan_status`, `default_flag`, `age`, or `gender`. Scores classify borrowers into `Low Risk (<25)`, `Moderate Risk (25–44.99)`, `High Risk (45–64.99)`, and `Critical Risk (≥65)`.

### 5. SQL Queries & Star Schema
Instead of repeating customer and date text in every row, the warehouse uses a 5-table **Star Schema**: one central `FACT_LOANS` table (`12,000` loans) linked via foreign keys to `DIM_CUSTOMER`, `DIM_DATE`, `DIM_LOAN_PURPOSE`, and `DIM_LOAN_GRADE`. Analytical queries use `JOIN`, `GROUP BY`, `CASE`, subqueries, and the `LAG()` window function to compare monthly default rates against the prior month. Both SQLite (`sql/schema.sql`) and Oracle 19c (`sql/oracle/`) DDL scripts are provided.

### 6. DAX Measures & Power BI Relationships
In Power BI, dimensions filter `FACT_LOANS` along `1 → *` single-direction relationships (`DIM_DATE` marked as Date Table). DAX measures calculate dynamic metrics at query time: e.g., `Default Rate (%) = IF(EligCount > 0, DIVIDE(DefCount, EligCount, 0) * 100, 0)`, ensuring filters and slicers automatically recompute the numerator and denominator cleanly without division-by-zero errors.

### 7. Default Rate Calculation
Not every active loan knows its final fate yet (`Current` or `In Grace Period` loans are still being repaid). Therefore:
- **Eligible Loans (`is_eligible = 1`)** = `Fully Paid` + `Charged Off` + `Default` (`9,414` loans).
- **Defaulted Eligible Loans** = `Charged Off` + `Default` (`1,922` loans).
- **Default Rate (%)** = `(1,922 / 9,414) × 100 = 20.42%`.

---

## Part B — 55 Viva Questions & Clear Answers

### Category 1: Basic Project & Domain Questions (Q1–Q12)
1. **Q: What is the title and objective of Project No. 6?**  
   **A:** *Loan Default Analysis and Risk Dashboard (`LOAN INTELLIGENCE`)* in the Banking and Finance domain. Its goal is to clean raw loan records, model them in a star schema, calculate consistent KPIs and risk bands, and visualize insights across Streamlit, SQL, Excel, and Power BI.
2. **Q: What is a loan default?**  
   **A:** A loan default occurs when a borrower fails to meet contractual repayment obligations and the account enters `Default` or gets written off as `Charged Off`.
3. **Q: Why can't we use raw loan datasets directly in dashboards?**  
   **A:** Raw feeds contain duplicates, missing annual incomes, negative/extreme loan amounts, invalid credit scores, and inconsistent status labels that skew totals and default percentages.
4. **Q: How many records are in your dataset, and how many borrowers are there?**  
   **A:** `12,250` raw synthetic records clean down to `12,000` validated loan accounts (`250` quarantined), representing `8,554` unique borrowers across `2023–2025`.
5. **Q: Why is `Total Borrowers` (8,554) smaller than `Total Loans` (12,000)?**  
   **A:** Some borrowers hold more than one loan over the 3-year window, so `COUNT(loan_id)` counts loans while `COUNT(DISTINCT customer_id)` counts unique customers.
6. **Q: What is the difference between `Fully Paid`, `Current`, and `Charged Off`?**  
   **A:** `Fully Paid` means the borrower repaid the loan completely; `Current` means the loan is active and on-schedule; `Charged Off` means the lender wrote off the delinquent loan as a loss.
7. **Q: What is Debt-to-Income (DTI) ratio?**  
   **A:** DTI is the percentage of a borrower's monthly gross income consumed by recurring monthly debt payments (`Monthly Debt / Monthly Income × 100`).
8. **Q: What is Loan-to-Income (LTI) ratio?**  
   **A:** LTI compares requested principal to annual income (`loan_amount / annual_income`), measuring loan affordability.
9. **Q: What is the overall portfolio default rate in your project?**  
   **A:** `20.42%`, calculated as `1,922` defaulted eligible loans divided by `9,414` matured eligible loans.
10. **Q: Why did you choose `$` (USD) as the currency unit?**  
    **A:** To align loan amounts (`$1,500–$45,000`) and annual incomes with public peer-to-peer consumer loan benchmarks like LendingClub and Kaggle's Credit Risk Dataset, explicitly documented in `src/config.py`.
11. **Q: Are your synthetic and public reference datasets mixed together?**  
    **A:** No. The public UCI German Credit reference dataset (`CC BY 4.0`) is kept strictly separate in `data/raw/public_reference/` and never mixed into `FACT_LOANS`.
12. **Q: Why is the Risk Assessment Simulator labeled educational?**  
    **A:** Because it illustrates how origination credit indicators translate into prospective risk bands academically; it is not a certified banking underwriting or regulatory approval engine.

### Category 2: Intermediate Analytics & Data Cleaning Questions (Q13–Q25)
13. **Q: Why do you exclude `Current` and `In Grace Period` loans from the Default Rate denominator?**  
    **A:** In-flight loans have not reached final repayment maturity yet; dividing defaults by all loans including brand-new `Current` accounts artificially dilutes the true default rate.
14. **Q: How did you handle missing `annual_income` (Mandatory Test Case 1)?**  
    **A:** First we check if the same `customer_id` has another valid loan with income; otherwise we impute using the `employment_type` median (or global median fallback) and set `income_imputed_flag = 1`.
15. **Q: How did you handle extreme loan amounts (Mandatory Test Case 2)?**  
    **A:** `detect_extreme_loan_amounts()` flags amounts `< $500` (including negative/zero values) or `> $100,000` and quarantines them into `data/rejected/rejected_loans.csv` with reason `EXTREME_OR_INVALID_LOAN_AMOUNT`.
16. **Q: How did you handle inconsistent loan status codes (Mandatory Test Case 3)?**  
    **A:** Known casing/abbreviation aliases (`charged_off`, `Paid`, `curr`, `Grace`) are mapped via `STATUS_CANONICAL_MAP`, while unrecognized strings (`UNKNOWN_CODE`, `VOID_99`) are quarantined as `UNRECOGNIZED_LOAN_STATUS`.
17. **Q: What does "zero silent deletion" mean in your ETL pipeline?**  
    **A:** Every raw record is either cleaned (`12,000`) or preserved in `rejected_loans.csv` (`250`) with its exact reason code, so `Clean + Rejected == Raw (12,250)` at all times.
18. **Q: How are missing `loan_grade` values recovered?**  
    **A:** Using a deterministic fallback mapping derived from the borrower's validated `credit_score` while marking `grade_imputed_flag = 1`.
19. **Q: Why did you synchronize `default_flag` during cleaning?**  
    **A:** Raw data included 45 rows where `default_flag` contradicted `loan_status`. Setting `default_flag = 1` strictly for `Charged Off` and `Default` eliminates metric bugs.
20. **Q: What are your four Income Band thresholds?**  
    **A:** `Low Income (<$35K)`, `Lower-Middle ($35K-$60K)`, `Upper-Middle ($60K-$100K)`, and `High Income ($100K+)`.
21. **Q: What happens in your dashboard if a user selects only `Current` loans?**  
    **A:** `Eligible Loans` becomes `0`; our zero-denominator guard returns `0.00%` cleanly with `0 / 0 eligible loans` instead of crashing with `ZeroDivisionError`.
22. **Q: How did you ensure `DIM_CUSTOMER` has no conflicting borrower profiles?**  
    **A:** Repeat loans for the same `customer_id` inherit consistent borrower attributes (`age`, `gender`, `employment_type`, `home_ownership`, `annual_income`, `credit_score`), verified in Python (`nunique == 1`).
23. **Q: Which three public loan datasets did you review in Phase P4?**  
    **A:** UCI Statlog German Credit (`CC BY 4.0`), UCI Default of Credit Card Clients (`CC BY 4.0`), and Kaggle Credit Risk Dataset `laotse/credit-risk-dataset` (`CC0: Public Domain`).
24. **Q: Why did you use a fixed random seed (`202606`)?**  
    **A:** A fixed seed ensures 100% deterministic reproducibility—anyone running `python -m src.run_pipeline` obtains identical records, KPIs, and reconciliation results.
25. **Q: How do you prevent data leakage in your `risk_score`?**  
    **A:** By excluding post-origination variables (`loan_status`, `default_flag`, `total_payment`, `outstanding_balance`) from `compute_prospective_risk_score_series()`, verified explicitly by a `pytest` unit test.

### Category 3: Technical SQL, Python, BI & Testing Questions (Q26–Q40)
26. **Q: Why did you design a Star Schema instead of one flat SQL table?**  
    **A:** A Star Schema avoids storing redundant customer/date strings across 12,000 rows, enforces referential integrity (`FOREIGN KEY` and `CHECK` constraints), and optimizes analytical `GROUP BY` joins in SQL and Power BI.
27. **Q: Explain the `LAG()` window function used in `Q4_monthly_default_trends`.**  
    **A:** `LAG(default_rate_pct) OVER (ORDER BY issue_year_month)` fetches the previous month's default rate on the same row so we can compute month-over-month percentage-point changes (`default_rate_pct - prev_month_default_rate_pct`).
28. **Q: How do your SQLite and Oracle 19c scripts differ?**  
    **A:** SQLite uses `TEXT`/`REAL`/`INTEGER` and `CASE WHEN SUM(is_eligible) > 0 ...`, whereas Oracle 19c uses `VARCHAR2`/`NUMBER`/`DATE`, `NVL(..., 0)`, `NULLIF(..., 0)`, `CREATE OR REPLACE VIEW`, and SQL*Loader `.ctl` control scripts.
29. **Q: How does the Streamlit SQL Analytics page prevent SQL injection or destructive queries?**  
    **A:** `validate_readonly_sql()` strips comments, enforces a single statement starting with `SELECT` or `WITH`, blocks write/DDL keywords (`DROP`, `DELETE`, `UPDATE`, `INSERT`, `ALTER`, `PRAGMA`), and opens SQLite in strict read-only URI mode (`?mode=ro`).
30. **Q: Why did you use `@st.cache_data` in Streamlit?**  
    **A:** Caching prevents re-reading the 12,000-row CSV and re-running SQL metadata queries on every widget click, keeping interactive filtering fast.
31. **Q: How do filters stay synchronized across pages in Streamlit?**  
    **A:** Filter values are stored in `st.session_state` (`flt_date_range`, `flt_grades`, etc.), initialized once by `init_filter_state()`, and shared across analytical pages with a one-click `Reset Filters` button.
32. **Q: What is the difference between `CALCULATE` and `ALLEXCEPT` in your Power BI DAX measures?**  
    **A:** `CALCULATE` modifies filter context (e.g., filtering `is_eligible = 1`), while `ALLEXCEPT(dim_loan_grade, dim_loan_grade[grade_code])` preserves the grade filter while clearing non-grade context for explicit grade-level comparison.
33. **Q: Why didn't you include a `.pbix` file or claim static Excel tables are PivotTables?**  
    **A:** Power BI Desktop and Excel COM recalculation were unavailable/blocked in the automated runtime, so per strict academic honesty rules we delivered Power BI-ready star-schema CSVs, DAX, JSON theme, and formula-driven Excel tables without fabricating a `.pbix` or fake PivotTable claims.
34. **Q: How does `reports/reconciliation_report.csv` verify cross-tool consistency?**  
    **A:** It runs Python KPI logic and SQLite queries independently on the same analytical dataset, confirms `Difference = 0.0000`, and honestly labels Power BI as `NOT CONNECTED` and uncached Excel cells as `NOT VERIFIED`.
35. **Q: What does `tests/conftest.py` do during `pytest` runs?**  
    **A:** It hooks into `pytest_runtest_logreport` and `pytest_sessionfinish` to write genuine pass/fail outcomes and timings for every executed test into `reports/test_results.csv`.
36. **Q: How do you test the Streamlit UI programmatically?**  
    **A:** Using `streamlit.testing.v1.AppTest`, which starts `app/streamlit_app.py` headlessly, clicks across all 12 navigation buttons, and asserts zero exceptions, complemented by multi-viewport browser QA.
37. **Q: How are PDFs generated in `src/generate_reports.py`?**  
    **A:** Using ReportLab `SimpleDocTemplate` with custom A4 headers/footers, page numbers, styled Navy/Teal tables, embedded high-DPI Matplotlib charts, and live dashboard screenshots.
38. **Q: What happens if someone runs `python -m src.run_pipeline` from scratch?**  
    **A:** It regenerates raw data, cleans and audits anomalies, computes features and risk scores, calculates KPIs, builds SQLite DB + SQL CSV exports, exports Power BI tables, builds the Data Dictionary, renders charts, generates the Excel workbook, runs reconciliation, and compiles PDFs reproducibly.
39. **Q: Why are `gender` and `age` excluded from `risk_score`?**  
    **A:** Responsible banking practice and fair-lending standards prohibit using protected demographic attributes in credit scoring decisions.
40. **Q: How did you structure the Excel workbook formulas?**  
    **A:** Every KPI and breakdown cell uses dynamic Excel formulas (`COUNTA`, `COUNTIF`, `COUNTIFS`, `SUMIF`, `AVERAGEIF`, `IFERROR`) pointing directly to `'Cleaned Data'`, paired with conditional color scales and embedded OpenPyXL charts.

### Category 4: Business Interpretation & Insights Questions (Q41–Q48)
41. **Q: Which loan grade has the highest default rate, and what does that imply?**  
    **A:** Grade `G` has the highest default rate (`69.51%`), vs. `1.77%` in Grade `A`—confirming that risk-based interest pricing (`~26.7%` vs `~7.2%`) aligns with loss probability, though Grades `F` and `G` warrant strict exposure caps.
42. **Q: Which loan purpose poses the highest credit risk?**  
    **A:** `Small Business` (`28.07%` default rate) followed by `Debt Consolidation` (`22.33%`), whereas `Auto` (`14.66%`) and `Medical` (`16.96%`) perform substantially better.
43. **Q: How strongly does borrower income affect default rate?**  
    **A:** `Low Income (<$35K)` borrowers default at `35.14%` compared with just `7.84%` for `High Income ($100K+)` borrowers—a `4.5×` difference driven by higher Loan-to-Income ratios.
44. **Q: What distinguishes `High Risk` / `Critical Risk` cohorts from `Low` / `Moderate Risk` borrowers?**  
    **A:** `Elevated Risk` (`High + Critical`) accounts exhibit lower average credit scores, higher DTI (`>25%`), steeper LTI ratios, and concentrated exposure in Grades `D–G`, resulting in `30.17%` (`High Risk`) and `65.92%` (`Critical Risk`) default rates vs. `1.52%` in `Low Risk`.
45. **Q: Which segment would you prioritize for early collection intervention?**  
    **A:** Borrowers in `High Risk` or `Critical Risk` bands who are currently in `Late (31-120 days)` or `In Grace Period`, particularly high-balance `Debt Consolidation` and `Small Business` loans.
46. **Q: Why does Grade C sometimes have more total defaulted loans than Grade G despite a lower default rate?**  
    **A:** Grade C has a much larger origination volume (`2,630` loans vs. `293` in Grade G), illustrating why analysts inspect both **Default Rate (%)** and **Absolute Default Count / Principal Exposure**.
47. **Q: What insights come from your Income × Loan Grade heatmap?**  
    **A:** Even within mid-tier incomes, moving from Grade `B` to Grade `E–G` multiplies default incidence, whereas combining `Low Income` with Grade `E–G` creates the portfolio's peak loss hotspot.
48. **Q: What business recommendation would you present to a Credit Risk Committee?**  
    **A:** Cap LTI at `≤ 0.35` for Grades `E–G`, require secondary cash-flow verification for `Small Business` loans, deploy early grace-period payment restructuring, and automate pre-ingestion data validation.

### Category 5: Project-Specific Walkthrough Questions (Q49–Q55)
49. **Q: Name all three mandatory drill-down workflows implemented in your Streamlit dashboard.**  
    **A:** (1) `Loan Grade → Loan Status → Loan Details` on Default Analysis; (2) `Income Band → Loan Purpose → Loan Details` on Income & Loan Analysis; (3) `Risk Category → Credit Score Range → Loan Details` on Risk Segmentation.
50. **Q: Where are all student and project constants stored?**  
    **A:** Centralized inside `src/config.py` (`STUDENT_INFO`, `PALETTE`, analytical thresholds, and path constants).
51. **Q: How many pages does your Streamlit app have, and how are they organized?**  
    **A:** `12` functional pages organized under four sidebar groups: `OVERVIEW` (2), `RISK INTELLIGENCE` (5), `DATA AND TOOLS` (3), and `PROJECT` (2).
52. **Q: How do tooltips display context in your Plotly default-rate charts?**  
    **A:** Every default-rate hover tooltip displays the exact percentage alongside its underlying numerator and denominator (`Defaulted / Eligible` counts).
53. **Q: How does `setup_project.bat` differ from `run_project.bat`?**  
    **A:** `setup_project.bat` creates/activates a virtual environment, installs dependencies via `python -m pip`, runs the full data/BI/PDF pipeline, and executes `pytest`; `run_project.bat` verifies generated artifacts and launches the Streamlit server at `http://localhost:8501`.
54. **Q: What are the key limitations of your current system?**  
    **A:** Primary data is synthetic rather than live bank feeds; Oracle SQL 19c and Power BI Desktop were not connected locally (so SQLite powers live queries and Power BI/Excel calculation verification are honestly flagged); and the risk model is heuristic/educational.
55. **Q: How would you scale this architecture for real production banking data?**  
    **A:** Replace CSV ingestion with scheduled Airflow/dbt jobs writing to Oracle/PostgreSQL, schedule model calibration with logistic regression / XGBoost backtesting on out-of-time cohorts, and connect Power BI Gateway to the production warehouse.

---

## Part C — Mock Viva Practice Guide
1. **3-Minute Opening Pitch:** Start with the Problem Statement (3 sentences) → explain the 12,250 raw → 12,000 clean + 250 rejected audit flow → show the Star Schema diagram → summarize overall `20.42%` default rate across Grades `A–G` and Risk Tiers.
2. **Live Demo Sequence:**
   - Open `Executive Overview`: show 10 KPIs + global filters (`Grade = E, F, G`) updating every chart dynamically, then click **Reset Filters**.
   - Open `Default Analysis`: demonstrate **Drill-Down 1** (`Grade D` → `Charged Off` → inspect single loan).
   - Open `Risk Segmentation`: run the **Educational Risk Simulator** live and demonstrate **Drill-Down 3**.
   - Open `SQL Analytics`: execute Query 4 (`LAG()` monthly trends) and verify attempting `DROP TABLE FACT_LOANS` gets blocked cleanly.
   - Open `Data Quality Monitor` & `Reports and Downloads`: show `250` quarantined records and downloadable PDFs/Excel.

---

## Part D — Demo Recording & Presentation Script (~4–5 Minutes)
- **[0:00–0:35] Intro & Context:** *"Hello evaluators, I am Lakshy Aggarwal (Roll No. 2500320100663, CSE-22). Here is Project No. 6 — Loan Intelligence: Credit Risk & Portfolio Analytics, built for HCLTech Career Shaper."*
- **[0:35–1:25] Data Pipeline & Data Quality Monitor:** Switch to **Data Quality Monitor**; highlight `12,250` raw records, `12,000` clean loans, `250` quarantined rows across extreme amounts, invalid scores, duplicates, and unrecognized statuses.
- **[1:25–2:20] Executive Overview & Portfolio Trends:** Switch to **Executive Overview**; walk through the `20.42%` default rate (`1,922 / 9,414`), Grade `A` (`1.77%`) to `G` (`69.51%`) curve, and demonstrate global filtering + Reset.
- **[2:20–3:15] Drill-Downs & Risk Simulator:** Demonstrate **Default Analysis** (`Grade -> Status -> Loan Inspector`), **Income & Loan Analysis** (`Income Band -> Purpose -> Loan Details`), and **Risk Segmentation** (test a high-DTI profile in the educational simulator).
- **[3:15–4:00] SQL Warehouse, Reconciliation & Deliverables:** Run a query on **SQL Analytics**, show zero-variance Python-vs-SQL reconciliation, and preview `Reports and Downloads` (`Loan_Default_Analysis_Report.pdf`, `loan_analysis_dashboard.xlsx`, Power BI DAX/datasets).
- **[4:00–4:20] Closing:** Summarize key business insights and thank evaluators.
