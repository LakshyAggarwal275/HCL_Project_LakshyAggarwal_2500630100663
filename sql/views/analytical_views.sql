-- ============================================================================
-- LOAN INTELLIGENCE — ANALYTICAL SQL VIEWS (SQLite 3)
-- ============================================================================

CREATE VIEW IF NOT EXISTS VW_LOAN_ANALYTICS_FULL AS
SELECT
    f.loan_id,
    f.customer_id,
    c.age,
    c.gender,
    c.employment_type,
    c.home_ownership,
    c.annual_income,
    c.income_band,
    c.credit_score,
    c.credit_score_range,
    d.full_date AS loan_issue_date,
    d.issue_year,
    d.issue_month_num,
    d.issue_year_month,
    d.issue_quarter,
    p.loan_purpose,
    p.purpose_category,
    g.grade_code AS loan_grade,
    g.grade_tier,
    f.loan_amount,
    f.loan_term_months,
    f.interest_rate,
    f.debt_to_income_ratio,
    f.loan_to_income_ratio,
    f.existing_loans,
    f.loan_status,
    f.is_eligible,
    f.default_flag,
    f.total_payment,
    f.outstanding_balance,
    f.risk_score,
    f.risk_category
FROM FACT_LOANS f
JOIN DIM_CUSTOMER c      ON f.customer_id = c.customer_id
JOIN DIM_DATE d          ON f.date_key    = d.date_key
JOIN DIM_LOAN_PURPOSE p  ON f.purpose_id  = p.purpose_id
JOIN DIM_LOAN_GRADE g    ON f.grade_code  = g.grade_code;

CREATE VIEW IF NOT EXISTS VW_DEFAULT_BY_GRADE AS
SELECT
    g.grade_code AS loan_grade,
    g.grade_tier,
    COUNT(*) AS total_loans,
    SUM(f.is_eligible) AS eligible_loans,
    SUM(CASE WHEN f.is_eligible = 1 AND f.default_flag = 1 THEN 1 ELSE 0 END) AS defaulted_loans,
    ROUND(
        CASE WHEN SUM(f.is_eligible) > 0
             THEN (SUM(CASE WHEN f.is_eligible = 1 AND f.default_flag = 1 THEN 1 ELSE 0 END) * 100.0) / SUM(f.is_eligible)
             ELSE 0.0
        END, 2
    ) AS default_rate_pct,
    ROUND(SUM(f.loan_amount), 2) AS total_loan_amount,
    ROUND(AVG(f.interest_rate), 2) AS avg_interest_rate
FROM FACT_LOANS f
JOIN DIM_LOAN_GRADE g ON f.grade_code = g.grade_code
GROUP BY g.grade_code, g.grade_tier
ORDER BY g.grade_code;

CREATE VIEW IF NOT EXISTS VW_DEFAULT_BY_INCOME_BAND AS
SELECT
    c.income_band,
    COUNT(*) AS total_loans,
    SUM(f.is_eligible) AS eligible_loans,
    SUM(CASE WHEN f.is_eligible = 1 AND f.default_flag = 1 THEN 1 ELSE 0 END) AS defaulted_loans,
    ROUND(
        CASE WHEN SUM(f.is_eligible) > 0
             THEN (SUM(CASE WHEN f.is_eligible = 1 AND f.default_flag = 1 THEN 1 ELSE 0 END) * 100.0) / SUM(f.is_eligible)
             ELSE 0.0
        END, 2
    ) AS default_rate_pct,
    ROUND(AVG(f.loan_amount), 2) AS avg_loan_amount,
    ROUND(AVG(f.debt_to_income_ratio), 2) AS avg_dti
FROM FACT_LOANS f
JOIN DIM_CUSTOMER c ON f.customer_id = c.customer_id
GROUP BY c.income_band;

CREATE VIEW IF NOT EXISTS VW_DEFAULT_BY_PURPOSE AS
SELECT
    p.loan_purpose,
    p.purpose_category,
    COUNT(*) AS total_loans,
    SUM(f.is_eligible) AS eligible_loans,
    SUM(CASE WHEN f.is_eligible = 1 AND f.default_flag = 1 THEN 1 ELSE 0 END) AS defaulted_loans,
    ROUND(
        CASE WHEN SUM(f.is_eligible) > 0
             THEN (SUM(CASE WHEN f.is_eligible = 1 AND f.default_flag = 1 THEN 1 ELSE 0 END) * 100.0) / SUM(f.is_eligible)
             ELSE 0.0
        END, 2
    ) AS default_rate_pct,
    ROUND(SUM(f.loan_amount), 2) AS total_loan_amount,
    ROUND(SUM(f.outstanding_balance), 2) AS outstanding_balance
FROM FACT_LOANS f
JOIN DIM_LOAN_PURPOSE p ON f.purpose_id = p.purpose_id
GROUP BY p.loan_purpose, p.purpose_category
ORDER BY default_rate_pct DESC;

CREATE VIEW IF NOT EXISTS VW_MONTHLY_DEFAULT_TRENDS AS
WITH monthly AS (
    SELECT
        d.issue_year_month,
        COUNT(*) AS total_loans,
        SUM(f.is_eligible) AS eligible_loans,
        SUM(CASE WHEN f.is_eligible = 1 AND f.default_flag = 1 THEN 1 ELSE 0 END) AS defaulted_loans,
        ROUND(
            CASE WHEN SUM(f.is_eligible) > 0
                 THEN (SUM(CASE WHEN f.is_eligible = 1 AND f.default_flag = 1 THEN 1 ELSE 0 END) * 100.0) / SUM(f.is_eligible)
                 ELSE 0.0
            END, 2
        ) AS default_rate_pct,
        ROUND(SUM(f.loan_amount), 2) AS total_loan_amount
    FROM FACT_LOANS f
    JOIN DIM_DATE d ON f.date_key = d.date_key
    GROUP BY d.issue_year_month
)
SELECT
    issue_year_month,
    total_loans,
    eligible_loans,
    defaulted_loans,
    default_rate_pct,
    LAG(default_rate_pct) OVER (ORDER BY issue_year_month) AS prev_month_default_rate_pct,
    ROUND(default_rate_pct - LAG(default_rate_pct) OVER (ORDER BY issue_year_month), 2) AS mom_change_pct_pts,
    total_loan_amount
FROM monthly
ORDER BY issue_year_month;
