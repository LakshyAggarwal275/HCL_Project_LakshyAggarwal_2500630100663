-- ============================================================================
-- LOAN INTELLIGENCE — ORACLE SQL 19c RISK-BAND & ANALYTICAL QUERIES
-- Submitted by Lakshy Aggarwal | Roll No: 2500320100663 | CSE-22
-- ============================================================================

-- 1. Default Rate by Loan Grade
SELECT * FROM VW_DEFAULT_BY_GRADE;

-- 2. Default Rate by Income Band
SELECT
    c.income_band,
    COUNT(*) AS total_loans,
    SUM(f.is_eligible) AS eligible_loans,
    SUM(CASE WHEN f.is_eligible = 1 AND f.default_flag = 1 THEN 1 ELSE 0 END) AS defaulted_loans,
    ROUND(
        NVL(SUM(CASE WHEN f.is_eligible = 1 AND f.default_flag = 1 THEN 1 ELSE 0 END) * 100.0
            / NULLIF(SUM(f.is_eligible), 0), 0),
        2
    ) AS default_rate_pct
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

-- 3. Default Rate by Loan Purpose
SELECT * FROM VW_DEFAULT_BY_PURPOSE ORDER BY default_rate_pct DESC;

-- 4. Monthly Default Trends with LAG Window Function
SELECT * FROM VW_MONTHLY_DEFAULT_TRENDS;

-- 5. Oracle Risk-Band Query (Dynamic CASE Risk Segmentation + Subquery Share)
SELECT
    f.risk_category,
    COUNT(*) AS total_loans,
    ROUND(COUNT(*) * 100.0 / (SELECT COUNT(*) FROM FACT_LOANS), 2) AS portfolio_share_pct,
    SUM(f.is_eligible) AS eligible_loans,
    SUM(CASE WHEN f.is_eligible = 1 AND f.default_flag = 1 THEN 1 ELSE 0 END) AS defaulted_loans,
    ROUND(
        NVL(SUM(CASE WHEN f.is_eligible = 1 AND f.default_flag = 1 THEN 1 ELSE 0 END) * 100.0
            / NULLIF(SUM(f.is_eligible), 0), 0),
        2
    ) AS default_rate_pct,
    ROUND(AVG(f.risk_score), 2) AS avg_risk_score
FROM FACT_LOANS f
GROUP BY f.risk_category
ORDER BY CASE f.risk_category
    WHEN 'Low Risk' THEN 1
    WHEN 'Moderate Risk' THEN 2
    WHEN 'High Risk' THEN 3
    WHEN 'Critical Risk' THEN 4
    ELSE 5
END;

-- 6. Loan Portfolio Summary
SELECT
    COUNT(*) AS total_loans,
    SUM(f.is_eligible) AS eligible_loans,
    COUNT(DISTINCT f.customer_id) AS total_borrowers,
    ROUND(SUM(f.loan_amount), 2) AS total_loan_amount,
    SUM(CASE WHEN f.is_eligible = 1 AND f.default_flag = 1 THEN 1 ELSE 0 END) AS defaulted_loans,
    ROUND(
        NVL(SUM(CASE WHEN f.is_eligible = 1 AND f.default_flag = 1 THEN 1 ELSE 0 END) * 100.0
            / NULLIF(SUM(f.is_eligible), 0), 0),
        2
    ) AS default_rate_pct,
    ROUND(SUM(f.outstanding_balance), 2) AS outstanding_balance
FROM FACT_LOANS f;

-- 7. High-Risk vs Low/Moderate-Risk Borrower Comparison
SELECT
    CASE
        WHEN f.risk_category IN ('High Risk', 'Critical Risk') THEN 'Elevated Risk (High + Critical)'
        ELSE 'Controlled Risk (Low + Moderate)'
    END AS risk_cohort,
    COUNT(*) AS total_loans,
    SUM(f.is_eligible) AS eligible_loans,
    SUM(CASE WHEN f.is_eligible = 1 AND f.default_flag = 1 THEN 1 ELSE 0 END) AS defaulted_loans,
    ROUND(
        NVL(SUM(CASE WHEN f.is_eligible = 1 AND f.default_flag = 1 THEN 1 ELSE 0 END) * 100.0
            / NULLIF(SUM(f.is_eligible), 0), 0),
        2
    ) AS default_rate_pct,
    ROUND(AVG(c.annual_income), 2) AS avg_annual_income,
    ROUND(AVG(c.credit_score), 1) AS avg_credit_score,
    ROUND(AVG(f.debt_to_income_ratio), 2) AS avg_dti
FROM FACT_LOANS f
JOIN DIM_CUSTOMER c ON f.customer_id = c.customer_id
GROUP BY CASE
    WHEN f.risk_category IN ('High Risk', 'Critical Risk') THEN 'Elevated Risk (High + Critical)'
    ELSE 'Controlled Risk (Low + Moderate)'
END;
