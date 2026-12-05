-- ============================================================================
-- ORACLE SQL*LOADER CONTROL TEMPLATE FOR STAR SCHEMA CSV LOADING
-- Run after generating Power BI / Star Schema CSVs in powerbi/datasets/:
--   sqlldr userid=user/pass@orcl control=02_oracle_load_ctl.ctl log=load_fact.log
-- ============================================================================

OPTIONS (SKIP=1, DIRECT=TRUE, ERRORS=50)
LOAD DATA
INFILE '../../powerbi/datasets/fact_loans.csv'
BADFILE 'fact_loans.bad'
DISCARDFILE 'fact_loans.dsc'
TRUNCATE
INTO TABLE FACT_LOANS
FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"'
TRAILING NULLCOLS
(
    loan_id,
    customer_id,
    date_key,
    purpose_id,
    grade_code,
    loan_amount,
    loan_term_months,
    interest_rate,
    debt_to_income_ratio,
    loan_to_income_ratio,
    existing_loans,
    loan_status,
    is_eligible,
    default_flag,
    total_payment,
    outstanding_balance,
    risk_score,
    risk_category,
    income_imputed_flag,
    grade_imputed_flag,
    default_flag_corrected
)
