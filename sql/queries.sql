-- ============================================================================
-- LOAN INTELLIGENCE — ANALYTICAL SQL QUERIES (SQLite 3)
-- Project No. 6: Loan Default Analysis and Risk Dashboard
-- Submitted by Lakshy Aggarwal | Roll No: 2500320100663 | CSE-22
-- ============================================================================

-- @query: Q1_default_rate_by_grade | 1. Default Rate by Loan Grade | Evaluates eligible loans, defaulted counts, default rate %, and average pricing across Grades A-G.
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

-- @query: Q2_default_rate_by_income_band | 2. Default Rate by Income Band | Compares default incidence, average credit score, and loan amounts across borrower income brackets.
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
    ROUND(AVG(c.credit_score), 1) AS avg_credit_score
FROM FACT_LOANS f
JOIN DIM_CUSTOMER c ON f.customer_id = c.customer_id
GROUP BY c.income_band
ORDER BY CASE c.income_band
    WHEN 'Low Income (<$35K)' THEN 1
    WHEN 'Lower-Middle ($35K-$60K)' THEN 2
    WHEN 'Upper-Middle ($60K-$100K)' THEN 3
    WHEN 'High Income ($100K+)' THEN 4
    ELSE 5
END;

-- @query: Q3_default_rate_by_purpose | 3. Default Rate by Loan Purpose | Ranks borrowing purposes by eligible default rate alongside principal exposure and outstanding balance.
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

