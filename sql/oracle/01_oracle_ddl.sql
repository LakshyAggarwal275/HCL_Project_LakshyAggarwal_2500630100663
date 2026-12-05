-- ============================================================================
-- LOAN INTELLIGENCE — ORACLE SQL 19c COMPATIBLE DDL
-- Project No. 6: Loan Default Analysis and Risk Dashboard
-- Submitted by Lakshy Aggarwal | Roll No: 2500320100663 | CSE-22
-- ============================================================================

-- Safe re-run drops (ignore ORA-00942 if tables do not yet exist)
BEGIN EXECUTE IMMEDIATE 'DROP VIEW VW_MONTHLY_DEFAULT_TRENDS'; EXCEPTION WHEN OTHERS THEN NULL; END;
/
BEGIN EXECUTE IMMEDIATE 'DROP VIEW VW_DEFAULT_BY_PURPOSE'; EXCEPTION WHEN OTHERS THEN NULL; END;
/
BEGIN EXECUTE IMMEDIATE 'DROP VIEW VW_DEFAULT_BY_INCOME_BAND'; EXCEPTION WHEN OTHERS THEN NULL; END;
/
BEGIN EXECUTE IMMEDIATE 'DROP VIEW VW_DEFAULT_BY_GRADE'; EXCEPTION WHEN OTHERS THEN NULL; END;
/
BEGIN EXECUTE IMMEDIATE 'DROP VIEW VW_LOAN_ANALYTICS_FULL'; EXCEPTION WHEN OTHERS THEN NULL; END;
/
BEGIN EXECUTE IMMEDIATE 'DROP TABLE FACT_LOANS CASCADE CONSTRAINTS'; EXCEPTION WHEN OTHERS THEN NULL; END;
/
BEGIN EXECUTE IMMEDIATE 'DROP TABLE DIM_CUSTOMER CASCADE CONSTRAINTS'; EXCEPTION WHEN OTHERS THEN NULL; END;
/
BEGIN EXECUTE IMMEDIATE 'DROP TABLE DIM_DATE CASCADE CONSTRAINTS'; EXCEPTION WHEN OTHERS THEN NULL; END;
/
BEGIN EXECUTE IMMEDIATE 'DROP TABLE DIM_LOAN_PURPOSE CASCADE CONSTRAINTS'; EXCEPTION WHEN OTHERS THEN NULL; END;
/
BEGIN EXECUTE IMMEDIATE 'DROP TABLE DIM_LOAN_GRADE CASCADE CONSTRAINTS'; EXCEPTION WHEN OTHERS THEN NULL; END;
/

CREATE TABLE DIM_CUSTOMER (
    customer_id        VARCHAR2(20)  CONSTRAINT pk_dim_customer PRIMARY KEY,
    age                NUMBER(3)     NOT NULL CONSTRAINT chk_cust_age CHECK (age BETWEEN 18 AND 100),
    gender             VARCHAR2(16)  NOT NULL CONSTRAINT chk_cust_gender CHECK (gender IN ('Male', 'Female', 'Other')),
    employment_type    VARCHAR2(40)  NOT NULL,
    home_ownership     VARCHAR2(20)  NOT NULL CONSTRAINT chk_cust_home CHECK (home_ownership IN ('MORTGAGE', 'RENT', 'OWN', 'OTHER')),
    annual_income      NUMBER(12, 2) NOT NULL CONSTRAINT chk_cust_inc CHECK (annual_income > 0),
    income_band        VARCHAR2(40)  NOT NULL,
    credit_score       NUMBER(3)     NOT NULL CONSTRAINT chk_cust_cs CHECK (credit_score BETWEEN 300 AND 850),
    credit_score_range VARCHAR2(30)  NOT NULL
);

CREATE TABLE DIM_DATE (
    date_key         NUMBER(8)    CONSTRAINT pk_dim_date PRIMARY KEY,
    full_date        DATE         NOT NULL CONSTRAINT uq_dim_date_full UNIQUE,
    issue_year       NUMBER(4)    NOT NULL,
    issue_month_num  NUMBER(2)    NOT NULL CONSTRAINT chk_date_month CHECK (issue_month_num BETWEEN 1 AND 12),
    month_name       VARCHAR2(15) NOT NULL,
    issue_year_month VARCHAR2(7)  NOT NULL,
    issue_quarter    VARCHAR2(7)  NOT NULL
);

CREATE TABLE DIM_LOAN_PURPOSE (
    purpose_id       NUMBER(4)    CONSTRAINT pk_dim_purpose PRIMARY KEY,
    loan_purpose     VARCHAR2(50) NOT NULL CONSTRAINT uq_dim_purpose_name UNIQUE,
    purpose_category VARCHAR2(40) NOT NULL
);

