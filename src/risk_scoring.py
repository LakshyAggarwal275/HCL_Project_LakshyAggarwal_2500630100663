"""Prospective underwriting risk scoring engine (no outcome leakage or demographic inputs)."""

from __future__ import annotations

from typing import Union

import numpy as np
import pandas as pd

from src.config import DOCS_DIR

GRADE_RISK_WEIGHTS: dict[str, float] = {
    "A": 1.0,
    "B": 2.8,
    "C": 5.0,
    "D": 7.5,
    "E": 9.5,
    "F": 11.0,
    "G": 12.0,
}


def compute_prospective_risk_score_series(df: pd.DataFrame) -> pd.Series:
    """Compute vectorized prospective risk scores (0-100) from origination attributes only.

    Excluded intentionally:
    - Post-origination outcomes: default_flag, loan_status, total_payment, outstanding_balance
    - Sensitive demographics: gender, age
    """
    if df.empty:
        return pd.Series(dtype="float64")

    credit_component = ((850.0 - df["credit_score"].clip(400, 850)) / 450.0) * 40.0
    dti_component = (df["debt_to_income_ratio"].clip(0.0, 40.0) / 40.0) * 25.0
    lti_component = (df["loan_to_income_ratio"].clip(0.0, 0.55) / 0.55) * 15.0
    grade_component = df["loan_grade"].map(GRADE_RISK_WEIGHTS).fillna(6.0)
    existing_component = (df["existing_loans"].clip(0, 6) / 6.0) * 5.0
    term_component = np.where(df["loan_term_months"] >= 48, 3.0, 1.0)

    total_score = (
        credit_component
        + dti_component
        + lti_component
        + grade_component
        + existing_component
        + term_component
    )
    return total_score.clip(0.0, 100.0).round(2)


def compute_single_risk_score(
    credit_score: int | float,
    debt_to_income_ratio: float,
    annual_income: float,
    loan_amount: float,
    loan_grade: str,
    existing_loans: int,
    loan_term_months: int,
) -> dict[str, Union[float, str]]:
    """Compute educational prospective risk assessment for a single borrower profile."""
    safe_income = max(float(annual_income), 1.0)
    lti = float(loan_amount) / safe_income

    credit_pts = ((850.0 - float(np.clip(credit_score, 400, 850))) / 450.0) * 40.0
    dti_pts = (float(np.clip(debt_to_income_ratio, 0.0, 40.0)) / 40.0) * 25.0
    lti_pts = (float(np.clip(lti, 0.0, 0.55)) / 0.55) * 15.0
    grade_pts = GRADE_RISK_WEIGHTS.get(str(loan_grade).upper().strip(), 6.0)
    existing_pts = (float(np.clip(existing_loans, 0, 6)) / 6.0) * 5.0
    term_pts = 3.0 if int(loan_term_months) >= 48 else 1.0

    score = round(float(np.clip(credit_pts + dti_pts + lti_pts + grade_pts + existing_pts + term_pts, 0.0, 100.0)), 2)
    category = classify_risk_category(score)
    return {
        "risk_score": score,
        "risk_category": category,
        "loan_to_income_ratio": round(lti, 4),
        "credit_component": round(credit_pts, 2),
        "dti_component": round(dti_pts, 2),
        "lti_component": round(lti_pts, 2),
        "grade_component": round(grade_pts, 2),
        "debt_load_term_component": round(existing_pts + term_pts, 2),
    }


def classify_risk_category(score: float) -> str:
    """Map numeric risk score (0-100) into the 4 official documented risk categories."""
    if score < 25.0:
        return "Low Risk"
    if score < 45.0:
        return "Moderate Risk"
    if score < 65.0:
        return "High Risk"
    return "Critical Risk"


def classify_risk_category_series(scores: pd.Series) -> pd.Series:
    """Vectorized classification of numeric risk scores into documented risk bands."""
    if scores.empty:
        return pd.Series(dtype="object")
    bins = [-np.inf, 24.9999, 44.9999, 64.9999, np.inf]
    labels = ["Low Risk", "Moderate Risk", "High Risk", "Critical Risk"]
    return pd.cut(scores, bins=bins, labels=labels).astype(str)


