"""Reproducible data cleaning pipeline with full audit trail and quarantine preservation."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

from src.config import (
    CLEAN_LOANS_CSV,
    DATA_QUALITY_LOG_CSV,
    DEFAULT_LOAN_STATUSES,
    DOCS_DIR,
    MAX_VALID_CREDIT_SCORE,
    MAX_VALID_DATE,
    MAX_VALID_LOAN_AMOUNT,
    MIN_VALID_CREDIT_SCORE,
    MIN_VALID_DATE,
    MIN_VALID_LOAN_AMOUNT,
    RAW_SYNTHETIC_CSV,
    REJECTED_LOANS_CSV,
    SUBMISSION_CLEAN_CSV,
    VALID_LOAN_GRADES,
    ensure_directories,
)

STATUS_CANONICAL_MAP: dict[str, str] = {
    "fully paid": "Fully Paid",
    "fully_paid": "Fully Paid",
    "paid": "Fully Paid",
    "charged off": "Charged Off",
    "charged_off": "Charged Off",
    "charge off": "Charged Off",
    "default": "Default",
    "defaulted": "Default",
    "current": "Current",
    "curr": "Current",
    "in grace period": "In Grace Period",
    "in_grace": "In Grace Period",
    "grace": "In Grace Period",
    "grace period": "In Grace Period",
    "late (31-120 days)": "Late (31-120 days)",
    "late_31_120": "Late (31-120 days)",
    "late 31-120": "Late (31-120 days)",
    "late": "Late (31-120 days)",
}

PURPOSE_CANONICAL_MAP: dict[str, str] = {
    "debt consolidation": "Debt Consolidation",
    "debt_consolidation": "Debt Consolidation",
    "home improvement": "Home Improvement",
    "home_improvement": "Home Improvement",
    "small business": "Small Business",
    "small biz": "Small Business",
    "education": "Education",
    "medical": "Medical",
    "personal": "Personal",
    "auto": "Auto",
    "auto loan": "Auto",
}

EMPLOYMENT_CANONICAL_MAP: dict[str, str] = {
    "salaried": "Salaried",
    "self-employed": "Self-Employed",
    "self employed": "Self-Employed",
    "business owner": "Business Owner",
    "business_owner": "Business Owner",
    "contract": "Contract",
    "freelancer": "Freelancer",
    "freelance": "Freelancer",
}

HOME_CANONICAL_MAP: dict[str, str] = {
    "mortgage": "MORTGAGE",
    "rent": "RENT",
    "own": "OWN",
    "other": "OTHER",
}

GENDER_CANONICAL_MAP: dict[str, str] = {
    "male": "Male",
    "m": "Male",
    "female": "Female",
    "f": "Female",
    "other": "Other",
}


@dataclass
class CleaningResult:
    """Container for cleaned records, rejected records, and structured audit log."""

    clean_df: pd.DataFrame
    rejected_df: pd.DataFrame
    quality_log_df: pd.DataFrame
    summary: dict[str, Any]


def detect_extreme_loan_amounts(df: pd.DataFrame) -> pd.Series:
    """Return boolean mask identifying invalid or extreme loan amounts."""
    amounts = pd.to_numeric(df["loan_amount"], errors="coerce")
    return amounts.isna() | (amounts < MIN_VALID_LOAN_AMOUNT) | (amounts > MAX_VALID_LOAN_AMOUNT)


def detect_invalid_credit_scores(df: pd.DataFrame) -> pd.Series:
    """Return boolean mask identifying out-of-range or missing credit scores."""
    scores = pd.to_numeric(df["credit_score"], errors="coerce")
    return scores.isna() | (scores < MIN_VALID_CREDIT_SCORE) | (scores > MAX_VALID_CREDIT_SCORE)


def standardize_loan_status(series: pd.Series) -> pd.Series:
    """Map raw status strings and aliases to canonical loan statuses; unmapped values become NaN."""
    normalized = series.astype(str).str.strip().str.lower()
    return normalized.map(STATUS_CANONICAL_MAP)


def _derive_grade_from_credit_score(score: float) -> str:
    """Deterministic fallback grade rule derived solely from validated credit score."""
    if score >= 765:
        return "A"
    if score >= 725:
        return "B"
    if score >= 685:
        return "C"
    if score >= 645:
        return "D"
    if score >= 600:
        return "E"
    if score >= 555:
        return "F"
    return "G"


def _parse_dates_multi_format(series: pd.Series) -> pd.Series:
    """Parse ISO, DD-MM-YYYY, and YYYY/MM/DD strings deterministically."""
    text = series.astype(str).str.strip()
    parsed = pd.to_datetime(text, format="%Y-%m-%d", errors="coerce")
    for fmt in ("%d-%m-%Y", "%Y/%m/%d", "%m/%d/%Y"):
        mask = parsed.isna()
        if mask.any():
            parsed.loc[mask] = pd.to_datetime(text.loc[mask], format=fmt, errors="coerce")
    return parsed


def clean_loan_dataframe(raw_df: pd.DataFrame) -> CleaningResult:
    """Execute deterministic cleaning pipeline on a raw loan DataFrame."""
    if raw_df.empty:
        empty_clean = raw_df.copy()
        for col in ("income_imputed_flag", "grade_imputed_flag", "default_flag_corrected"):
            empty_clean[col] = pd.Series(dtype="int64")
        empty_rejected = raw_df.copy()
        empty_rejected["rejection_reason"] = pd.Series(dtype="object")
        empty_rejected["detected_stage"] = pd.Series(dtype="object")
        empty_log = pd.DataFrame(
            columns=["rule_id", "issue", "cleaning_rule", "affected_rows", "action_taken", "before_sample", "after_sample"]
        )
        return CleaningResult(
            clean_df=empty_clean,
            rejected_df=empty_rejected,
            quality_log_df=empty_log,
            summary={"raw_rows": 0, "clean_rows": 0, "rejected_rows": 0},
        )

    df = raw_df.copy()
    raw_count = len(df)
    rejected_chunks: list[pd.DataFrame] = []
    audit_rows: list[dict[str, Any]] = []

    def _quarantine(mask: pd.Series, reason: str, stage: str) -> None:
        nonlocal df
        if mask.any():
            bad = df.loc[mask].copy()
            bad["rejection_reason"] = reason
            bad["detected_stage"] = stage
            rejected_chunks.append(bad)
            df = df.loc[~mask].copy()

    # 1. Duplicate loan_id detection
    df["loan_id"] = df["loan_id"].astype(str).str.strip()
    dup_mask = df.duplicated(subset=["loan_id"], keep="first")
    dup_count = int(dup_mask.sum())
    dup_sample = str(df.loc[dup_mask, "loan_id"].iloc[0]) if dup_count else "None"
    _quarantine(dup_mask, "DUPLICATE_LOAN_ID", "Deduplication")
    audit_rows.append({
        "rule_id": "DQ-01",
        "issue": "Duplicate loan_id records",
        "cleaning_rule": "Keep first occurrence of each loan_id and quarantine duplicate rows.",
        "affected_rows": dup_count,
        "action_taken": "Quarantined to rejected_loans.csv",
        "before_sample": f"{dup_sample} (duplicate)" if dup_count else "None",
        "after_sample": "1 unique row retained",
    })

    # 2. Text normalization (purpose, employment_type, home_ownership, gender)
    text_changes = 0
    for col, mapping in (
        ("loan_purpose", PURPOSE_CANONICAL_MAP),
        ("employment_type", EMPLOYMENT_CANONICAL_MAP),
        ("home_ownership", HOME_CANONICAL_MAP),
        ("gender", GENDER_CANONICAL_MAP),
    ):
        before_vals = df[col].astype(str)
        norm_vals = before_vals.str.strip().str.lower().map(mapping)
        fallback = before_vals.str.strip()
        cleaned_col = norm_vals.fillna(fallback)
        text_changes += int((before_vals != cleaned_col).sum())
        df[col] = cleaned_col

    audit_rows.append({
        "rule_id": "DQ-02",
        "issue": "Inconsistent text casing, whitespace, and category aliases",
        "cleaning_rule": "Trim whitespace, normalize case, and map category abbreviations to canonical names.",
        "affected_rows": text_changes,
        "action_taken": "Standardized in-place",
        "before_sample": "small biz / SELF-EMPLOYED / m",
        "after_sample": "Small Business / Self-Employed / Male",
    })

    # 3. Loan status standardization & unrecognized status quarantine
    raw_status = df["loan_status"].astype(str)
    mapped_status = standardize_loan_status(raw_status)
    status_alias_fixed = int((mapped_status.notna() & (raw_status != mapped_status)).sum())
    bad_status_mask = mapped_status.isna()
    bad_status_count = int(bad_status_mask.sum())
    bad_status_sample = str(raw_status.loc[bad_status_mask].iloc[0]) if bad_status_count else "None"

    df["loan_status"] = mapped_status.fillna(raw_status)
    _quarantine(bad_status_mask, "UNRECOGNIZED_LOAN_STATUS", "Status Validation")

    audit_rows.append({
        "rule_id": "DQ-03A",
        "issue": "Inconsistent recoverable loan status aliases",
        "cleaning_rule": "Map known casing/abbreviation variants (Paid, charged_off, curr, etc.) to official status names.",
        "affected_rows": status_alias_fixed,
        "action_taken": "Standardized in-place",
        "before_sample": "charged_off / Paid / curr",
        "after_sample": "Charged Off / Fully Paid / Current",
    })
    audit_rows.append({
        "rule_id": "DQ-03B",
        "issue": "Unrecognized or corrupt loan status codes",
        "cleaning_rule": "Quarantine rows whose status cannot be mapped to the 6 official loan statuses.",
        "affected_rows": bad_status_count,
        "action_taken": "Quarantined to rejected_loans.csv",
        "before_sample": bad_status_sample,
        "after_sample": "Excluded from analytical clean set",
    })

    # 4. Date parsing, format standardization, and date window validation
    raw_dates = df["loan_issue_date"].astype(str)
    parsed_dates = _parse_dates_multi_format(raw_dates)
    min_dt, max_dt = pd.Timestamp(MIN_VALID_DATE), pd.Timestamp(MAX_VALID_DATE)
    valid_date_mask = parsed_dates.notna() & (parsed_dates >= min_dt) & (parsed_dates <= max_dt)
    alt_format_fixed = int((valid_date_mask & ~raw_dates.str.match(r"^\d{4}-\d{2}-\d{2}$")).sum())
    bad_date_mask = ~valid_date_mask
    bad_date_count = int(bad_date_mask.sum())
    bad_date_sample = str(raw_dates.loc[bad_date_mask].iloc[0]) if bad_date_count else "None"

    df["loan_issue_date"] = parsed_dates.dt.strftime("%Y-%m-%d").fillna(raw_dates)
    _quarantine(bad_date_mask, "INVALID_ISSUE_DATE", "Date Validation")

    audit_rows.append({
        "rule_id": "DQ-04A",
        "issue": "Non-ISO date string formats (DD-MM-YYYY, YYYY/MM/DD)",
        "cleaning_rule": "Parse multiple date formats and normalize all valid dates to ISO YYYY-MM-DD.",
        "affected_rows": alt_format_fixed,
        "action_taken": "Standardized to YYYY-MM-DD",
        "before_sample": "15-04-2024 / 2024/04/15",
        "after_sample": "2024-04-15",
    })
    audit_rows.append({
        "rule_id": "DQ-04B",
        "issue": "Invalid or out-of-range loan issue dates",
        "cleaning_rule": f"Quarantine unparseable dates or dates outside {MIN_VALID_DATE} to {MAX_VALID_DATE}.",
        "affected_rows": bad_date_count,
        "action_taken": "Quarantined to rejected_loans.csv",
        "before_sample": bad_date_sample,
        "after_sample": "Excluded from analytical clean set",
    })

    # 5. Extreme or non-positive loan amount detection & quarantine
    bad_amt_mask = detect_extreme_loan_amounts(df)
    bad_amt_count = int(bad_amt_mask.sum())
    bad_amt_sample = str(df.loc[bad_amt_mask, "loan_amount"].iloc[0]) if bad_amt_count else "None"
    _quarantine(bad_amt_mask, "EXTREME_OR_INVALID_LOAN_AMOUNT", "Range Validation")

    audit_rows.append({
        "rule_id": "DQ-05",
        "issue": "Extreme or non-positive loan amounts",
        "cleaning_rule": f"Quarantine records with loan_amount < ${MIN_VALID_LOAN_AMOUNT:,.0f} or > ${MAX_VALID_LOAN_AMOUNT:,.0f}.",
        "affected_rows": bad_amt_count,
        "action_taken": "Quarantined to rejected_loans.csv",
        "before_sample": bad_amt_sample,
        "after_sample": "Excluded from analytical clean set",
    })

    # 6. Invalid credit score detection & quarantine
    bad_cs_mask = detect_invalid_credit_scores(df)
    bad_cs_count = int(bad_cs_mask.sum())
    bad_cs_sample = str(df.loc[bad_cs_mask, "credit_score"].iloc[0]) if bad_cs_count else "None"
    _quarantine(bad_cs_mask, "INVALID_CREDIT_SCORE", "Range Validation")

    audit_rows.append({
        "rule_id": "DQ-06",
        "issue": "Invalid credit scores outside FICO range [300, 850]",
        "cleaning_rule": "Quarantine records with null or out-of-bounds credit_score (<300 or >850).",
        "affected_rows": bad_cs_count,
        "action_taken": "Quarantined to rejected_loans.csv",
        "before_sample": bad_cs_sample,
        "after_sample": "Excluded from analytical clean set",
    })

    # 7. Missing annual income imputation (same customer valid value -> employment_type median -> global median)
    df["annual_income"] = pd.to_numeric(df["annual_income"], errors="coerce")
    missing_income_mask = df["annual_income"].isna() | (df["annual_income"] <= 0)
    missing_income_count = int(missing_income_mask.sum())
    df["income_imputed_flag"] = missing_income_mask.astype(int)

    if missing_income_count > 0:
        valid_cust_inc = (
            df.loc[~missing_income_mask]
            .groupby("customer_id")["annual_income"]
            .median()
        )
        emp_medians = (
            df.loc[~missing_income_mask]
            .groupby("employment_type")["annual_income"]
            .median()
        )
        valid_incomes = df.loc[~missing_income_mask, "annual_income"]
        global_median = float(valid_incomes.median()) if len(valid_incomes) > 0 else 55000.0

        for idx in df.index[missing_income_mask]:
            cid = df.at[idx, "customer_id"]
            emp = df.at[idx, "employment_type"]
            if cid in valid_cust_inc.index:
                df.at[idx, "annual_income"] = round(float(valid_cust_inc.loc[cid]), 2)
            elif emp in emp_medians.index:
                df.at[idx, "annual_income"] = round(float(emp_medians.loc[emp]), 2)
            else:
                df.at[idx, "annual_income"] = round(global_median, 2)

    audit_rows.append({
        "rule_id": "DQ-07",
        "issue": "Missing or non-positive annual_income values",
        "cleaning_rule": "Impute using customer's valid loan income if available, otherwise employment_type median (global median fallback).",
        "affected_rows": missing_income_count,
        "action_taken": "Imputed & flagged (income_imputed_flag=1)",
        "before_sample": "NaN",
        "after_sample": f"${df.loc[missing_income_mask, 'annual_income'].iloc[0]:,.2f}" if missing_income_count else "None",
    })

    # 8. Missing or malformed loan_grade derivation
    raw_grade = df["loan_grade"].fillna("").astype(str).str.strip().str.upper()
    missing_grade_mask = ~raw_grade.isin(VALID_LOAN_GRADES)
    missing_grade_count = int(missing_grade_mask.sum())
    df["loan_grade"] = raw_grade
    df["grade_imputed_flag"] = missing_grade_mask.astype(int)

    if missing_grade_count > 0:
        for idx in df.index[missing_grade_mask]:
            cs = float(df.at[idx, "credit_score"])
            df.at[idx, "loan_grade"] = _derive_grade_from_credit_score(cs)

    audit_rows.append({
        "rule_id": "DQ-08",
        "issue": "Missing or blank loan_grade values",
        "cleaning_rule": "Trim/uppercase valid grades A-G; impute missing grades deterministically from validated credit_score.",
        "affected_rows": missing_grade_count,
        "action_taken": "Imputed & flagged (grade_imputed_flag=1)",
        "before_sample": "NaN / blank",
        "after_sample": str(df.loc[missing_grade_mask, "loan_grade"].iloc[0]) if missing_grade_count else "None",
    })

    # 9. Synchronize default_flag with canonical loan_status
    df["credit_score"] = pd.to_numeric(df["credit_score"], errors="coerce").round().astype(int)
    df["age"] = pd.to_numeric(df["age"], errors="coerce").round().astype(int)
    df["loan_amount"] = pd.to_numeric(df["loan_amount"], errors="coerce").round(2)
    df["loan_term_months"] = pd.to_numeric(df["loan_term_months"], errors="coerce").round().astype(int)
    df["interest_rate"] = pd.to_numeric(df["interest_rate"], errors="coerce").round(2)
    df["debt_to_income_ratio"] = pd.to_numeric(df["debt_to_income_ratio"], errors="coerce").round(2)
    df["existing_loans"] = pd.to_numeric(df["existing_loans"], errors="coerce").round().astype(int)
    df["total_payment"] = pd.to_numeric(df["total_payment"], errors="coerce").round(2)
    df["outstanding_balance"] = pd.to_numeric(df["outstanding_balance"], errors="coerce").round(2)

    expected_default_flag = df["loan_status"].isin(DEFAULT_LOAN_STATUSES).astype(int)
    raw_default_flag = pd.to_numeric(df["default_flag"], errors="coerce").fillna(-1).astype(int)
    flag_mismatch_mask = raw_default_flag != expected_default_flag
    flag_mismatch_count = int(flag_mismatch_mask.sum())
    df["default_flag"] = expected_default_flag
    df["default_flag_corrected"] = flag_mismatch_mask.astype(int)

    audit_rows.append({
        "rule_id": "DQ-09",
        "issue": "Mismatched default_flag vs canonical loan_status",
        "cleaning_rule": "Set default_flag=1 strictly when loan_status is Charged Off or Default, else 0.",
        "affected_rows": flag_mismatch_count,
        "action_taken": "Synchronized in-place",
        "before_sample": "Charged Off with default_flag=0",
        "after_sample": "Charged Off with default_flag=1",
    })

    # Sort clean dataframe deterministically by loan_issue_date, loan_id
    df = df.sort_values(["loan_issue_date", "loan_id"]).reset_index(drop=True)

    if rejected_chunks:
        rejected_df = pd.concat(rejected_chunks, ignore_index=True)
    else:
        rejected_df = raw_df.iloc[0:0].copy()
        rejected_df["rejection_reason"] = pd.Series(dtype="object")
        rejected_df["detected_stage"] = pd.Series(dtype="object")

    quality_log_df = pd.DataFrame(audit_rows)

    summary = {
        "raw_rows": raw_count,
        "clean_rows": len(df),
        "rejected_rows": len(rejected_df),
        "duplicate_rows_quarantined": dup_count,
        "missing_income_imputed": missing_income_count,
        "missing_grade_imputed": missing_grade_count,
        "extreme_loan_amounts_quarantined": bad_amt_count,
        "invalid_credit_scores_quarantined": bad_cs_count,
        "invalid_dates_quarantined": bad_date_count,
        "unrecognized_statuses_quarantined": bad_status_count,
        "status_aliases_standardized": status_alias_fixed,
        "text_formatting_standardized": text_changes,
        "alt_dates_standardized": alt_format_fixed,
        "default_flag_synced": flag_mismatch_count,
        "accounting_reconciled": (len(df) + len(rejected_df)) == raw_count,
    }
    return CleaningResult(
        clean_df=df,
        rejected_df=rejected_df,
        quality_log_df=quality_log_df,
        summary=summary,
    )


def write_data_quality_report(result: CleaningResult, output_path: Path = DOCS_DIR / "data_quality_report.md") -> None:
    """Write human-readable Data Quality Report from actual cleaning execution metrics."""
    s = result.summary
    log_df = result.quality_log_df

    lines = [
        "# Data Quality Report (Phase P6)",
        "**Project No. 6 — Loan Default Analysis and Risk Dashboard (`LOAN INTELLIGENCE`)**",
        "**Submitted by Lakshy Aggarwal** | Roll No: `2500320100663` | Class: `CSE-22`",
        "",
        "---",
        "",
        "## 1. Executive Summary & Record Accounting",
        "",
        f"- **Total Raw Records Read:** `{s['raw_rows']:,}`",
        f"- **Total Clean Records Retained:** `{s['clean_rows']:,}` ({(s['clean_rows']/s['raw_rows']*100):.2f}%)" if s["raw_rows"] else "- **Total Clean Records Retained:** `0`",
        f"- **Total Rejected / Quarantined Records:** `{s['rejected_rows']:,}` ({(s['rejected_rows']/s['raw_rows']*100):.2f}%)" if s["raw_rows"] else "- **Total Rejected Records:** `0`",
        f"- **Zero-Silent-Deletion Check (`Clean + Rejected == Raw`):** `{'PASS' if s['accounting_reconciled'] else 'FAIL'}` (`{s['clean_rows']:,} + {s['rejected_rows']:,} = {s['raw_rows']:,}`)",
        "",
        "---",
        "",
        "## 2. Cleaning Rules Applied & Measured Impact",
        "",
        "| Rule ID | Data Quality Issue | Cleaning Rule (Plain English) | Affected Rows | Action Taken | Before Sample | After Sample |",
        "| :--- | :--- | :--- | ---: | :--- | :--- | :--- |",
    ]

    for _, row in log_df.iterrows():
        lines.append(
            f"| `{row['rule_id']}` | {row['issue']} | {row['cleaning_rule']} | {int(row['affected_rows']):,} | {row['action_taken']} | `{row['before_sample']}` | `{row['after_sample']}` |"
        )

    lines.extend([
        "",
        "---",
        "",
        "## 3. Quarantine Breakdown (`data/rejected/rejected_loans.csv`)",
        "",
        "| Rejection Reason | Detection Stage | Quarantined Rows |",
        "| :--- | :--- | ---: |",
    ])

    if not result.rejected_df.empty:
        breakdown = (
            result.rejected_df.groupby(["rejection_reason", "detected_stage"])
            .size()
            .reset_index(name="row_count")
            .sort_values("row_count", ascending=False)
        )
        for _, r in breakdown.iterrows():
            lines.append(f"| `{r['rejection_reason']}` | {r['detected_stage']} | {int(r['row_count']):,} |")

    lines.extend([
        "",
        "---",
        "",
        "## 4. Mandatory Test-Case Coverage",
        "",
        f"1. **Missing Annual Income (`DQ-07`):** `{s['missing_income_imputed']:,}` missing income rows detected and imputed deterministically using employment-type medians while setting `income_imputed_flag = 1`.",
        f"2. **Extreme Loan Amounts (`DQ-05`):** `{s['extreme_loan_amounts_quarantined']:,}` rows with negative, zero, or >`$100,000` amounts detected and quarantined rather than distorting portfolio totals.",
        f"3. **Inconsistent Loan Status Codes (`DQ-03A`, `DQ-03B`):** `{s['status_aliases_standardized']:,}` alias variants standardized and `{s['unrecognized_statuses_quarantined']:,}` unrecognized codes quarantined.",
    ])

    output_path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def run_cleaning_pipeline(
    raw_path: Path = RAW_SYNTHETIC_CSV,
    clean_path: Path = CLEAN_LOANS_CSV,
    rejected_path: Path = REJECTED_LOANS_CSV,
    quality_log_path: Path = DATA_QUALITY_LOG_CSV,
    submission_clean_path: Path = SUBMISSION_CLEAN_CSV,
) -> CleaningResult:
    """Read raw CSV, execute cleaning rules, and write clean, rejected, and audit outputs."""
    ensure_directories()
    raw_df = pd.read_csv(raw_path)
    result = clean_loan_dataframe(raw_df)

    result.clean_df.to_csv(clean_path, index=False)
    result.clean_df.to_csv(submission_clean_path, index=False)
    result.rejected_df.to_csv(rejected_path, index=False)
    result.quality_log_df.to_csv(quality_log_path, index=False)
    write_data_quality_report(result)
    return result


if __name__ == "__main__":
    res = run_cleaning_pipeline()
    print("Cleaning summary:", res.summary)
