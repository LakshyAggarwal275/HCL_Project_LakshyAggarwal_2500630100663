# Data Quality Report (Phase P6)
**Project No. 6 — Loan Default Analysis and Risk Dashboard (`LOAN INTELLIGENCE`)**
**Submitted by Lakshy Aggarwal** | Roll No: `2500320100663` | Class: `CSE-22`

---

## 1. Executive Summary & Record Accounting

- **Total Raw Records Read:** `12,250`
- **Total Clean Records Retained:** `12,000` (97.96%)
- **Total Rejected / Quarantined Records:** `250` (2.04%)
- **Zero-Silent-Deletion Check (`Clean + Rejected == Raw`):** `PASS` (`12,000 + 250 = 12,250`)

---

## 2. Cleaning Rules Applied & Measured Impact

| Rule ID | Data Quality Issue | Cleaning Rule (Plain English) | Affected Rows | Action Taken | Before Sample | After Sample |
| :--- | :--- | :--- | ---: | :--- | :--- | :--- |
| `DQ-01` | Duplicate loan_id records | Keep first occurrence of each loan_id and quarantine duplicate rows. | 120 | Quarantined to rejected_loans.csv | `LN-000046 (duplicate)` | `1 unique row retained` |
| `DQ-02` | Inconsistent text casing, whitespace, and category aliases | Trim whitespace, normalize case, and map category abbreviations to canonical names. | 425 | Standardized in-place | `small biz / SELF-EMPLOYED / m` | `Small Business / Self-Employed / Male` |
| `DQ-03A` | Inconsistent recoverable loan status aliases | Map known casing/abbreviation variants (Paid, charged_off, curr, etc.) to official status names. | 140 | Standardized in-place | `charged_off / Paid / curr` | `Charged Off / Fully Paid / Current` |
| `DQ-03B` | Unrecognized or corrupt loan status codes | Quarantine rows whose status cannot be mapped to the 6 official loan statuses. | 30 | Quarantined to rejected_loans.csv | `PENDING_ERR` | `Excluded from analytical clean set` |
| `DQ-04A` | Non-ISO date string formats (DD-MM-YYYY, YYYY/MM/DD) | Parse multiple date formats and normalize all valid dates to ISO YYYY-MM-DD. | 60 | Standardized to YYYY-MM-DD | `15-04-2024 / 2024/04/15` | `2024-04-15` |
| `DQ-04B` | Invalid or out-of-range loan issue dates | Quarantine unparseable dates or dates outside 2020-01-01 to 2026-12-31. | 30 | Quarantined to rejected_loans.csv | `2099-12-31` | `Excluded from analytical clean set` |
| `DQ-05` | Extreme or non-positive loan amounts | Quarantine records with loan_amount < $500 or > $100,000. | 35 | Quarantined to rejected_loans.csv | `0.0` | `Excluded from analytical clean set` |
| `DQ-06` | Invalid credit scores outside FICO range [300, 850] | Quarantine records with null or out-of-bounds credit_score (<300 or >850). | 35 | Quarantined to rejected_loans.csv | `-45.0` | `Excluded from analytical clean set` |
| `DQ-07` | Missing or non-positive annual_income values | Impute using customer's valid loan income if available, otherwise employment_type median (global median fallback). | 180 | Imputed & flagged (income_imputed_flag=1) | `NaN` | `$53,563.37` |
| `DQ-08` | Missing or blank loan_grade values | Trim/uppercase valid grades A-G; impute missing grades deterministically from validated credit_score. | 110 | Imputed & flagged (grade_imputed_flag=1) | `NaN / blank` | `D` |
| `DQ-09` | Mismatched default_flag vs canonical loan_status | Set default_flag=1 strictly when loan_status is Charged Off or Default, else 0. | 45 | Synchronized in-place | `Charged Off with default_flag=0` | `Charged Off with default_flag=1` |

---

## 3. Quarantine Breakdown (`data/rejected/rejected_loans.csv`)

| Rejection Reason | Detection Stage | Quarantined Rows |
| :--- | :--- | ---: |
| `DUPLICATE_LOAN_ID` | Deduplication | 120 |
| `EXTREME_OR_INVALID_LOAN_AMOUNT` | Range Validation | 35 |
| `INVALID_CREDIT_SCORE` | Range Validation | 35 |
| `INVALID_ISSUE_DATE` | Date Validation | 30 |
| `UNRECOGNIZED_LOAN_STATUS` | Status Validation | 30 |

---

## 4. Mandatory Test-Case Coverage

1. **Missing Annual Income (`DQ-07`):** `180` missing income rows detected and imputed deterministically using employment-type medians while setting `income_imputed_flag = 1`.
2. **Extreme Loan Amounts (`DQ-05`):** `35` rows with negative, zero, or >`$100,000` amounts detected and quarantined rather than distorting portfolio totals.
3. **Inconsistent Loan Status Codes (`DQ-03A`, `DQ-03B`):** `140` alias variants standardized and `30` unrecognized codes quarantined.
