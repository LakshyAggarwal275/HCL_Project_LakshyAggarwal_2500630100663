"""Page 2 — Loan Portfolio Analysis."""

from __future__ import annotations

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from app.components import (
    render_chart_card,
    render_empty_state,
    render_kpi_grid,
    render_page_header,
    render_section_header,
)
from app.filters import count_active_filters, render_global_filter_toolbar, reset_all_filters
from app.theme import SVG_ICONS
from src.config import CHART_COLOR_SEQUENCE, PALETTE, STATUS_COLORS, VALID_LOAN_GRADES
from src.kpi_calculations import calculate_portfolio_kpis, compute_grouped_metrics


def render(df_all: pd.DataFrame) -> None:
    """Render Loan Portfolio Analysis page."""
    render_page_header(
        title="Loan Portfolio Analysis",
        subtitle="Principal distribution, tenure composition, interest rate pricing, and outstanding balance exposure.",
        active_filter_count=count_active_filters(),
    )
    df = render_global_filter_toolbar(df_all, page_key="p2")
    if df.empty:
        render_empty_state(reset_callback=reset_all_filters, key="p2_empty_reset")
        return

    kpis = calculate_portfolio_kpis(df)
    total_recovered = kpis["total_payment"]
    render_kpi_grid(
        [
            {"label": "Total Principal", "value": f"${kpis['total_loan_amount'] / 1e6:,.2f}M", "subtitle": f"${kpis['total_loan_amount']:,.0f} funded", "icon_svg": SVG_ICONS["income"], "accent_bg": "#EFF6FF", "accent_color": PALETTE["primary_blue"]},
            {"label": "Avg Loan Size", "value": f"${kpis['avg_loan_amount']:,.0f}", "subtitle": f"Median: ${df['loan_amount'].median():,.0f}", "icon_svg": SVG_ICONS["portfolio"], "accent_bg": "#F0FDFA", "accent_color": PALETTE["accent_teal"]},
            {"label": "Avg Interest Rate", "value": f"{kpis['avg_interest_rate']:.2f}%", "subtitle": "Weighted across filtered accounts", "icon_svg": SVG_ICONS["risk"], "accent_bg": "#FEF3C7", "accent_color": PALETTE["warning"]},
            {"label": "Total Repayments", "value": f"${total_recovered / 1e6:,.2f}M", "subtitle": "Cumulative payments collected", "icon_svg": SVG_ICONS["quality"], "accent_bg": "#DCFCE7", "accent_color": PALETTE["success"]},
            {"label": "Outstanding Balance", "value": f"${kpis['outstanding_balance'] / 1e6:,.2f}M", "subtitle": "Remaining unpaid principal", "icon_svg": SVG_ICONS["default"], "accent_bg": "#FEF2F2", "accent_color": PALETTE["danger"]},
        ],
        columns_per_row=5,
    )

    render_section_header("Principal & Underwriting Grade Distributions")
    c1, c2 = st.columns(2, gap="medium")
    with c1:
        fig_hist = px.histogram(
            df, x="loan_amount", nbins=25, color_discrete_sequence=[PALETTE["primary_blue"]],
            labels={"loan_amount": "Loan Amount (USD)"},
        )
        fig_hist.update_traces(hovertemplate="Loan Amount: $%{x:,.0f}<br>Loans: %{y:,}<extra></extra>")
        fig_hist.update_yaxes(title_text="Number of Loans")
        render_chart_card(fig_hist, "Loan Amount Distribution", "Histogram of originated principal across $1,500–$45,000 range.", height=350, show_legend=False)

    with c2:
        g_df = compute_grouped_metrics(df, "loan_grade", VALID_LOAN_GRADES)
        fig_grade = go.Figure(
            go.Bar(
                x=g_df["loan_grade"],
                y=g_df["total_loan_amount"] / 1e6,
                marker_color=PALETTE["accent_teal"],
                text=g_df["total_loans"].map(lambda v: f"{int(v):,} loans"),
                textposition="outside",
                customdata=list(zip(g_df["total_loan_amount"], g_df["avg_loan_amount"], g_df["avg_interest_rate"])),
                hovertemplate="<b>Grade %{x}</b><br>Principal: $%{customdata[0]:,.0f}<br>Avg Loan: $%{customdata[1]:,.0f} | Avg Rate: %{customdata[2]:.2f}%<extra></extra>",
            )
        )
        fig_grade.update_xaxes(title_text="Loan Grade")
        fig_grade.update_yaxes(title_text="Total Principal ($ Millions)", range=[0, (g_df["total_loan_amount"].max() / 1e6) * 1.2])
        render_chart_card(fig_grade, "Loan Grade Principal Exposure", "Total disbursed principal and loan volume by underwriting grade.", height=350, show_legend=False)

    render_section_header("Purpose, Tenure & Interest Rate Pricing")
    c3, c4 = st.columns(2, gap="medium")
    with c3:
        p_df = compute_grouped_metrics(df, "loan_purpose").sort_values("total_loans", ascending=True)
        fig_p = go.Figure(
            go.Bar(
                x=p_df["total_loans"],
                y=p_df["loan_purpose"],
                orientation="h",
                marker_color=PALETTE["primary_navy"],
                text=p_df["total_loan_amount"].map(lambda v: f"${v / 1e6:.1f}M"),
                textposition="outside",
                hovertemplate="<b>%{y}</b><br>Loans: %{x:,}<br>Total Principal: %{text}<extra></extra>",
            )
        )
        fig_p.update_xaxes(title_text="Loan Count", range=[0, p_df["total_loans"].max() * 1.22])
        render_chart_card(fig_p, "Loan Purpose Distribution", "Count and total funded volume across the 7 borrowing purposes.", height=360, show_legend=False)

    with c4:
        t_df = compute_grouped_metrics(df, "loan_term_months").sort_values("loan_term_months")
        t_df["term_label"] = t_df["loan_term_months"].astype(str) + " Months"
        fig_term = go.Figure()
        fig_term.add_trace(
            go.Bar(
                x=t_df["term_label"], y=t_df["total_loans"], name="Loan Count",
                marker_color=PALETTE["primary_blue"],
                customdata=list(zip(t_df["defaulted_loans"], t_df["eligible_loans"], t_df["default_rate"])),
                hovertemplate="<b>%{x}</b><br>Loans: %{y:,}<br>Default Rate: %{customdata[2]:.2f}% (%{customdata[0]:,}/%{customdata[1]:,})<extra></extra>",
            )
        )
        fig_term.update_xaxes(title_text="Repayment Term")
        fig_term.update_yaxes(title_text="Loan Count")
        render_chart_card(fig_term, "Loan Tenure Analysis", "Origination distribution across 12, 24, 36, 48, and 60-month contracts.", height=360, show_legend=False)

    c5, c6 = st.columns(2, gap="medium")
    with c5:
        fig_box = px.box(
            df.sort_values("loan_grade"), x="loan_grade", y="interest_rate",
            color="loan_grade", color_discrete_sequence=CHART_COLOR_SEQUENCE,
            category_orders={"loan_grade": list(VALID_LOAN_GRADES)},
            labels={"loan_grade": "Loan Grade", "interest_rate": "Interest Rate (%)"},
        )
        render_chart_card(fig_box, "Interest Rate Dispersion by Loan Grade", "Risk-based pricing gradient from Grade A (~7.2%) to Grade G (~26.7%).", height=360, show_legend=False)

    with c6:
        bal_df = (
            df.groupby(["loan_grade", "loan_status"])["outstanding_balance"]
            .sum()
            .reset_index()
        )
        fig_bal = px.bar(
            bal_df, x="loan_grade", y="outstanding_balance", color="loan_status",
            color_discrete_map=STATUS_COLORS,
            category_orders={"loan_grade": list(VALID_LOAN_GRADES)},
            labels={"loan_grade": "Loan Grade", "outstanding_balance": "Outstanding Balance ($)", "loan_status": "Status"},
        )
        render_chart_card(fig_bal, "Outstanding Balance by Grade & Status", "Unpaid principal breakdown highlighting charged-off vs. active balances.", height=360)

    # Monthly Portfolio Principal Trend
    m_df = df.groupby("issue_year_month").agg(
        total_loans=("loan_id", "count"),
        total_principal=("loan_amount", "sum"),
        outstanding=("outstanding_balance", "sum"),
    ).reset_index().sort_values("issue_year_month")
    fig_m = go.Figure()
    fig_m.add_trace(go.Scatter(x=m_df["issue_year_month"], y=m_df["total_principal"] / 1e6, name="Originated Principal ($M)", mode="lines+markers", line=dict(color=PALETTE["primary_blue"], width=2.5)))
    fig_m.add_trace(go.Scatter(x=m_df["issue_year_month"], y=m_df["outstanding"] / 1e6, name="Remaining Balance ($M)", mode="lines+markers", line=dict(color=PALETTE["accent_teal"], width=2.5)))
    fig_m.update_xaxes(title_text="Month", nticks=12)
    fig_m.update_yaxes(title_text="USD ($ Millions)")
    render_chart_card(fig_m, "Monthly Portfolio Principal & Remaining Balance Trend", "Origination capital vs. unpaid balance across the 36-month observation window.", height=340)