def write_risk_band_documentation(
    df_processed: pd.DataFrame,
    output_path: Path = DOCS_DIR / "risk_band_documentation.md",
) -> None:
    """Write Risk Band Documentation combining mathematical rules and observed portfolio stats."""
    from pathlib import Path  # local typing friendliness

    lines = [
        "# Risk Band & Prospective Scoring Documentation",
        "**Project No. 6 — Loan Default Analysis and Risk Dashboard (`LOAN INTELLIGENCE`)**",
        "**Submitted by Lakshy Aggarwal** | Roll No: `2500320100663` | Class: `CSE-22`",
        "",
        "---",
        "",
        "## 1. Design Principles (Zero Leakage & Fairness)",
        "",
        "1. **No Outcome Leakage:** Post-origination outcome fields (`loan_status`, `default_flag`, `total_payment`, `outstanding_balance`) are strictly excluded from `risk_score` computation.",
        "2. **No Protected Demographic Inputs:** Sensitive demographic attributes (`gender`, `age`) are excluded from underwriting risk calculations.",
        "3. **Educational Disclaimer:** The interactive Risk Assessment Simulator is designed solely for academic credit-risk illustration and is not an automated lending approval engine.",
        "",
        "---",
        "",
        "## 2. Mathematical Scoring Formula (0–100 Scale)",
        "",
        "Total Prospective `risk_score` is the sum of five origination risk components (higher score = elevated risk):",
        "",
        "| Component | Input Feature | Weight / Max Points | Formula |",
        "| :--- | :--- | ---: | :--- |",
        "| **Credit Quality** | `credit_score` `[300–850]` | `40.0 pts` | `((850 - clip(credit_score, 400, 850)) / 450) × 40` |",
        "| **Debt Burden** | `debt_to_income_ratio` `[0–45%]` | `25.0 pts` | `min(DTI / 40, 1.0) × 25` |",
        "| **Loan Affordability** | `loan_to_income_ratio` `[0–0.80]` | `15.0 pts` | `min(LTI / 0.55, 1.0) × 15` |",
        "| **Underwriting Grade** | `loan_grade` (`A`–`G`) | `12.0 pts` | `A:1.0, B:2.8, C:5.0, D:7.5, E:9.5, F:11.0, G:12.0` |",
        "| **Credit Load & Term** | `existing_loans`, `loan_term_months` | `8.0 pts` | `min(existing_loans / 6, 1.0) × 5 + (3.0 if term ≥ 48 else 1.0)` |",
        "",
        "---",
        "",
        "## 3. Official Risk Band Thresholds & Empirical Portfolio Validation",
        "",
        "| Risk Category | Score Interval | Credit Action Guidance | Total Loans | Eligible Loans | Defaulted Loans | Observed Default Rate |",
        "| :--- | :--- | :--- | ---: | ---: | ---: | ---: |",
    ]

    band_guidance = {
        "Low Risk": ("`0.00 – 24.99`", "Standard prime pricing & streamlined monitoring"),
        "Moderate Risk": ("`25.00 – 44.99`", "Standard underwriting review & periodic portfolio check"),
        "High Risk": ("`45.00 – 64.99`", "Enhanced income/DTI verification & risk-adjusted pricing"),
        "Critical Risk": ("`65.00 – 100.00`", "Senior credit committee review / strict exposure limits"),
    }

    for band in ("Low Risk", "Moderate Risk", "High Risk", "Critical Risk"):
        sub = df_processed[df_processed["risk_category"] == band]
        elig = int(sub["is_eligible"].sum())
        defs = int(((sub["is_eligible"] == 1) & (sub["default_flag"] == 1)).sum())
        dr = (defs / elig * 100.0) if elig > 0 else 0.0
        interval, guidance = band_guidance[band]
        lines.append(
            f"| **{band}** | {interval} | {guidance} | {len(sub):,} | {elig:,} | {defs:,} | **{dr:.2f}%** |"
        )

    output_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
