# Oracle SQL 19c Execution Guide
**Project No. 6 — Loan Default Analysis and Risk Dashboard**

> **Environment Status:** Local application runtime uses embedded SQLite (`database/loan_analytics.db`) so the application works out-of-the-box without requiring Oracle Database Express/Enterprise installed locally. All scripts in `sql/oracle/` are 100% Oracle SQL 19c syntax-compliant (`NUMBER`, `VARCHAR2`, `DATE`, `NVL`, `NULLIF`, `LAG OVER`, `CREATE OR REPLACE VIEW`).

## Execution Sequence in Oracle SQL*Plus / SQL Developer

1. **Create Star Schema Tables & Constraints:**
   ```sql
   @sql/oracle/01_oracle_ddl.sql
   ```
2. **Load Normalized Star-Schema CSVs via SQL*Loader (`powerbi/datasets/`):**
   Load dimensions first (`dim_customer.csv`, `dim_date.csv`, `dim_loan_purpose.csv`, `dim_loan_grade.csv`), followed by `fact_loans.csv` using `02_oracle_load_ctl.ctl`.
   *(Note: Ensure `dim_date.csv` uses `YYYY-MM-DD` date mask `DATE 'YYYY-MM-DD'` during SQL*Loader import.)*
3. **Create Analytical Views:**
   ```sql
   @sql/oracle/03_oracle_views.sql
   ```
4. **Execute Analytical & Risk-Band Queries:**
   ```sql
   @sql/oracle/04_oracle_queries.sql
   ```
