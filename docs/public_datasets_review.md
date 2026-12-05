# Public Loan Datasets Review (Phase P4)
**Project No. 6 — Loan Default Analysis and Risk Dashboard**  
**Submitted by Lakshy Aggarwal** (`2500320100663`, `CSE-22`)

---

## 1. Comparative Evaluation of Three Verified Public Loan Datasets

| Criterion | Dataset 1: Statlog (German Credit Data) | Dataset 2: Default of Credit Card Clients | Dataset 3: Credit Risk Dataset (`laotse`) |
| :--- | :--- | :--- | :--- |
| **Dataset Name** | Statlog (German Credit Data) | Default of Credit Card Clients | Credit Risk Dataset (`laotse/credit-risk-dataset`) |
| **Verified Source Link** | [https://archive.ics.uci.edu/dataset/144/statlog+german+credit+data](https://archive.ics.uci.edu/dataset/144/statlog+german+credit+data) | [https://archive.ics.uci.edu/dataset/350/default+of+credit+card+clients](https://archive.ics.uci.edu/dataset/350/default+of+credit+card+clients) | [https://www.kaggle.com/datasets/laotse/credit-risk-dataset](https://www.kaggle.com/datasets/laotse/credit-risk-dataset) |
| **Platform** | UCI Machine Learning Repository | UCI Machine Learning Repository | Kaggle |
| **Licence / Usage Terms** | Creative Commons Attribution 4.0 International (**CC BY 4.0**) | Creative Commons Attribution 4.0 International (**CC BY 4.0**) | **CC0: Public Domain** |
| **Record Count** | 1,000 loan applications | 30,000 credit card accounts | ~32,581 credit records |
| **Key Available Columns** | `Checking Account Status`, `Duration` (months), `Credit History`, `Purpose`, `Credit Amount` (DM), `Savings`, `Employment Status`, `Installment Rate`, `Personal Status & Sex`, `Guarantors`, `Residence Duration`, `Property`, `Age`, `Other Installment Plans`, `Housing`, `Existing Credits`, `Job`, `Dependents`, `Telephone`, `Foreign Worker`, `Credit Risk` (`1=Good`, `2=Bad`) | `ID`, `LIMIT_BAL` (NT$), `SEX`, `EDUCATION`, `MARRIAGE`, `AGE`, `PAY_0`–`PAY_6` (repayment status), `BILL_AMT1`–`BILL_AMT6`, `PAY_AMT1`–`PAY_AMT6`, `default.payment.next.month` (`1=Yes`, `0=No`) | `person_age`, `person_income`, `person_home_ownership`, `person_emp_length`, `loan_intent`, `loan_grade`, `loan_amnt`, `loan_int_rate`, `loan_status`, `loan_percent_income`, `cb_person_default_on_file`, `cb_preson_cred_hist_length` |
| **Advantages** | Directly downloadable without authentication; well-studied banking benchmark; includes loan purpose, duration, housing, and credit amount. | Large sample size (30,000 rows); longitudinal 6-month repayment behavior; clear binary default indicator. | Directly models personal loans with `loan_grade` (A–G), `loan_intent`, `loan_int_rate`, `loan_amnt`, and `person_income`; compact and readable. |
| **Limitations** | Small size (1,000 rows); lacks explicit `loan_grade`, `annual_income`, `credit_score`, `loan_issue_date`, and multi-state `loan_status` (`Current`/`Charged Off`/`Fully Paid`); legacy coded categories (`A11`, `A43`) and pre-Euro currency (DM). | Revolving credit cards rather than installment loans; lacks `loan_grade`, `loan_purpose`, `annual_income`, `credit_score`, and `interest_rate`. | No issue dates for monthly time-series trend analysis (`LAG()` / monthly defaults); no `customer_id` for multi-loan borrower aggregation; no `outstanding_balance` or `total_payment`; requires Kaggle authentication to download programmatically. |
| **Suitability for Project No. 6** | **Reference Benchmark (Downloaded Separately):** Useful for domain feature comparison and validating risk patterns, stored strictly separate in `data/raw/public_reference/`. | **Low-Moderate Suitability:** Better suited for credit-card delinquency modeling than installment loan portfolio analytics. | **High Conceptual Alignment:** Provides realistic feature benchmarks (`loan_grade`, `loan_intent`, `loan_int_rate`), though missing time-series dates and balances required by our SRS. |

*(Additional Note on Industry Benchmarks: Historical LendingClub datasets such as `wordsforthewise/lending-club` on Kaggle contain 141 columns including `loan_amnt`, `int_rate`, `grade`, `annual_inc`, `loan_status`, `dti`, and `issue_d`, though large multi-gigabyte archives and user-mirror licensing constraints make a fixed-seed custom synthetic generator ideal for reproducible academic pipelines.)*

---

## 2. Dataset Architecture & Separation Policy

1. **Public Reference Dataset (`data/raw/public_reference/german_credit_public_reference.csv`):**  
   Derived directly from the official UCI Statlog (German Credit Data) repository (`CC BY 4.0`). Stored strictly separately for comparative benchmarking and never merged into the primary analytical warehouse.
2. **Designated Primary Analytical Dataset (`data/raw/loans_raw_synthetic.csv` / `submission_data/Lakshy_Loan_Default_Dataset.csv`):**  
   An original, 100% reproducible synthetic dataset (`RANDOM_SEED = 202606`, `12,250` raw rows yielding `12,000` cleaned records across `8,600` unique borrowers) containing all 20 mandatory fields (`loan_id` through `default_flag`), realistic multi-year origination dates (`2023-01-01` to `2025-12-31`), and controlled data-quality defects for end-to-end ETL verification.
3. **Single Source of Truth Policy:**  
   All cross-tool reconciliations (`Python`, `SQLite`, `Oracle SQL`, `Streamlit`, `Excel`, and `Power BI`) operate exclusively on the cleaned designated analytical dataset (`data/processed/loans_analytics_ready.csv`) so metric totals reconcile identically with zero variance.
