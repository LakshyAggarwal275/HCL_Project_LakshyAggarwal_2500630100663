# Power BI Data Model & Click-by-Click Setup Guide (Phase P12)
**Project No. 6 — Loan Default Analysis and Risk Dashboard (`LOAN INTELLIGENCE`)**  
**Submitted by Lakshy Aggarwal** | Roll No: `2500320100663` | Class: `CSE-22`

> **Environment Status Note:** Power BI Desktop is not installed in the automated verification environment, so no `.pbix` binary was fabricated. All Power BI-ready star-schema CSV datasets, DAX measures, JSON theme, relationships, and step-by-step setup instructions are delivered ready to import directly into Power BI Desktop on Windows 11.

---

## 1. Click-by-Click CSV Import & Power Query Transformations

1. Open **Microsoft Power BI Desktop** → **Home** → **Get Data** → **Text/CSV**.
2. Import all five star-schema files from `powerbi/datasets/`:
   - `fact_loans.csv`
   - `dim_customer.csv`
   - `dim_date.csv`
   - `dim_loan_purpose.csv`
   - `dim_loan_grade.csv`
3. Click **Transform Data** to open **Power Query Editor** and verify for each table:
   - **Use First Row as Headers** is enabled on all 5 tables.
   - Set exact **Data Types**:
     - `fact_loans`: `loan_id` (Text), `customer_id` (Text), `date_key` (Whole Number), `purpose_id` (Whole Number), `grade_code` (Text), `loan_amount` / `total_payment` / `outstanding_balance` (Fixed Decimal / Currency `$`), `interest_rate` / `debt_to_income_ratio` / `loan_to_income_ratio` / `risk_score` (Decimal Number), `is_eligible` / `default_flag` (Whole Number).
     - `dim_customer`: `customer_id` (Text), `age` / `credit_score` (Whole Number), `annual_income` (Currency `$`).
     - `dim_date`: `date_key` (Whole Number), `full_date` (Date), `issue_year` / `issue_month_num` (Whole Number).
     - `dim_loan_purpose`: `purpose_id` (Whole Number), `loan_purpose` / `purpose_category` (Text).
     - `dim_loan_grade`: `grade_code` (Text), `grade_tier` (Text), `grade_risk_weight` (Decimal Number).
   - Click **Close & Apply**.

---

## 2. Building the Star Schema & Date Table

1. Switch to **Model View** in the left rail.
2. Create four **1-to-Many (`1:*`) single-direction** relationships flowing from dimensions to `fact_loans`:
   - `dim_customer[customer_id]` `1 → *` `fact_loans[customer_id]`
   - `dim_date[date_key]` `1 → *` `fact_loans[date_key]`
   - `dim_loan_purpose[purpose_id]` `1 → *` `fact_loans[purpose_id]`
   - `dim_loan_grade[grade_code]` `1 → *` `fact_loans[grade_code]`
3. **Mark as Date Table:** Right-click `dim_date` → **Mark as date table** → select `full_date` → **OK**.
4. Set sort-by columns for proper chart ordering:
   - Add a calculated sort column on `dim_customer`:
     ```dax
     Income Band Sort =
     SWITCH(
         dim_customer[income_band],
         "Low Income (<$35K)", 1,
         "Lower-Middle ($35K-$60K)", 2,
         "Upper-Middle ($60K-$100K)", 3,
         "High Income ($100K+)", 4, 5
     )
     ```
     Select `dim_customer[income_band]` → **Sort by column** → `Income Band Sort`.
   - On `fact_loans`, add:
     ```dax
     Risk Category Sort =
     SWITCH(
         fact_loans[risk_category],
         "Low Risk", 1,
         "Moderate Risk", 2,
         "High Risk", 3,
         "Critical Risk", 4, 5
     )
     ```
     Sort `fact_loans[risk_category]` by `Risk Category Sort`.

---

## 3. Plain-English Guide to Required DAX Measures

Create a dedicated `_Measures` table (**Enter Data** → name `_Measures`) and paste the formulas from `powerbi/dax_measures.dax`:

| Measure Name | Plain-English Explanation |
| :--- | :--- |
| **`Total Loans`** | Counts every loan record currently matching active slicers and filters. |
| **`Total Loan Amount`** | Sums total funded principal dollars (`loan_amount`) across selected loans. |
| **`Total Borrowers`** | Counts unique `customer_id` values so repeat borrowers are counted once. |
| **`Eligible Loans`** | Counts matured loans (`is_eligible = 1`: `Fully Paid`, `Charged Off`, `Default`) used as the denominator for Default Rate. |
| **`Defaulted Loans`** | Counts eligible loans that ended in `Charged Off` or `Default` (`default_flag = 1`). |
| **`Default Rate (%)`** | Divides `Defaulted Loans` by `Eligible Loans` and multiplies by 100, returning `0` safely when `Eligible Loans = 0`. |
| **`Average Loan Amount`** | Computes mean principal loan size across filtered records. |
| **`Average Credit Score`** | Computes mean borrower credit score from `dim_customer[credit_score]`. |
| **`Outstanding Balance`** | Sums remaining unpaid principal across filtered accounts. |
| **`Default Rate by Grade`** | Isolates grade-level default rate even when external non-grade filters are applied via `ALLEXCEPT(dim_loan_grade, ...)`. |
| **`Default Rate by Income Band`** | Evaluates default rate at the income-bracket grain using `ALLEXCEPT(dim_customer, dim_customer[income_band])`. |
| **`Default Rate by Purpose`** | Evaluates default rate at the loan-purpose grain using `ALLEXCEPT(dim_loan_purpose, dim_loan_purpose[loan_purpose])`. |
