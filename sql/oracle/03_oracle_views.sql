-- ============================================================================
-- LOAN INTELLIGENCE — ORACLE SQL 19c ANALYTICAL VIEWS
-- ============================================================================

CREATE OR REPLACE VIEW VW_DEFAULT_BY_GRADE AS
SELECT
    g.grade_code AS loan_grade,
    g.grade_tier,
    COUNT(*) AS total_loans,
    SUM(f.is_eligible) AS eligible_loans,
    SUM(CASE WHEN f.is_eligible = 1 AND f.default_flag = 1 THEN 1 ELSE 0 END) AS defaulted_loans,
    ROUND(
        NVL(SUM(CASE WHEN f.is_eligible = 1 AND f.default_flag = 1 THEN 1 ELSE 0 END) * 100.0
            / NULLIF(SUM(f.is_eligible), 0), 0),
        2
    ) AS default_rate_pct,
    ROUND(SUM(f.loan_amount), 2) AS total_loan_amount,
    ROUND(AVG(f.interest_rate), 2) AS avg_interest_rate
FROM FACT_LOANS f
JOIN DIM_LOAN_GRADE g ON f.grade_code = g.grade_code
GROUP BY g.grade_code, g.grade_tier
ORDER BY g.grade_code;

CREATE OR REPLACE VIEW VW_DEFAULT_BY_INCOME_BAND AS
SELECT
    c.income_band,
    COUNT(*) AS total_loans,
    SUM(f.is_eligible) AS eligible_loans,
    SUM(CASE WHEN f.is_eligible = 1 AND f.default_flag = 1 THEN 1 ELSE 0 END) AS defaulted_loans,
    ROUND(
        NVL(SUM(CASE WHEN f.is_eligible = 1 AND f.default_flag = 1 THEN 1 ELSE 0 END) * 100.0
            / NULLIF(SUM(f.is_eligible), 0), 0),
        2
    ) AS default_rate_pct,
    ROUND(AVG(f.loan_amount), 2) AS avg_loan_amount,
    ROUND(AVG(f.debt_to_income_ratio), 2) AS avg_dti
FROM FACT_LOANS f
JOIN DIM_CUSTOMER c ON f.customer_id = c.customer_id
GROUP BY c.income_band;

CREATE OR REPLACE VIEW VW_DEFAULT_BY_PURPOSE AS
SELECT
    p.loan_purpose,
    p.purpose_category,
    COUNT(*) AS total_loans,
    SUM(f.is_eligible) AS eligible_loans,
    SUM(CASE WHEN f.is_eligible = 1 AND f.default_flag = 1 THEN 1 ELSE 0 END) AS defaulted_loans,
    ROUND(
        NVL(SUM(CASE WHEN f.is_eligible = 1 AND f.default_flag = 1 THEN 1 ELSE 0 END) * 100.0
            / NULLIF(SUM(f.is_eligible), 0), 0),
        2
    ) AS default_rate_pct,
    ROUND(SUM(f.loan_amount), 2) AS total_loan_amount,
    ROUND(SUM(f.outstanding_balance), 2) AS outstanding_balance
FROM FACT_LOANS f
JOIN DIM_LOAN_PURPOSE p ON f.purpose_id = p.purpose_id
GROUP BY p.loan_purpose, p.purpose_category;

CREATE OR REPLACE VIEW VW_MONTHLY_DEFAULT_TRENDS AS
WITH monthly_base AS (
    SELECT
        d.issue_year_month,
        COUNT(*) AS total_loans,
        SUM(f.is_eligible) AS eligible_loans,
        SUM(CASE WHEN f.is_eligible = 1 AND f.default_flag = 1 THEN 1 ELSE 0 END) AS defaulted_loans,
        ROUND(
            NVL(SUM(CASE WHEN f.is_eligible = 1 AND f.default_flag = 1 THEN 1 ELSE 0 END) * 100.0
                / NULLIF(SUM(f.is_eligible), 0), 0),
            2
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
FROM monthly_base
ORDER BY issue_year_month;
