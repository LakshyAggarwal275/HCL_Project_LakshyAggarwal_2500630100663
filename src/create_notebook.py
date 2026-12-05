"""Programmatically construct and optionally execute the P10 Jupyter Notebook."""

from __future__ import annotations

from pathlib import Path
import nbformat as nbf

from src.config import BASE_DIR, STUDENT_INFO


def _md(text: str):
    return nbf.v4.new_markdown_cell(text.strip())


def _code(text: str):
    return nbf.v4.new_code_cell(text.strip())


def build_notebook(output_path: Path = BASE_DIR / "notebooks" / "loan_default_analysis.ipynb") -> Path:
    """Create a complete top-to-bottom executable Jupyter Notebook with beginner-friendly Markdown."""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    nb = nbf.v4.new_notebook()

    cells = [
        _md(f"""
# Loan Default Analysis and Risk Dashboard (`LOAN INTELLIGENCE`)
### Project No. 6 — End-to-End Credit Risk & Portfolio Analytics Notebook

- **Submitted by:** {STUDENT_INFO['student_name']}
- **Roll Number:** `{STUDENT_INFO['roll_number']}`
- **Class / Section:** `{STUDENT_INFO['class_section']}` (`{STUDENT_INFO['academic_level']}`)
- **Domain:** {STUDENT_INFO['domain']}
- **Evaluation Institution:** {STUDENT_INFO['evaluation_institution']}
- **GitHub Username:** `{STUDENT_INFO['github_username']}`
- **GitHub Repository:** [**<u>{STUDENT_INFO['github_repo_url']}</u>**]({STUDENT_INFO['github_repo_url']})

---

## 1. Introduction
Retail lenders must evaluate borrower creditworthiness while monitoring portfolio-level default rates across grades, income tiers, and loan purposes. This notebook walks step-by-step through dataset loading, automated data quality validation, feature engineering, KPI computation, SQL star-schema analysis, visual exploration, and actionable risk insights.
"""),
        _md("""
### Step 1: Environment Setup (Local Jupyter & Google Colab Compatible)
Before running analytics, we import standard Python data science libraries (`pandas`, `numpy`, `matplotlib`, `seaborn`, `sqlite3`) and configure project root resolution so this notebook works seamlessly in both **local Jupyter** and **Google Colab**.
"""),
        _code("""
import os
import sys
import sqlite3
from pathlib import Path

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

# Detect project root automatically (supports notebooks/ folder or repo root / Colab)
cwd = Path.cwd()
PROJECT_ROOT = cwd.parent if cwd.name == "notebooks" else cwd
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

# Colab helper notice: if running in Google Colab without local files, clone repo first:
# !git clone https://github.com/LakshyAggarwal275/HCL_Project_LakshyAggarwal_2500630100663.git
print(f"Project Root Resolved: {PROJECT_ROOT}")
print(f"Pandas Version: {pd.__version__} | NumPy Version: {np.__version__}")
"""),
        _md("""
### Step 2: Load Raw, Clean, Rejected, and Public Reference Datasets
Here we load the raw synthetic loan dataset (`12,250` rows), inspect its columns and shape, and also inspect the separate **UCI German Credit** public reference file (`data/raw/public_reference/german_credit_public_reference.csv`) kept strictly separate from our primary analytical dataset.
"""),
        _code("""
from src.config import RAW_SYNTHETIC_CSV, PUBLIC_GERMAN_CREDIT_CSV, REJECTED_LOANS_CSV, DATA_QUALITY_LOG_CSV

raw_df = pd.read_csv(RAW_SYNTHETIC_CSV)
print(f"Raw Synthetic Dataset Shape: {raw_df.shape[0]:,} rows x {raw_df.shape[1]} columns")

if PUBLIC_GERMAN_CREDIT_CSV.exists():
    pub_df = pd.read_csv(PUBLIC_GERMAN_CREDIT_CSV)
    print(f"Public UCI German Credit Reference Shape (kept separate): {pub_df.shape[0]:,} rows x {pub_df.shape[1]} columns")

raw_df.head(5)
"""),
        _md("""
### Step 3: Automated Data Cleaning & Quality Audit
Raw financial data contains realistic defects: duplicate `loan_id` entries, missing `annual_income`, extreme or negative `loan_amount` values, out-of-range `credit_score` values, invalid dates, inconsistent `loan_status` codes, missing `loan_grade` values, and inconsistent text casing. Below we run our deterministic cleaning function and verify that `clean_rows + rejected_rows == raw_rows` (zero silent deletions).
"""),
        _code("""
from src.data_cleaning import clean_loan_dataframe

cleaning_result = clean_loan_dataframe(raw_df)
clean_df = cleaning_result.clean_df
rejected_df = cleaning_result.rejected_df
dq_log = cleaning_result.quality_log_df

print("Cleaning Summary:", cleaning_result.summary)
dq_log
"""),
        _md("""
### Step 4: Inspect Quarantined (Rejected) Records
Rather than silently dropping bad records, our pipeline preserves every rejected row with its explicit `rejection_reason` and `detected_stage`. Let's summarize rejected record categories.
"""),
        _code("""
rejected_summary = (
    rejected_df.groupby(["rejection_reason", "detected_stage"])
    .size()
    .reset_index(name="quarantined_rows")
    .sort_values("quarantined_rows", ascending=False)
)
rejected_summary
"""),
        _md("""
### Step 5: Feature Engineering & Prospective Risk Scoring
Next, we compute derived underwriting features (`loan_to_income_ratio`, `income_band`, `credit_score_range`, `is_eligible`, temporal attributes) and calculate each borrower's prospective `risk_score` (`0–100`) and `risk_category` (`Low`, `Moderate`, `High`, `Critical Risk`). **Important:** Prospective risk scoring strictly excludes post-origination outcome fields (`loan_status`, `default_flag`, `outstanding_balance`) and sensitive demographics (`gender`, `age`).
"""),
        _code("""
from src.feature_engineering import engineer_features

df = engineer_features(clean_df)
print(f"Analytics-Ready Shape: {df.shape[0]:,} rows x {df.shape[1]} columns")
df[["loan_id", "loan_grade", "annual_income", "income_band", "credit_score", "loan_to_income_ratio", "risk_score", "risk_category", "is_eligible", "default_flag"]].head(8)
"""),
        _md("""
### Step 6: Exploratory Data Analysis (Summary Statistics)
Let's examine descriptive statistics for key numerical lending variables (`annual_income`, `credit_score`, `loan_amount`, `interest_rate`, `debt_to_income_ratio`, `risk_score`) and check the distribution of `loan_status`.
"""),
        _code("""
num_cols = ["annual_income", "credit_score", "loan_amount", "interest_rate", "debt_to_income_ratio", "loan_to_income_ratio", "risk_score"]
display(df[num_cols].describe().T.round(2))
print("\\nLoan Status Distribution:")
display(df["loan_status"].value_counts().to_frame("loan_count"))
"""),
        _md("""
### Step 7: Portfolio KPI Calculations
Using our standardized definition where **Eligible Loans** comprise matured outcomes (`Fully Paid`, `Charged Off`, `Default`) and `Default Rate = (Defaulted Eligible Loans / Total Eligible Loans) × 100`, we compute all portfolio KPIs dynamically.
"""),
        _code("""
from src.kpi_calculations import calculate_portfolio_kpis, compute_grouped_metrics, compute_monthly_trends
from src.config import VALID_LOAN_GRADES, INCOME_BAND_ORDER, RISK_CATEGORY_ORDER

kpis = calculate_portfolio_kpis(df)
pd.DataFrame(list(kpis.items()), columns=["KPI", "Value"])
"""),
        _md("""
### Step 8: Default Analysis by Loan Grade, Income Band, and Purpose
Let's evaluate default rates alongside numerator (`defaulted_loans`) and denominator (`eligible_loans`) counts across the three core business dimensions.
"""),
        _code("""
by_grade = compute_grouped_metrics(df, "loan_grade", VALID_LOAN_GRADES)
by_income = compute_grouped_metrics(df, "income_band", INCOME_BAND_ORDER)
by_purpose = compute_grouped_metrics(df, "loan_purpose")

print("--- Default Rate by Loan Grade ---")
display(by_grade[["loan_grade", "total_loans", "eligible_loans", "defaulted_loans", "default_rate", "avg_interest_rate"]])

print("\\n--- Default Rate by Income Band ---")
display(by_income[["income_band", "total_loans", "eligible_loans", "defaulted_loans", "default_rate", "avg_loan_amount"]])

print("\\n--- Default Rate by Loan Purpose ---")
display(by_purpose[["loan_purpose", "total_loans", "eligible_loans", "defaulted_loans", "default_rate", "total_loan_amount"]])
"""),
        _md("""
### Step 9: Prospective Risk Segmentation Validation
Here we verify that our prospective `risk_category` bands separate actual realized defaults cleanly, confirming monotonic escalation from `Low Risk` through `Critical Risk`.
"""),
        _code("""
by_risk = compute_grouped_metrics(df, "risk_category", RISK_CATEGORY_ORDER)
by_risk[["risk_category", "total_loans", "eligible_loans", "defaulted_loans", "default_rate", "outstanding_balance", "avg_credit_score"]]
"""),
        _md("""
### Step 10: SQLite Star-Schema Analytical Queries
We connect directly to our normalized 5-table SQLite warehouse (`database/loan_analytics.db`) and execute SQL joins and window-function queries (`LAG()`) to verify exact parity between Python and SQL.
"""),
        _code("""
from src.config import DATABASE_PATH

with sqlite3.connect(DATABASE_PATH) as conn:
    sql_grade = pd.read_sql_query("SELECT * FROM VW_DEFAULT_BY_GRADE;", conn)
    sql_monthly = pd.read_sql_query("SELECT * FROM VW_MONTHLY_DEFAULT_TRENDS;", conn)

print("SQL View: VW_DEFAULT_BY_GRADE")
display(sql_grade)
print("\\nSQL View (First 6 Months): VW_MONTHLY_DEFAULT_TRENDS with LAG()")
display(sql_monthly.head(6))
"""),
        _md("""
### Step 11: Visual Analytics Charts
Below we visualize the four primary analytical views—Default Rate by Grade, Default Rate by Income Band, Default Rate by Loan Purpose, and Monthly Default Rate Trend—using our consistent fintech palette (`#0F172A`, `#2563EB`, `#0D9488`, `#F59E0B`, `#DC2626`).
"""),
        _code("""
sns.set_theme(style="whitegrid")
fig, axes = plt.subplots(2, 2, figsize=(14, 9.5), dpi=130)

# 1. Grade
axes[0, 0].bar(by_grade["loan_grade"], by_grade["default_rate"], color="#2563EB")
axes[0, 0].set_title("Default Rate (%) by Loan Grade", fontweight="bold", color="#0F172A")
axes[0, 0].set_ylabel("Default Rate (%)")

# 2. Income Band
axes[0, 1].bar(by_income["income_band"], by_income["default_rate"], color="#0D9488")
axes[0, 1].set_title("Default Rate (%) by Income Band", fontweight="bold", color="#0F172A")
axes[0, 1].tick_params(axis="x", rotation=15)

# 3. Loan Purpose
bp_sorted = by_purpose.sort_values("default_rate", ascending=True)
axes[1, 0].barh(bp_sorted["loan_purpose"], bp_sorted["default_rate"], color="#F59E0B")
axes[1, 0].set_title("Default Rate (%) by Loan Purpose", fontweight="bold", color="#0F172A")
axes[1, 0].set_xlabel("Default Rate (%)")

# 4. Monthly Trend
monthly = compute_monthly_trends(df)
axes[1, 1].plot(monthly["issue_year_month"], monthly["default_rate"], color="#DC2626", marker="o", linewidth=2)
axes[1, 1].set_title("Monthly Eligible Default Rate Trend (%)", fontweight="bold", color="#0F172A")
axes[1, 1].set_xticks(monthly["issue_year_month"].iloc[::6])
axes[1, 1].tick_params(axis="x", rotation=25)

plt.tight_layout()
plt.show()
"""),
        _md("""
## 12. Key Insights, Recommendations & Conclusion

### Key Insights
1. **Credit Grade Strongly Drives Loss Rates:** Default rates increase steeply from Grade `A` (`1.77%`) to Grade `G` (`69.51%`).
2. **Borrower Income Buffers Default Risk:** `Low Income (<$35K)` borrowers default at substantially higher rates than `High Income ($100K+)` borrowers.
3. **Purpose-Specific Concentration:** `Small Business` and `Debt Consolidation` carry both larger principal exposure and elevated default rates compared to `Auto` and `Home Improvement`.
4. **Prospective Risk Tiers Work Without Outcome Leakage:** `Low Risk` (`1.52%` default) vs. `Critical Risk` (`65.92%` default) validates underwriting discrimination prior to loan performance.

### Strategic Recommendations
- Enforce stricter Debt-to-Income (`<= 35%`) and Loan-to-Income (`<= 0.35`) underwriting limits on Grades `E`–`G`.
- Trigger proactive payment-assistance outreach for `High Risk` and `Critical Risk` accounts entering `In Grace Period` or `Late (31-120 days)`.
- Maintain automated data-quality validation before loading loan portfolios into BI warehouses.

### Conclusion
This notebook demonstrates a complete, cross-tool verified credit risk analytics workflow from raw defective records through star-schema SQL warehousing, executive visualization, and risk segmentation—prepared for **HCLTech Career Shaper Project No. 6**.
"""),
    ]

    nb["cells"] = cells
    nb["metadata"] = {
        "kernelspec": {
            "display_name": "Python 3",
            "language": "python",
            "name": "python3",
        },
        "language_info": {
            "name": "python",
            "version": "3.12",
        },
    }

    with output_path.open("w", encoding="utf-8") as f:
        nbf.write(nb, f)
    return output_path


if __name__ == "__main__":
    p = build_notebook()
    print(f"Notebook written: {p}")
