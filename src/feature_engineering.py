"""Feature engineering pipeline producing analytics-ready loan features."""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

from src.config import (
    CLEAN_LOANS_CSV,
    ELIGIBLE_LOAN_STATUSES,
    PROCESSED_LOANS_CSV,
    SUBMISSION_CLEAN_CSV,
    ensure_directories,
)
from src.risk_scoring import (
    classify_risk_category_series,
    compute_prospective_risk_score_series,
    write_risk_band_documentation,
)


def classify_income_band(income_series: pd.Series) -> pd.Series:
    """Bucket annual income (USD) into standardized project income bands."""
    if income_series.empty:
        return pd.Series(dtype="object")
    bins = [-np.inf, 34999.9999, 59999.9999, 99999.9999, np.inf]
    labels = [
        "Low Income (<$35K)",
        "Lower-Middle ($35K-$60K)",
        "Upper-Middle ($60K-$100K)",
        "High Income ($100K+)",
    ]
    return pd.cut(income_series, bins=bins, labels=labels).astype(str)


def classify_credit_score_range(score_series: pd.Series) -> pd.Series:
    """Bucket credit scores into standardized FICO-style bands."""
    if score_series.empty:
        return pd.Series(dtype="object")
    bins = [-np.inf, 579.9999, 669.9999, 739.9999, 799.9999, np.inf]
    labels = [
        "Poor (300-579)",
        "Fair (580-669)",
        "Good (670-739)",
        "Very Good (740-799)",
        "Excellent (800-850)",
    ]
    return pd.cut(score_series, bins=bins, labels=labels).astype(str)


def engineer_features(clean_df: pd.DataFrame) -> pd.DataFrame:
    """Derive analytical features, eligibility indicator, and prospective risk tiers."""
    if clean_df.empty:
        df = clean_df.copy()
        for col in (
            "loan_to_income_ratio",
            "income_band",
            "credit_score_range",
            "is_eligible",
            "issue_year",
            "issue_month_num",
            "issue_year_month",
            "issue_quarter",
            "risk_score",
            "risk_category",
        ):
            df[col] = pd.Series(dtype="object")
        return df

    df = clean_df.copy()

    # Financial affordability ratio
    safe_income = df["annual_income"].replace(0, np.nan)
    df["loan_to_income_ratio"] = (df["loan_amount"] / safe_income).fillna(0.0).round(4)

    # Categorical bands
    df["income_band"] = classify_income_band(df["annual_income"])
    df["credit_score_range"] = classify_credit_score_range(df["credit_score"])

    # Eligibility indicator for Default Rate denominator
    df["is_eligible"] = df["loan_status"].isin(ELIGIBLE_LOAN_STATUSES).astype(int)

    # Temporal attributes
    dt = pd.to_datetime(df["loan_issue_date"])
    df["issue_year"] = dt.dt.year.astype(int)
    df["issue_month_num"] = dt.dt.month.astype(int)
    df["issue_year_month"] = dt.dt.strftime("%Y-%m")
    df["issue_quarter"] = dt.dt.year.astype(str) + "-Q" + dt.dt.quarter.astype(str)

    # Prospective risk scoring (no outcome leakage, no demographics)
    df["risk_score"] = compute_prospective_risk_score_series(df)
    df["risk_category"] = classify_risk_category_series(df["risk_score"])

    return df


def run_feature_engineering(
    clean_path: Path = CLEAN_LOANS_CSV,
    processed_path: Path = PROCESSED_LOANS_CSV,
    submission_clean_path: Path = SUBMISSION_CLEAN_CSV,
) -> pd.DataFrame:
    """Load cleaned CSV, derive analytical features, and persist analytics-ready CSVs."""
    ensure_directories()
    clean_df = pd.read_csv(clean_path)
    processed_df = engineer_features(clean_df)
    processed_df.to_csv(processed_path, index=False)
    processed_df.to_csv(submission_clean_path, index=False)
    write_risk_band_documentation(processed_df)
    return processed_df


if __name__ == "__main__":
    df_out = run_feature_engineering()
    print(f"Processed rows: {len(df_out):,}")
    print(df_out["risk_category"].value_counts())
