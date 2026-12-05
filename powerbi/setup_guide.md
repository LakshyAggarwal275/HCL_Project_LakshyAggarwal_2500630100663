# Power BI Report Design & Layout Guide (Phase P13)
**Project No. 6 — Loan Default Analysis and Risk Dashboard (`LOAN INTELLIGENCE`)**

## 1. Apply the Official Design System Theme
1. In Power BI Desktop → **View** → **Themes** dropdown → **Browse for themes** → select `powerbi/theme.json`.
2. This automatically applies Navy (`#0F172A`), Blue (`#2563EB`), Teal (`#0D9488`), Light Slate canvas (`#F1F5F9`), White `10px`-radius cards (`#FFFFFF`), and semantic status colors (`#16A34A`, `#F59E0B`, `#DC2626`).

---

## 2. Four-Page Report Blueprint

### Page 1: Executive Overview
- **Top Header Bar:** Navy banner (`#0F172A`) displaying **LOAN INTELLIGENCE — Executive Overview** and active date/grade slicers (`issue_year_month`, `grade_code`, `income_band`, `risk_category`).
- **KPI Card Row (5 Cards):** `Total Loans`, `Eligible Loans`, `Defaulted Loans`, `Default Rate (%)`, `Total Loan Amount`.
- **Visual Grid:**
  - *Line & Clustered Column Chart:* Monthly Loan Volume (`Total Loans`) vs. `Default Rate (%)` by `dim_date[issue_year_month]`.
  - *Donut Chart:* Portfolio Composition by `fact_loans[risk_category]`.
  - *Clustered Bar Chart:* `Default Rate (%)` by `dim_loan_grade[grade_code]`.
  - *Horizontal Bar Chart:* `Default Rate (%)` by `dim_loan_purpose[loan_purpose]`.

### Page 2: Default Analysis
- **Slicers:** `loan_grade`, `income_band`, `loan_purpose`, `loan_status`.
- **Visuals:**
  - *KPI Strip:* `Defaulted Loans`, `Default Rate (%)`, `Outstanding Balance`.
  - *Hierarchy Drill-Down Bar Chart:* Hierarchy `dim_loan_grade[grade_code]` → `fact_loans[loan_status]` (enable Drill Down icon on visual header).
  - *Column Chart:* `Default Rate (%)` by `dim_customer[income_band]`.
  - *Matrix Table:* Purpose × Grade Default Rate heatmap using conditional color scale (`#16A34A` → `#F59E0B` → `#DC2626`).

### Page 3: Borrower Risk Analysis
- **Slicers:** `risk_category`, `credit_score_range`, `employment_type`, `home_ownership`.
- **Visuals:**
  - *KPI Strip:* `Average Credit Score`, `High-Risk Loans`, `High-Risk Share (%)`.
  - *Hierarchy Drill-Down Visual:* `fact_loans[risk_category]` → `dim_customer[credit_score_range]`.
  - *Scatter Chart:* `credit_score` (X) vs `debt_to_income_ratio` (Y), colored by `risk_category`, sized by `loan_amount`.
  - *Matrix Heatmap:* `credit_score_range` × `risk_category` showing `Default Rate (%)`.

### Page 4: Portfolio and Data Quality
- **KPI Strip:** `Total Borrowers`, `Average Loan Amount`, `Outstanding Balance`.
- **Visuals:**
  - *Stacked Column Chart:* `Total Loan Amount` by `issue_quarter` and `loan_status`.
  - *Data Quality Cards & Table:* Import `data/reports/data_quality_log.csv` as an auxiliary audit table displaying rule IDs (`DQ-01`..`DQ-09`), affected rows, and action taken (`12,250 raw → 12,000 clean + 250 rejected`).

### Drill-Through Page: `Loan Details`
- Create a hidden 5th tab named **Loan Details**.
- Under **Drill through** fields, drag `fact_loans[loan_id]`, `dim_loan_grade[grade_code]`, `dim_loan_purpose[loan_purpose]`, and `fact_loans[risk_category]`.
- Add a multi-column **Table** showing `loan_id`, `customer_id`, `loan_grade`, `loan_purpose`, `annual_income`, `credit_score`, `loan_amount`, `loan_status`, `risk_score`, `risk_category`, `outstanding_balance`.
- Right-click any bar/segment on Pages 1–3 → **Drill through → Loan Details** to inspect matching loan records.
