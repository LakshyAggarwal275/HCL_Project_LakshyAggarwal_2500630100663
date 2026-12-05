"""Dynamic KPI computation and grouped default-rate aggregation engine."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Sequence

import pandas as pd

from src.config import (
    CURRENCY_CODE,
    CURRENCY_SYMBOL,
    INCOME_BAND_ORDER,
    KPIS_JSON_PATH,
    PROCESSED_LOANS_CSV,
    RISK_CATEGORY_ORDER,
    VALID_LOAN_GRADES,
    VALID_LOAN_PURPOSES,
    ensure_directories,
)


def calculate_portfolio_kpis(df: pd.DataFrame) -> dict[str, Any]:
    """Calculate all 10 required KPIs dynamically with safe zero-denominator handling."""
    if df.empty:
        return {
            "total_loans": 0,
            "eligible_loans": 0,
            "total_borrowers": 0,
            "total_loan_amount": 0.0,
            "defaulted_loans": 0,
            "default_rate": 0.0,
            "avg_loan_amount": 0.0,
            "avg_credit_score": 0.0,
            "outstanding_balance": 0.0,
            "high_risk_loans": 0,
            "total_payment": 0.0,
            "avg_interest_rate": 0.0,
            "avg_dti": 0.0,
            "currency_code": CURRENCY_CODE,
            "currency_symbol": CURRENCY_SYMBOL,
        }

    total_loans = int(len(df))
    eligible_mask = df["is_eligible"] == 1
    eligible_loans = int(eligible_mask.sum())
    defaulted_loans = int((eligible_mask & (df["default_flag"] == 1)).sum())
    default_rate = round((defaulted_loans / eligible_loans) * 100.0, 2) if eligible_loans > 0 else 0.0

    total_borrowers = int(df["customer_id"].nunique())
    total_loan_amount = round(float(df["loan_amount"].sum()), 2)
    avg_loan_amount = round(float(df["loan_amount"].mean()), 2)
    avg_credit_score = round(float(df["credit_score"].mean()), 1)
    outstanding_balance = round(float(df["outstanding_balance"].sum()), 2)
    high_risk_loans = int(df["risk_category"].isin(["High Risk", "Critical Risk"]).sum())
    total_payment = round(float(df["total_payment"].sum()), 2)
    avg_interest_rate = round(float(df["interest_rate"].mean()), 2)
    avg_dti = round(float(df["debt_to_income_ratio"].mean()), 2)

    return {
        "total_loans": total_loans,
        "eligible_loans": eligible_loans,
        "total_borrowers": total_borrowers,
        "total_loan_amount": total_loan_amount,
        "defaulted_loans": defaulted_loans,
        "default_rate": default_rate,
        "avg_loan_amount": avg_loan_amount,
        "avg_credit_score": avg_credit_score,
        "outstanding_balance": outstanding_balance,
        "high_risk_loans": high_risk_loans,
        "total_payment": total_payment,
        "avg_interest_rate": avg_interest_rate,
        "avg_dti": avg_dti,
        "currency_code": CURRENCY_CODE,
        "currency_symbol": CURRENCY_SYMBOL,
    }


def compute_grouped_metrics(
    df: pd.DataFrame,
    group_col: str,
    ordered_categories: Sequence[str] | None = None,
) -> pd.DataFrame:
    """Compute loan counts, eligible defaults, default rates, and exposure by group."""
    cols = [
        group_col,
        "total_loans",
        "eligible_loans",
        "defaulted_loans",
        "default_rate",
        "total_loan_amount",
        "avg_loan_amount",
        "outstanding_balance",
        "avg_credit_score",
        "avg_interest_rate",
    ]
    if df.empty or group_col not in df.columns:
        return pd.DataFrame(columns=cols)

    work = df.copy()
    work["eligible_default"] = ((work["is_eligible"] == 1) & (work["default_flag"] == 1)).astype(int)

    grouped = (
        work.groupby(group_col, dropna=False, observed=False)
        .agg(
            total_loans=("loan_id", "count"),
            eligible_loans=("is_eligible", "sum"),
            defaulted_loans=("eligible_default", "sum"),
            total_loan_amount=("loan_amount", "sum"),
            avg_loan_amount=("loan_amount", "mean"),
            outstanding_balance=("outstanding_balance", "sum"),
            avg_credit_score=("credit_score", "mean"),
            avg_interest_rate=("interest_rate", "mean"),
        )
        .reset_index()
    )

    grouped["default_rate"] = grouped.apply(
        lambda r: round((r["defaulted_loans"] / r["eligible_loans"]) * 100.0, 2)
        if r["eligible_loans"] > 0
        else 0.0,
        axis=1,
    )
    grouped["total_loan_amount"] = grouped["total_loan_amount"].round(2)
    grouped["avg_loan_amount"] = grouped["avg_loan_amount"].round(2)
    grouped["outstanding_balance"] = grouped["outstanding_balance"].round(2)
    grouped["avg_credit_score"] = grouped["avg_credit_score"].round(1)
    grouped["avg_interest_rate"] = grouped["avg_interest_rate"].round(2)

    if ordered_categories is not None:
        cat_order = {val: idx for idx, val in enumerate(ordered_categories)}
        grouped["_sort_order"] = grouped[group_col].map(cat_order).fillna(999)
        grouped = grouped.sort_values("_sort_order").drop(columns=["_sort_order"]).reset_index(drop=True)
    else:
        grouped = grouped.sort_values("default_rate", ascending=False).reset_index(drop=True)

    return grouped[cols]


def compute_monthly_trends(df: pd.DataFrame) -> pd.DataFrame:
    """Aggregate monthly originations, defaults, default rate, and MoM percentage point delta."""
    if df.empty:
        return pd.DataFrame(
            columns=[
                "issue_year_month",
                "total_loans",
                "eligible_loans",
                "defaulted_loans",
                "default_rate",
                "prev_month_default_rate",
                "mom_change_pct_pts",
                "total_loan_amount",
            ]
        )

    monthly = compute_grouped_metrics(df, "issue_year_month").sort_values("issue_year_month").reset_index(drop=True)
    monthly["prev_month_default_rate"] = monthly["default_rate"].shift(1)
    monthly["mom_change_pct_pts"] = (monthly["default_rate"] - monthly["prev_month_default_rate"]).round(2)
    return monthly[
        [
            "issue_year_month",
            "total_loans",
            "eligible_loans",
            "defaulted_loans",
            "default_rate",
            "prev_month_default_rate",
            "mom_change_pct_pts",
            "total_loan_amount",
        ]
    ]


def build_and_save_kpis(
    processed_path: Path = PROCESSED_LOANS_CSV,
    output_path: Path = KPIS_JSON_PATH,
) -> dict[str, Any]:
    """Compute portfolio KPIs and analytical breakdowns and write reports/kpis.json."""
    ensure_directories()
    df = pd.read_csv(processed_path)

    portfolio = calculate_portfolio_kpis(df)
    by_grade = compute_grouped_metrics(df, "loan_grade", VALID_LOAN_GRADES).to_dict(orient="records")
    by_income = compute_grouped_metrics(df, "income_band", INCOME_BAND_ORDER).to_dict(orient="records")
    by_purpose = compute_grouped_metrics(df, "loan_purpose").to_dict(orient="records")
    by_risk = compute_grouped_metrics(df, "risk_category", RISK_CATEGORY_ORDER).to_dict(orient="records")
    by_status = compute_grouped_metrics(df, "loan_status").to_dict(orient="records")
    monthly = compute_monthly_trends(df).to_dict(orient="records")

    payload = {
        "portfolio_kpis": portfolio,
        "by_loan_grade": by_grade,
        "by_income_band": by_income,
        "by_loan_purpose": by_purpose,
        "by_risk_category": by_risk,
        "by_loan_status": by_status,
        "monthly_trends": monthly,
    }
    output_path.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    return payload


if __name__ == "__main__":
    kpis = build_and_save_kpis()
    print("Portfolio KPIs:", json.dumps(kpis["portfolio_kpis"], indent=2))
