# Risk Band & Prospective Scoring Documentation
**Project No. 6 — Loan Default Analysis and Risk Dashboard (`LOAN INTELLIGENCE`)**
**Submitted by Lakshy Aggarwal** | Roll No: `2500320100663` | Class: `CSE-22`

---

## 1. Design Principles (Zero Leakage & Fairness)

1. **No Outcome Leakage:** Post-origination outcome fields (`loan_status`, `default_flag`, `total_payment`, `outstanding_balance`) are strictly excluded from `risk_score` computation.
2. **No Protected Demographic Inputs:** Sensitive demographic attributes (`gender`, `age`) are excluded from underwriting risk calculations.
3. **Educational Disclaimer:** The interactive Risk Assessment Simulator is designed solely for academic credit-risk illustration and is not an automated lending approval engine.

---

## 2. Mathematical Scoring Formula (0–100 Scale)

Total Prospective `risk_score` is the sum of five origination risk components (higher score = elevated risk):

| Component | Input Feature | Weight / Max Points | Formula |
| :--- | :--- | ---: | :--- |
| **Credit Quality** | `credit_score` `[300–850]` | `40.0 pts` | `((850 - clip(credit_score, 400, 850)) / 450) × 40` |
| **Debt Burden** | `debt_to_income_ratio` `[0–45%]` | `25.0 pts` | `min(DTI / 40, 1.0) × 25` |
| **Loan Affordability** | `loan_to_income_ratio` `[0–0.80]` | `15.0 pts` | `min(LTI / 0.55, 1.0) × 15` |
| **Underwriting Grade** | `loan_grade` (`A`–`G`) | `12.0 pts` | `A:1.0, B:2.8, C:5.0, D:7.5, E:9.5, F:11.0, G:12.0` |
| **Credit Load & Term** | `existing_loans`, `loan_term_months` | `8.0 pts` | `min(existing_loans / 6, 1.0) × 5 + (3.0 if term ≥ 48 else 1.0)` |

---

## 3. Official Risk Band Thresholds & Empirical Portfolio Validation

| Risk Category | Score Interval | Credit Action Guidance | Total Loans | Eligible Loans | Defaulted Loans | Observed Default Rate |
| :--- | :--- | :--- | ---: | ---: | ---: | ---: |
| **Low Risk** | `0.00 – 24.99` | Standard prime pricing & streamlined monitoring | 753 | 594 | 9 | **1.52%** |
| **Moderate Risk** | `25.00 – 44.99` | Standard underwriting review & periodic portfolio check | 5,289 | 4,166 | 301 | **7.23%** |
| **High Risk** | `45.00 – 64.99` | Enhanced income/DTI verification & risk-adjusted pricing | 5,251 | 4,073 | 1,229 | **30.17%** |
| **Critical Risk** | `65.00 – 100.00` | Senior credit committee review / strict exposure limits | 707 | 581 | 383 | **65.92%** |
