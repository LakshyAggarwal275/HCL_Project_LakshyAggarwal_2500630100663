-- ============================================================================
-- LOAN INTELLIGENCE — STAR SCHEMA DDL (SQLite 3)
-- Project No. 6: Loan Default Analysis and Risk Dashboard
-- Submitted by Lakshy Aggarwal | Roll No: 2500320100663 | CSE-22
-- ============================================================================

PRAGMA foreign_keys = ON;

DROP VIEW IF EXISTS VW_LOAN_ANALYTICS_FULL;
DROP VIEW IF EXISTS VW_DEFAULT_BY_GRADE;
DROP VIEW IF EXISTS VW_DEFAULT_BY_INCOME_BAND;
DROP VIEW IF EXISTS VW_DEFAULT_BY_PURPOSE;
DROP VIEW IF EXISTS VW_MONTHLY_DEFAULT_TRENDS;

DROP TABLE IF EXISTS FACT_LOANS;
DROP TABLE IF EXISTS DIM_CUSTOMER;
DROP TABLE IF EXISTS DIM_DATE;
DROP TABLE IF EXISTS DIM_LOAN_PURPOSE;
DROP TABLE IF EXISTS DIM_LOAN_GRADE;

CREATE TABLE DIM_CUSTOMER (
    customer_id        TEXT PRIMARY KEY,
    age                INTEGER NOT NULL CHECK (age BETWEEN 18 AND 100),
    gender             TEXT NOT NULL CHECK (gender IN ('Male', 'Female', 'Other')),
    employment_type    TEXT NOT NULL,
    home_ownership     TEXT NOT NULL CHECK (home_ownership IN ('MORTGAGE', 'RENT', 'OWN', 'OTHER')),
    annual_income      REAL NOT NULL CHECK (annual_income > 0),
    income_band        TEXT NOT NULL,
    credit_score       INTEGER NOT NULL CHECK (credit_score BETWEEN 300 AND 850),
    credit_score_range TEXT NOT NULL
);

CREATE TABLE DIM_DATE (
    date_key         INTEGER PRIMARY KEY,
    full_date        TEXT NOT NULL UNIQUE,
    issue_year       INTEGER NOT NULL,
    issue_month_num  INTEGER NOT NULL CHECK (issue_month_num BETWEEN 1 AND 12),
    month_name       TEXT NOT NULL,
    issue_year_month TEXT NOT NULL,
    issue_quarter    TEXT NOT NULL
);

CREATE TABLE DIM_LOAN_PURPOSE (
    purpose_id       INTEGER PRIMARY KEY,
    loan_purpose     TEXT NOT NULL UNIQUE,
    purpose_category TEXT NOT NULL
);

CREATE TABLE DIM_LOAN_GRADE (
    grade_code        TEXT PRIMARY KEY CHECK (grade_code IN ('A', 'B', 'C', 'D', 'E', 'F', 'G')),
    grade_tier        TEXT NOT NULL,
    grade_risk_weight REAL NOT NULL CHECK (grade_risk_weight > 0)
);

CREATE TABLE FACT_LOANS (
    loan_id                TEXT PRIMARY KEY,
    customer_id            TEXT NOT NULL,
    date_key               INTEGER NOT NULL,
    purpose_id             INTEGER NOT NULL,
    grade_code             TEXT NOT NULL,
    loan_amount            REAL NOT NULL CHECK (loan_amount >= 500 AND loan_amount <= 100000),
    loan_term_months       INTEGER NOT NULL CHECK (loan_term_months IN (12, 24, 36, 48, 60)),
    interest_rate          REAL NOT NULL CHECK (interest_rate >= 0 AND interest_rate <= 50),
    debt_to_income_ratio   REAL NOT NULL CHECK (debt_to_income_ratio >= 0),
    loan_to_income_ratio   REAL NOT NULL CHECK (loan_to_income_ratio >= 0),
    existing_loans         INTEGER NOT NULL CHECK (existing_loans >= 0),
    loan_status            TEXT NOT NULL CHECK (
        loan_status IN ('Fully Paid', 'Current', 'Charged Off', 'Default', 'Late (31-120 days)', 'In Grace Period')
    ),
    is_eligible            INTEGER NOT NULL CHECK (is_eligible IN (0, 1)),
    default_flag           INTEGER NOT NULL CHECK (default_flag IN (0, 1)),
    total_payment          REAL NOT NULL CHECK (total_payment >= 0),
    outstanding_balance    REAL NOT NULL CHECK (outstanding_balance >= 0),
    risk_score             REAL NOT NULL CHECK (risk_score >= 0 AND risk_score <= 100),
    risk_category          TEXT NOT NULL CHECK (
        risk_category IN ('Low Risk', 'Moderate Risk', 'High Risk', 'Critical Risk')
    ),
    income_imputed_flag    INTEGER NOT NULL CHECK (income_imputed_flag IN (0, 1)),
    grade_imputed_flag     INTEGER NOT NULL CHECK (grade_imputed_flag IN (0, 1)),
    default_flag_corrected INTEGER NOT NULL CHECK (default_flag_corrected IN (0, 1)),
    FOREIGN KEY (customer_id) REFERENCES DIM_CUSTOMER (customer_id),
    FOREIGN KEY (date_key)    REFERENCES DIM_DATE (date_key),
    FOREIGN KEY (purpose_id)  REFERENCES DIM_LOAN_PURPOSE (purpose_id),
    FOREIGN KEY (grade_code)  REFERENCES DIM_LOAN_GRADE (grade_code)
);

CREATE INDEX idx_fact_customer ON FACT_LOANS (customer_id);
CREATE INDEX idx_fact_date     ON FACT_LOANS (date_key);
CREATE INDEX idx_fact_purpose  ON FACT_LOANS (purpose_id);
CREATE INDEX idx_fact_grade    ON FACT_LOANS (grade_code);
CREATE INDEX idx_fact_status   ON FACT_LOANS (loan_status);
CREATE INDEX idx_fact_risk     ON FACT_LOANS (risk_category);