CREATE TABLE DIM_LOAN_GRADE (
    grade_code        VARCHAR2(2)  CONSTRAINT pk_dim_grade PRIMARY KEY
                                   CONSTRAINT chk_grade_code CHECK (grade_code IN ('A', 'B', 'C', 'D', 'E', 'F', 'G')),
    grade_tier        VARCHAR2(30) NOT NULL,
    grade_risk_weight NUMBER(5, 2) NOT NULL CONSTRAINT chk_grade_wt CHECK (grade_risk_weight > 0)
);

CREATE TABLE FACT_LOANS (
    loan_id                VARCHAR2(20)  CONSTRAINT pk_fact_loans PRIMARY KEY,
    customer_id            VARCHAR2(20)  NOT NULL,
    date_key               NUMBER(8)     NOT NULL,
    purpose_id             NUMBER(4)     NOT NULL,
    grade_code             VARCHAR2(2)   NOT NULL,
    loan_amount            NUMBER(12, 2) NOT NULL CONSTRAINT chk_fact_amt CHECK (loan_amount BETWEEN 500 AND 100000),
    loan_term_months       NUMBER(3)     NOT NULL CONSTRAINT chk_fact_term CHECK (loan_term_months IN (12, 24, 36, 48, 60)),
    interest_rate          NUMBER(5, 2)  NOT NULL CONSTRAINT chk_fact_rate CHECK (interest_rate BETWEEN 0 AND 50),
    debt_to_income_ratio   NUMBER(6, 2)  NOT NULL CONSTRAINT chk_fact_dti CHECK (debt_to_income_ratio >= 0),
    loan_to_income_ratio   NUMBER(8, 4)  NOT NULL CONSTRAINT chk_fact_lti CHECK (loan_to_income_ratio >= 0),
    existing_loans         NUMBER(3)     NOT NULL CONSTRAINT chk_fact_existing CHECK (existing_loans >= 0),
    loan_status            VARCHAR2(30)  NOT NULL CONSTRAINT chk_fact_status CHECK (
        loan_status IN ('Fully Paid', 'Current', 'Charged Off', 'Default', 'Late (31-120 days)', 'In Grace Period')
    ),
    is_eligible            NUMBER(1)     NOT NULL CONSTRAINT chk_fact_elig CHECK (is_eligible IN (0, 1)),
    default_flag           NUMBER(1)     NOT NULL CONSTRAINT chk_fact_def CHECK (default_flag IN (0, 1)),
    total_payment          NUMBER(14, 2) NOT NULL CONSTRAINT chk_fact_pay CHECK (total_payment >= 0),
    outstanding_balance    NUMBER(14, 2) NOT NULL CONSTRAINT chk_fact_bal CHECK (outstanding_balance >= 0),
    risk_score             NUMBER(5, 2)  NOT NULL CONSTRAINT chk_fact_rscore CHECK (risk_score BETWEEN 0 AND 100),
    risk_category          VARCHAR2(20)  NOT NULL CONSTRAINT chk_fact_rcat CHECK (
        risk_category IN ('Low Risk', 'Moderate Risk', 'High Risk', 'Critical Risk')
    ),
    income_imputed_flag    NUMBER(1)     NOT NULL CONSTRAINT chk_fact_iimp CHECK (income_imputed_flag IN (0, 1)),
    grade_imputed_flag     NUMBER(1)     NOT NULL CONSTRAINT chk_fact_gimp CHECK (grade_imputed_flag IN (0, 1)),
    default_flag_corrected NUMBER(1)     NOT NULL CONSTRAINT chk_fact_dcorr CHECK (default_flag_corrected IN (0, 1)),
    CONSTRAINT fk_fact_customer FOREIGN KEY (customer_id) REFERENCES DIM_CUSTOMER (customer_id),
    CONSTRAINT fk_fact_date     FOREIGN KEY (date_key)    REFERENCES DIM_DATE (date_key),
    CONSTRAINT fk_fact_purpose  FOREIGN KEY (purpose_id)  REFERENCES DIM_LOAN_PURPOSE (purpose_id),
    CONSTRAINT fk_fact_grade    FOREIGN KEY (grade_code)  REFERENCES DIM_LOAN_GRADE (grade_code)
);

CREATE INDEX idx_ora_fact_customer ON FACT_LOANS (customer_id);
CREATE INDEX idx_ora_fact_date     ON FACT_LOANS (date_key);
CREATE INDEX idx_ora_fact_purpose  ON FACT_LOANS (purpose_id);
CREATE INDEX idx_ora_fact_grade    ON FACT_LOANS (grade_code);
CREATE INDEX idx_ora_fact_risk     ON FACT_LOANS (risk_category);
