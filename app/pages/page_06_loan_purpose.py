"""Page 6 — Loan Purpose Analysis."""

from __future__ import annotations

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from app.components import (
    render_chart_card,
    render_empty_state,
    render_kpi_grid,
    render_loan_detail_inspector,
    render_page_header,
    render_section_header,
)
from app.filters import count_active_filters, render_global_filter_toolbar, reset_all_filters
from app.pages.shared_charts import chart_default_by_purpose
from app.theme import SVG_ICONS
from src.config import PALETTE, RISK_CATEGORY_ORDER, RISK_COLORS
from src.kpi_calculations import compute_grouped_metrics


def render(df_all: pd.DataFrame) -> None:
    """Render Loan Purpose Analysis page."""
    render_page_header(
        title="Loan Purpose Analysis",
        subtitle="Portfolio allocation, funded principal, outstanding balances, and risk mix across all 7 loan purposes.",
        active_filter_count=count_active_filters(),
    )
    df = render_global_filter_toolbar(df_all, page_key="p6")
    if df.empty:
        render_empty_state(reset_callback=reset_all_filters, key="p6_empty_reset")
        return

    purp_df = compute_grouped_metrics(df, "loan_purpose")
    highest_dr = purp_df.iloc[0]
    largest_vol = purp_df.sort_values("total_loan_amount", ascending=False).iloc[0]
    safest = purp_df.sort_values("default_rate", ascending=True).iloc[0]

    render_kpi_grid(
        [
            {"label": "Loan Purposes", "value": f"{df['loan_purpose'].nunique()}", "subtitle": "Standardized categories", "icon_svg": SVG_ICONS["purpose"], "accent_bg": "#EFF6FF", "accent_color": PALETTE["primary_blue"]},
            {"label": "Largest Principal Share", "value": str(largest_vol["loan_purpose"]), "subtitle": f"${largest_vol['total_loan_amount'] / 1e6:,.2f}M ({int(largest_vol['total_loans']):,} loans)", "icon_svg": SVG_ICONS["portfolio"], "accent_bg": "#F0FDFA", "accent_color": PALETTE["accent_teal"]},
            {"label": "Highest Default Purpose", "value": str(highest_dr["loan_purpose"]), "subtitle": f"{highest_dr['default_rate']:.2f}% ({int(highest_dr['defaulted_loans']):,}/{int(highest_dr['eligible_loans']):,})", "icon_svg": SVG_ICONS["default"], "accent_bg": "#FEF2F2", "accent_color": PALETTE["danger"]},
            {"label": "Lowest Default Purpose", "value": str(safest["loan_purpose"]), "subtitle": f"{safest['default_rate']:.2f}% ({int(safest['defaulted_loans']):,}/{int(safest['eligible_loans']):,})", "icon_svg": SVG_ICONS["quality"], "accent_bg": "#DCFCE7", "accent_color": PALETTE["success"]},
        ],
        columns_per_row=4,
    )

    c1, c2 = st.columns(2, gap="medium")
    with c1:
        p_vol = purp_df.sort_values("total_loans", ascending=False)
        fig_cnt = go.Figure(
            go.Bar(
                x=p_vol["loan_purpose"], y=p_vol["total_loans"],
                marker_color=PALETTE["primary_navy"], text=p_vol["total_loans"].map(lambda v: f"{int(v):,}"), textposition="outside",
            )
        )
        fig_cnt.update_yaxes(title_text="Total Loans", range=[0, p_vol["total_loans"].max() * 1.2])
        render_chart_card(fig_cnt, "Loan Volume by Purpose", height=350, show_legend=False)

    with c2:
        p_amt = purp_df.sort_values("total_loan_amount", ascending=False)
        fig_amt = go.Figure(
            go.Bar(
                x=p_amt["loan_purpose"], y=p_amt["total_loan_amount"] / 1e6,
                marker_color=PALETTE["accent_teal"], text=p_amt["total_loan_amount"].map(lambda v: f"${v / 1e6:.1f}M"), textposition="outside",
            )
        )
        fig_amt.update_yaxes(title_text="Total Principal ($ Millions)", range=[0, (p_amt["total_loan_amount"].max() / 1e6) * 1.2])
        render_chart_card(fig_amt, "Total Principal Exposure by Purpose", height=350, show_legend=False)

    c3, c4 = st.columns(2, gap="medium")
    with c3:
        render_chart_card(chart_default_by_purpose(df), "Default Rate by Loan Purpose", height=360, show_legend=False)
    with c4:
        p_bal = purp_df.sort_values("outstanding_balance", ascending=False)
        fig_bal = go.Figure(
            go.Bar(
                x=p_bal["loan_purpose"], y=p_bal["outstanding_balance"] / 1e6,
                marker_color=PALETTE["warning"], text=p_bal["outstanding_balance"].map(lambda v: f"${v / 1e6:.1f}M"), textposition="outside",
            )
        )
        fig_bal.update_yaxes(title_text="Outstanding Balance ($ Millions)", range=[0, (p_bal["outstanding_balance"].max() / 1e6) * 1.2])
        render_chart_card(fig_bal, "Outstanding Balance by Loan Purpose", height=360, show_legend=False)

    risk_purp = df.groupby(["loan_purpose", "risk_category"]).size().reset_index(name="loan_count")
    fig_rp = px.bar(
        risk_purp, x="loan_purpose", y="loan_count", color="risk_category",
        color_discrete_map=RISK_COLORS,
        category_orders={"risk_category": list(RISK_CATEGORY_ORDER)},
        barmode="stack",
        labels={"loan_purpose": "Loan Purpose", "loan_count": "Loans", "risk_category": "Risk Category"},
    )
    render_chart_card(fig_rp, "Prospective Risk Category Composition by Loan Purpose", height=350)

    render_section_header("Purpose-Specific Loan Records")
    chosen_purpose = st.selectbox("Filter records by Loan Purpose", options=["All Purposes"] + sorted(df["loan_purpose"].unique()), key="p6_purp_sel")
    sub_df = df if chosen_purpose == "All Purposes" else df[df["loan_purpose"] == chosen_purpose]
    cols = ["loan_id", "customer_id", "loan_purpose", "loan_grade", "loan_amount", "interest_rate", "annual_income", "loan_status", "risk_category", "outstanding_balance"]
    st.dataframe(sub_df[cols].head(200), use_container_width=True, hide_index=True)
    render_loan_detail_inspector(sub_df, key_prefix="p6")
