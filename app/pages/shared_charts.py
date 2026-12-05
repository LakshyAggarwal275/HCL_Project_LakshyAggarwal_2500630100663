"""Shared Plotly chart builders with numerator/denominator tooltips and fintech styling."""

from __future__ import annotations

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots

from src.config import (
    INCOME_BAND_ORDER,
    PALETTE,
    RISK_CATEGORY_ORDER,
    RISK_COLORS,
    STATUS_COLORS,
    VALID_LOAN_GRADES,
)
from src.kpi_calculations import compute_grouped_metrics, compute_monthly_trends


def chart_monthly_default_trend(df: pd.DataFrame) -> go.Figure:
    """Dual-axis monthly origination volume (bars) and eligible default rate % (line)."""
    monthly = compute_monthly_trends(df)
    fig = make_subplots(specs=[[{"secondary_y": True}]])

    custom = list(zip(monthly["defaulted_loans"], monthly["eligible_loans"], monthly["total_loan_amount"]))
    fig.add_trace(
        go.Bar(
            x=monthly["issue_year_month"],
            y=monthly["total_loans"],
            name="Total Loans Issued",
            marker_color="#BFDBFE",
            hovertemplate="<b>%{x}</b><br>Total Loans: %{y:,}<br>Principal: $%{customdata[2]:,.0f}<extra></extra>",
            customdata=custom,
        ),
        secondary_y=False,
    )
    fig.add_trace(
        go.Scatter(
            x=monthly["issue_year_month"],
            y=monthly["default_rate"],
            name="Default Rate (%)",
            mode="lines+markers",
            line=dict(color=PALETTE["danger"], width=2.8),
            marker=dict(size=6, color=PALETTE["danger"]),
            customdata=custom,
            hovertemplate=(
                "<b>%{x}</b><br>"
                "Default Rate: <b>%{y:.2f}%</b><br>"
                "Defaulted / Eligible: %{customdata[0]:,} / %{customdata[1]:,}<extra></extra>"
            ),
        ),
        secondary_y=True,
    )
    fig.update_yaxes(title_text="Total Loans (Count)", secondary_y=False)
    fig.update_yaxes(title_text="Eligible Default Rate (%)", secondary_y=True, showgrid=False)
    fig.update_xaxes(title_text="Origination Month (YYYY-MM)", nticks=12)
    return fig


def chart_default_by_grade(df: pd.DataFrame) -> go.Figure:
    """Vertical bar chart of Default Rate by Loan Grade with numerator/denominator tooltips."""
    g_df = compute_grouped_metrics(df, "loan_grade", VALID_LOAN_GRADES)
    grade_colors = [
        PALETTE["success"], PALETTE["accent_teal"], PALETTE["primary_blue"],
        PALETTE["warning"], "#EA580C", PALETTE["danger"], "#991B1B"
    ]
    fig = go.Figure(
        go.Bar(
            x=g_df["loan_grade"],
            y=g_df["default_rate"],
            marker_color=grade_colors[: len(g_df)],
            text=g_df["default_rate"].map(lambda v: f"{v:.1f}%"),
            textposition="outside",
            customdata=list(zip(g_df["defaulted_loans"], g_df["eligible_loans"], g_df["total_loans"], g_df["avg_interest_rate"])),
            hovertemplate=(
                "<b>Grade %{x}</b><br>"
                "Default Rate: <b>%{y:.2f}%</b><br>"
                "Defaulted / Eligible: %{customdata[0]:,} / %{customdata[1]:,}<br>"
                "Total Loans: %{customdata[2]:,} | Avg Rate: %{customdata[3]:.2f}%<extra></extra>"
            ),
        )
    )
    fig.update_xaxes(title_text="Loan Grade")
    fig.update_yaxes(title_text="Eligible Default Rate (%)", range=[0, max(g_df["default_rate"].max() * 1.18, 10) if not g_df.empty else 10])
    return fig


