# Portfolio Insights & Credit Risk Recommendations
**Project No. 6 — Loan Default Analysis and Risk Dashboard (`LOAN INTELLIGENCE`)**
**Submitted by Lakshy Aggarwal** | Roll No: `2500320100663` | Class: `CSE-22`

---

## 1. Executive Portfolio Snapshot

- **Portfolio Scale:** `12,000` validated loans across `8,554` distinct borrowers totaling `$224,052,100.00` in originated principal and `$52,251,567.12` in outstanding balance.
- **Matured Default Exposure:** Across `9,414` eligible (resolved) loans, `1,922` resulted in default (`Charged Off` or `Default`), producing an overall portfolio default rate of **`20.42%`**.
- **Risk Concentration:** `5,958` loans (`49.6%` of portfolio) are flagged in the `High Risk` or `Critical Risk` underwriting bands.

---

## 2. Key Findings Mapped to Business Questions

1. **Loan Grade Escalation (BQ1):** Default risk rises monotonically from Grade `A` (**1.77%**, 25/1410) to Grade `G` (**69.51%**, 171/246), representing a `39.3×` risk multiple.
2. **Income Cushion Effect (BQ2):** Borrowers in `Low Income (<$35K)` experience a **`35.14%`** default rate versus **`7.84%`** for `High Income ($100K+)`, driven by higher debt-to-income and loan-to-income pressure.
3. **Loan Purpose Variance (BQ3):** `Small Business` carries the highest default incidence (**28.07%**, 311/1108), whereas `Auto` shows the strongest repayment performance (**14.66%**).
4. **Prospective Risk Stratification (BQ4):** Even without using post-origination payment outcomes, the prospective `risk_score` cleanly separates `Low Risk` (**1.52%**) from `Critical Risk` (**65.92%**).
5. **Temporal Portfolio Dynamics (BQ5):** Monthly origination and default trends reveal seasonal default fluctuations across 2023–2025, while recent 2025 cohorts hold higher active (`Current`) shares awaiting final resolution.

---

## 3. Actionable Banking Recommendations

1. **Tighten Underwriting Caps on Grades E–G + High DTI:** Require verified income documentation and cap `loan_to_income_ratio <= 0.35` for Grade E–G applicants where default rates exceed 35%.
2. **Targeted Small Business & Consolidation Screening:** Apply secondary cash-flow stress checks for `Small Business` and high-LTI `Debt Consolidation` loans, which combine elevated loss rates with large ticket sizes.
3. **Proactive Early-Warning Outreach:** Trigger automated payment restructuring nudges for `High Risk` and `Critical Risk` accounts currently in `In Grace Period` or `Late (31-120 days)` before charge-off.
4. **Automated Data Quality Gateways:** Enforce pre-ingestion schema gates rejecting negative/extreme loan amounts (`>$100,000`), invalid FICO scores (`<300` or `>850`), and unmapped status codes prior to credit reporting.
