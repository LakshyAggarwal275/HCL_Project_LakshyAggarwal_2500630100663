"""Page 4 — Borrower Risk Analysis."""

from __future__ import annotations

import numpy as np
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
from src.config import CREDIT_SCORE_RANGE_ORDER, PALETTE, RISK_CATEGORY_ORDER, RISK_COLORS
from src.kpi_calculations import calculate_portfolio_kpis, compute_grouped_metrics


def render(df_all: pd.DataFrame) -> None:
    """Render Borrower Risk Analysis page."""
    render_page_header(
        title="Borrower Risk Analysis",
        subtitle="Credit bureau score distribution, debt-to-income stress, risk heatmaps, and elevated-risk borrower profiles.",
        active_filter_count=count_active_filters(),
    )
    df = render_global_filter_toolbar(df_all, page_key="p4")
    if df.empty:
        render_empty_state(reset_callback=reset_all_filters, key="p4_empty_reset")
        return

    kpis = calculate_portfolio_kpis(df)
    crit_count = int((df["risk_category"] == "Critical Risk").sum())
    render_kpi_grid(
        [
            {"label": "Avg Credit Score", "value": f"{kpis['avg_credit_score']:.1f}", "subtitle": f"Range: {int(df['credit_score'].min())}–{int(df['credit_score'].max())}", "icon_svg": SVG_ICONS["risk"], "accent_bg": "#DCFCE7", "accent_color": PALETTE["success"]},
            {"label": "Avg DTI Ratio", "value": f"{kpis['avg_dti']:.2f}%", "subtitle": "Monthly debt / gross income", "icon_svg": SVG_ICONS["income"], "accent_bg": "#FEF3C7", "accent_color": PALETTE["warning"]},
            {"label": "High-Risk Loans", "value": f"{kpis['high_risk_loans']:,}", "subtitle": "High + Critical Risk combined", "icon_svg": SVG_ICONS["default"], "accent_bg": "#FEF2F2", "accent_color": PALETTE["danger"]},
            {"label": "Critical Risk Loans", "value": f"{crit_count:,}", "subtitle": "Prospective risk_score >= 65", "icon_svg": SVG_ICONS["default"], "accent_bg": "#FEF2F2", "accent_color": PALETTE["danger"]},
        ],
        columns_per_row=4,
    )

    c1, c2 = st.columns(2, gap="medium")
    with c1:
        fig_cs = px.histogram(
            df, x="credit_score", nbins=28, color="risk_category",
            color_discrete_map=RISK_COLORS,
            category_orders={"risk_category": list(RISK_CATEGORY_ORDER)},
            barmode="overlay", opacity=0.78,
            labels={"credit_score": "Credit Score", "risk_category": "Risk Tier"},
        )
        fig_cs.update_yaxes(title_text="Loan Count")
        render_chart_card(fig_cs, "Credit Score Distribution by Risk Category", "Distribution across FICO-equivalent scores (300–850).", height=360)

    with c2:
        sample_df = df.sample(n=min(len(df), 2000), random_state=42)
        fig_scat = px.scatter(
            sample_df, x="credit_score", y="debt_to_income_ratio", color="risk_category",
            color_discrete_map=RISK_COLORS,
            category_orders={"risk_category": list(RISK_CATEGORY_ORDER)},
            opacity=0.68,
            hover_data={"loan_id": True, "loan_grade": True, "loan_amount": ":$,.0f", "risk_score": ":.1f"},
            labels={"credit_score": "Credit Score", "debt_to_income_ratio": "Debt-to-Income Ratio (%)"},
        )
        render_chart_card(fig_scat, "Credit Score vs. Debt-to-Income Analysis", "Sampled borrower scatter showing joint credit & leverage stress.", height=360)

    c3, c4 = st.columns(2, gap="medium")
    with c3:
        elig_df = df[df["is_eligible"] == 1].copy()
        if not elig_df.empty:
            elig_df["dti_bucket"] = pd.cut(
                elig_df["debt_to_income_ratio"],
                bins=[-np.inf, 15, 25, 35, np.inf],
                labels=["Low DTI (<15%)", "Moderate DTI (15-25%)", "Elevated DTI (25-35%)", "Severe DTI (35%+)"],
            ).astype(str)
            heat = (
                elig_df.groupby(["credit_score_range", "dti_bucket"])["default_flag"]
                .mean()
                .mul(100.0)
                .unstack(fill_value=0.0)
                .reindex(index=list(CREDIT_SCORE_RANGE_ORDER), columns=["Low DTI (<15%)", "Moderate DTI (15-25%)", "Elevated DTI (25-35%)", "Severe DTI (35%+)"])
            )
            fig_heat = px.imshow(
                heat, text_auto=".1f", color_continuous_scale=[[0, "#DCFCE7"], [0.45, "#FEF3C7"], [1.0, "#DC2626"]],
                labels=dict(x="Debt-to-Income Bucket", y="Credit Score Bracket", color="Default Rate (%)"),
                aspect="auto",
            )
            render_chart_card(fig_heat, "Risk Heatmap: Credit Score Band × DTI Bucket", "Realized default rates (%) across credit quality and debt burden.", height=360, show_legend=False)

    with c4:
        cs_df = compute_grouped_metrics(df, "credit_score_range", CREDIT_SCORE_RANGE_ORDER)
        fig_cs_dr = go.Figure(
            go.Scatter(
                x=cs_df["credit_score_range"],
                y=cs_df["default_rate"],
                mode="lines+markers+text",
                text=cs_df["default_rate"].map(lambda v: f"{v:.1f}%"),
                textposition="top center",
                line=dict(color=PALETTE["danger"], width=3),
                marker=dict(size=9, color=PALETTE["primary_navy"]),
                customdata=list(zip(cs_df["defaulted_loans"], cs_df["eligible_loans"])),
                hovertemplate="<b>%{x}</b><br>Default Rate: %{y:.2f}%<br>Defaulted / Eligible: %{customdata[0]:,} / %{customdata[1]:,}<extra></extra>",
            )
        )
        fig_cs_dr.update_xaxes(title_text="Credit Score Bracket")
        fig_cs_dr.update_yaxes(title_text="Eligible Default Rate (%)", range=[0, max(cs_df["default_rate"].max() * 1.25, 10) if not cs_df.empty else 10])
        render_chart_card(fig_cs_dr, "Credit Score vs. Default Rate Curve", "Steep inverse correlation between bureau score and realized defaults.", height=360, show_legend=False)

    render_section_header("Borrower Segmentation by Employment & Home Ownership")
    s1, s2 = st.columns(2, gap="medium")
    with s1:
        emp_df = compute_grouped_metrics(df, "employment_type")
        fig_emp = px.bar(
            emp_df, x="employment_type", y="default_rate", color="default_rate",
            color_continuous_scale="Blues", text_auto=".2f",
            labels={"employment_type": "Employment Type", "default_rate": "Default Rate (%)"},
        )
        render_chart_card(fig_emp, "Default Rate by Employment Type", height=320, show_legend=False)
    with s2:
        home_df = compute_grouped_metrics(df, "home_ownership")
        fig_home = px.bar(
            home_df, x="home_ownership", y="default_rate", color="default_rate",
            color_continuous_scale="Teal", text_auto=".2f",
            labels={"home_ownership": "Home Ownership", "default_rate": "Default Rate (%)"},
        )
        render_chart_card(fig_home, "Default Rate by Home Ownership", height=320, show_legend=False)

    render_section_header("High-Risk & Critical-Risk Borrower Records")
    hr_df = df[df["risk_category"].isin(["High Risk", "Critical Risk"])].sort_values("risk_score", ascending=False)
    if hr_df.empty:
        st.info("No High-Risk or Critical-Risk borrowers in the current filter slice.")
    else:
        cols = ["loan_id", "customer_id", "employment_type", "annual_income", "credit_score", "debt_to_income_ratio", "loan_grade", "loan_amount", "risk_score", "risk_category", "loan_status"]
        st.dataframe(hr_df[cols].head(250), use_container_width=True, hide_index=True)