def chart_default_by_income(df: pd.DataFrame) -> go.Figure:
    """Bar chart of Default Rate by Income Band."""
    i_df = compute_grouped_metrics(df, "income_band", INCOME_BAND_ORDER)
    colors = [PALETTE["danger"], PALETTE["warning"], PALETTE["primary_blue"], PALETTE["accent_teal"]]
    fig = go.Figure(
        go.Bar(
            x=i_df["income_band"],
            y=i_df["default_rate"],
            marker_color=colors[: len(i_df)],
            text=i_df["default_rate"].map(lambda v: f"{v:.2f}%"),
            textposition="outside",
            customdata=list(zip(i_df["defaulted_loans"], i_df["eligible_loans"], i_df["avg_loan_amount"])),
            hovertemplate=(
                "<b>%{x}</b><br>"
                "Default Rate: <b>%{y:.2f}%</b><br>"
                "Defaulted / Eligible: %{customdata[0]:,} / %{customdata[1]:,}<br>"
                "Avg Loan Amount: $%{customdata[2]:,.0f}<extra></extra>"
            ),
        )
    )
    fig.update_xaxes(title_text="Annual Income Band (USD)")
    fig.update_yaxes(title_text="Eligible Default Rate (%)", range=[0, max(i_df["default_rate"].max() * 1.18, 10) if not i_df.empty else 10])
    return fig


def chart_default_by_purpose(df: pd.DataFrame) -> go.Figure:
    """Horizontal bar chart comparing Default Rate across Loan Purposes."""
    p_df = compute_grouped_metrics(df, "loan_purpose").sort_values("default_rate", ascending=True)
    fig = go.Figure(
        go.Bar(
            x=p_df["default_rate"],
            y=p_df["loan_purpose"],
            orientation="h",
            marker_color=PALETTE["primary_blue"],
            text=p_df["default_rate"].map(lambda v: f"{v:.2f}%"),
            textposition="outside",
            customdata=list(zip(p_df["defaulted_loans"], p_df["eligible_loans"], p_df["total_loan_amount"])),
            hovertemplate=(
                "<b>%{y}</b><br>"
                "Default Rate: <b>%{x:.2f}%</b><br>"
                "Defaulted / Eligible: %{customdata[0]:,} / %{customdata[1]:,}<br>"
                "Total Principal: $%{customdata[2]:,.0f}<extra></extra>"
            ),
        )
    )
    fig.update_xaxes(title_text="Eligible Default Rate (%)", range=[0, max(p_df["default_rate"].max() * 1.24, 10) if not p_df.empty else 10])
    fig.update_yaxes(title_text="Loan Purpose")
    return fig


def chart_portfolio_composition_donut(df: pd.DataFrame) -> go.Figure:
    """Donut chart of loan portfolio status composition."""
    s_df = df.groupby("loan_status").agg(count=("loan_id", "count"), principal=("loan_amount", "sum")).reset_index()
    colors = [STATUS_COLORS.get(s, PALETTE["secondary_text"]) for s in s_df["loan_status"]]
    fig = go.Figure(
        go.Pie(
            labels=s_df["loan_status"],
            values=s_df["count"],
            hole=0.58,
            marker=dict(colors=colors, line=dict(color="#FFFFFF", width=2)),
            textinfo="percent",
            customdata=s_df["principal"],
            hovertemplate="<b>%{label}</b><br>Loans: %{value:,} (%{percent})<br>Principal: $%{customdata:,.0f}<extra></extra>",
        )
    )
    return fig


def chart_risk_distribution(df: pd.DataFrame) -> go.Figure:
    """Bar chart showing volume and observed default rate across prospective risk bands."""
    r_df = compute_grouped_metrics(df, "risk_category", RISK_CATEGORY_ORDER)
    colors = [RISK_COLORS.get(c, PALETTE["primary_blue"]) for c in r_df["risk_category"]]
    fig = go.Figure(
        go.Bar(
            x=r_df["risk_category"],
            y=r_df["total_loans"],
            marker_color=colors,
            text=r_df.apply(lambda r: f"{int(r['total_loans']):,}<br>({r['default_rate']:.1f}% DR)", axis=1),
            textposition="outside",
            customdata=list(zip(r_df["defaulted_loans"], r_df["eligible_loans"], r_df["default_rate"])),
            hovertemplate=(
                "<b>%{x}</b><br>"
                "Total Loans: %{y:,}<br>"
                "Default Rate: <b>%{customdata[2]:.2f}%</b> (%{customdata[0]:,} / %{customdata[1]:,})<extra></extra>"
            ),
        )
    )
    fig.update_xaxes(title_text="Prospective Risk Category")
    fig.update_yaxes(title_text="Total Loans", range=[0, max(r_df["total_loans"].max() * 1.22, 10) if not r_df.empty else 10])
    return fig