-- @query: Q4_monthly_default_trends | 4. Monthly Default Trends (LAG Window) | Tracks monthly origination volume, default rates, and month-over-month percentage-point shifts using LAG().
WITH monthly_base AS (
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
FROM monthly_base
ORDER BY issue_year_month;

-- @query: Q5_risk_category_distribution | 5. Risk Category Distribution | Summarizes portfolio share (via subquery) and observed default rates across the 4 prospective risk tiers.
SELECT
    f.risk_category,
    COUNT(*) AS total_loans,
    ROUND(COUNT(*) * 100.0 / (SELECT COUNT(*) FROM FACT_LOANS), 2) AS portfolio_share_pct,
    SUM(f.is_eligible) AS eligible_loans,
    SUM(CASE WHEN f.is_eligible = 1 AND f.default_flag = 1 THEN 1 ELSE 0 END) AS defaulted_loans,
    ROUND(
        CASE WHEN SUM(f.is_eligible) > 0
             THEN (SUM(CASE WHEN f.is_eligible = 1 AND f.default_flag = 1 THEN 1 ELSE 0 END) * 100.0) / SUM(f.is_eligible)
             ELSE 0.0
        END, 2
    ) AS default_rate_pct,
    ROUND(AVG(f.risk_score), 2) AS avg_risk_score,
    ROUND(SUM(f.outstanding_balance), 2) AS outstanding_balance
FROM FACT_LOANS f
GROUP BY f.risk_category
ORDER BY CASE f.risk_category
    WHEN 'Low Risk' THEN 1
    WHEN 'Moderate Risk' THEN 2
    WHEN 'High Risk' THEN 3
    WHEN 'Critical Risk' THEN 4
    ELSE 5
END;

-- @query: Q6_loan_portfolio_summary | 6. Loan Portfolio Executive Summary | Computes master portfolio KPIs in SQL for exact reconciliation with Python.
SELECT
    COUNT(*) AS total_loans,
    SUM(f.is_eligible) AS eligible_loans,
    COUNT(DISTINCT f.customer_id) AS total_borrowers,
    ROUND(SUM(f.loan_amount), 2) AS total_loan_amount,
    SUM(CASE WHEN f.is_eligible = 1 AND f.default_flag = 1 THEN 1 ELSE 0 END) AS defaulted_loans,
    ROUND(
        CASE WHEN SUM(f.is_eligible) > 0
             THEN (SUM(CASE WHEN f.is_eligible = 1 AND f.default_flag = 1 THEN 1 ELSE 0 END) * 100.0) / SUM(f.is_eligible)
             ELSE 0.0
        END, 2
    ) AS default_rate_pct,
    ROUND(AVG(f.loan_amount), 2) AS avg_loan_amount,
    ROUND(AVG(c.credit_score), 1) AS avg_credit_score,
    ROUND(SUM(f.outstanding_balance), 2) AS outstanding_balance,
    SUM(CASE WHEN f.risk_category IN ('High Risk', 'Critical Risk') THEN 1 ELSE 0 END) AS high_risk_loans
FROM FACT_LOANS f
JOIN DIM_CUSTOMER c ON f.customer_id = c.customer_id;

-- @query: Q7_high_vs_low_risk_comparison | 7. High-Risk vs. Low/Moderate-Risk Borrower Comparison | Contrasts borrower financial profiles and realized losses between elevated and lower risk segments.
SELECT
    CASE
        WHEN f.risk_category IN ('High Risk', 'Critical Risk') THEN 'Elevated Risk (High + Critical)'
        ELSE 'Controlled Risk (Low + Moderate)'
    END AS borrower_risk_tier,
    COUNT(*) AS total_loans,
    COUNT(DISTINCT f.customer_id) AS unique_borrowers,
    SUM(f.is_eligible) AS eligible_loans,
    SUM(CASE WHEN f.is_eligible = 1 AND f.default_flag = 1 THEN 1 ELSE 0 END) AS defaulted_loans,
    ROUND(
        CASE WHEN SUM(f.is_eligible) > 0
             THEN (SUM(CASE WHEN f.is_eligible = 1 AND f.default_flag = 1 THEN 1 ELSE 0 END) * 100.0) / SUM(f.is_eligible)
             ELSE 0.0
        END, 2
    ) AS default_rate_pct,
    ROUND(AVG(c.annual_income), 2) AS avg_annual_income,
    ROUND(AVG(c.credit_score), 1) AS avg_credit_score,
    ROUND(AVG(f.debt_to_income_ratio), 2) AS avg_dti_pct,
    ROUND(AVG(f.loan_to_income_ratio), 4) AS avg_lti_ratio,
    ROUND(AVG(f.interest_rate), 2) AS avg_interest_rate
FROM FACT_LOANS f
JOIN DIM_CUSTOMER c ON f.customer_id = c.customer_id
GROUP BY borrower_risk_tier
ORDER BY default_rate_pct DESC;

-- @query: Q8_grade_status_drilldown | 8. Loan Grade by Status Matrix | Cross-tabulates loan grade and canonical loan status for Drill-Down Workflow 1 verification.
SELECT
    g.grade_code AS loan_grade,
    f.loan_status,
    COUNT(*) AS loan_count,
    ROUND(SUM(f.loan_amount), 2) AS total_principal,
    ROUND(SUM(f.outstanding_balance), 2) AS outstanding_balance,
    ROUND(AVG(c.credit_score), 1) AS avg_credit_score
FROM FACT_LOANS f
JOIN DIM_LOAN_GRADE g ON f.grade_code = g.grade_code
JOIN DIM_CUSTOMER c ON f.customer_id = c.customer_id
GROUP BY g.grade_code, f.loan_status
ORDER BY g.grade_code, loan_count DESC;

-- @query: Q9_credit_score_risk_matrix | 9. Credit Score Range by Risk Category | Analyzes default incidence across FICO score brackets and prospective risk segments.
SELECT
    c.credit_score_range,
    f.risk_category,
    COUNT(*) AS total_loans,
    SUM(f.is_eligible) AS eligible_loans,
    SUM(CASE WHEN f.is_eligible = 1 AND f.default_flag = 1 THEN 1 ELSE 0 END) AS defaulted_loans,
    ROUND(
        CASE WHEN SUM(f.is_eligible) > 0
             THEN (SUM(CASE WHEN f.is_eligible = 1 AND f.default_flag = 1 THEN 1 ELSE 0 END) * 100.0) / SUM(f.is_eligible)
             ELSE 0.0
        END, 2
    ) AS default_rate_pct
FROM FACT_LOANS f
JOIN DIM_CUSTOMER c ON f.customer_id = c.customer_id
GROUP BY c.credit_score_range, f.risk_category
ORDER BY c.credit_score_range, f.risk_category;

-- @query: Q10_above_avg_defaulted_loans | 10. High-Exposure Defaulted Loans (Subquery) | Lists top defaulted loans whose principal exceeds the overall portfolio average loan amount.
SELECT
    f.loan_id,
    f.customer_id,
    g.grade_code AS loan_grade,
    p.loan_purpose,
    c.income_band,
    f.loan_amount,
    f.outstanding_balance,
    c.credit_score,
    f.risk_category,
    f.loan_status
FROM FACT_LOANS f
JOIN DIM_CUSTOMER c ON f.customer_id = c.customer_id
JOIN DIM_LOAN_GRADE g ON f.grade_code = g.grade_code
JOIN DIM_LOAN_PURPOSE p ON f.purpose_id = p.purpose_id
WHERE f.default_flag = 1
  AND f.loan_amount > (SELECT AVG(loan_amount) FROM FACT_LOANS)
ORDER BY f.outstanding_balance DESC, f.loan_amount DESC
LIMIT 50;
