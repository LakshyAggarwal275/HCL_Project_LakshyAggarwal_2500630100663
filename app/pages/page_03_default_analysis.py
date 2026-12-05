"""Page 3 — Default Analysis + Drill-Down Workflow 1 (Loan Grade -> Loan Status -> Loan Details)."""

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
from app.pages.shared_charts import (
    chart_default_by_grade,
    chart_default_by_income,
    chart_default_by_purpose,
    chart_monthly_default_trend,
)
from app.theme import SVG_ICONS
from src.config import PALETTE, STATUS_COLORS, VALID_LOAN_GRADES
from src.kpi_calculations import calculate_portfolio_kpis


def render(df_all: pd.DataFrame) -> None:
    """Render Default Analysis page with interactive Grade -> Status -> Loan Details drill-down."""
    render_page_header(
        title="Default Analysis",
        subtitle="Matured default-rate diagnostics across grades, income tiers, purposes, and interactive 3-level drill-down.",
        active_filter_count=count_active_filters(),
    )
    df = render_global_filter_toolbar(df_all, page_key="p3")
    if df.empty:
        render_empty_state(reset_callback=reset_all_filters, key="p3_empty_reset")
        return

    kpis = calculate_portfolio_kpis(df)
    default_principal = float(df.loc[(df["is_eligible"] == 1) & (df["default_flag"] == 1), "loan_amount"].sum())

    render_kpi_grid(
        [
            {"label": "Overall Default Rate", "value": f"{kpis['default_rate']:.2f}%", "subtitle": f"{kpis['defaulted_loans']:,} / {kpis['eligible_loans']:,} eligible loans", "icon_svg": SVG_ICONS["default"], "accent_bg": "#FEF2F2", "accent_color": PALETTE["danger"]},
            {"label": "Defaulted Loans", "value": f"{kpis['defaulted_loans']:,}", "subtitle": "Charged Off + Default accounts", "icon_svg": SVG_ICONS["default"], "accent_bg": "#FEF2F2", "accent_color": PALETTE["danger"]},
            {"label": "Eligible Loans", "value": f"{kpis['eligible_loans']:,}", "subtitle": "Denominator for Default Rate", "icon_svg": SVG_ICONS["quality"], "accent_bg": "#F0FDFA", "accent_color": PALETTE["accent_teal"]},
            {"label": "Defaulted Principal", "value": f"${default_principal / 1e6:,.2f}M", "subtitle": "Total originated amount in defaults", "icon_svg": SVG_ICONS["income"], "accent_bg": "#FEF3C7", "accent_color": PALETTE["warning"]},
        ],
        columns_per_row=4,
    )

    c1, c2 = st.columns(2, gap="medium")
    with c1:
        render_chart_card(chart_default_by_grade(df), "Default Rate by Loan Grade", "Escalation across A–G credit grades.", height=340, show_legend=False)
    with c2:
        render_chart_card(chart_default_by_income(df), "Default Rate by Income Band", "Income cushion effect on default propensity.", height=340, show_legend=False)

    c3, c4 = st.columns(2, gap="medium")
    with c3:
        render_chart_card(chart_default_by_purpose(df), "Default Rate by Loan Purpose", "Purpose-specific loss incidence.", height=340, show_legend=False)
    with c4:
        render_chart_card(chart_monthly_default_trend(df), "Monthly Default Rate Trend", "Origination volume vs. monthly eligible default rate.", height=340)

    # ==========================================================================
    # MANDATORY DRILL-DOWN WORKFLOW 1: Loan Grade -> Loan Status -> Loan Details
    # ==========================================================================
    render_section_header(
        "Interactive Drill-Down 1: Loan Grade → Loan Status → Loan Details",
        "Select a Loan Grade in Level 1 to dynamically update Level 2 status distribution, KPIs, and Level 3 loan records.",
    )
    avail_grades = [g for g in VALID_LOAN_GRADES if g in df["loan_grade"].unique()]
    d_c1, d_c2 = st.columns(2, gap="medium")
    with d_c1:
        sel_grade = st.selectbox("Level 1 — Select Loan Grade", options=["All Grades"] + avail_grades, key="dd1_grade")
    grade_df = df if sel_grade == "All Grades" else df[df["loan_grade"] == sel_grade]
    avail_statuses = sorted(grade_df["loan_status"].unique().tolist())

    with d_c2:
        sel_status = st.selectbox("Level 2 — Select Loan Status", options=["All Statuses"] + avail_statuses, key="dd1_status")
    drill_df = grade_df if sel_status == "All Statuses" else grade_df[grade_df["loan_status"] == sel_status]

    dd_kpis = calculate_portfolio_kpis(drill_df)
    st.caption(
        f"Drill-Down Selection: **Grade = {sel_grade}** → **Status = {sel_status}** | "
        f"Matching Loans: **{dd_kpis['total_loans']:,}** | Eligible: **{dd_kpis['eligible_loans']:,}** | "
        f"Defaulted: **{dd_kpis['defaulted_loans']:,}** | Segment Default Rate: **{dd_kpis['default_rate']:.2f}%** | "
        f"Balance: **${dd_kpis['outstanding_balance']:,.0f}**"
    )

    s_counts = grade_df.groupby("loan_status").agg(loans=("loan_id", "count"), principal=("loan_amount", "sum")).reset_index()
    fig_dd = go.Figure(
        go.Bar(
            x=s_counts["loan_status"],
            y=s_counts["loans"],
            marker_color=[STATUS_COLORS.get(s, PALETTE["primary_blue"]) for s in s_counts["loan_status"]],
            text=s_counts["loans"].map(lambda v: f"{int(v):,}"),
            textposition="outside",
            customdata=s_counts["principal"],
            hovertemplate="<b>%{x}</b><br>Loans: %{y:,}<br>Principal: $%{customdata:,.0f}<extra></extra>",
        )
    )
    fig_dd.update_yaxes(title_text="Loans in Selected Grade", range=[0, max(s_counts["loans"].max() * 1.2, 5) if not s_counts.empty else 5])
    render_chart_card(fig_dd, f"Level 2 Breakdown — Loan Status Distribution within {sel_grade}", height=300, show_legend=False)

    show_cols = [
        "loan_id", "customer_id", "loan_issue_date", "loan_grade", "loan_status",
        "loan_purpose", "loan_amount", "interest_rate", "credit_score", "risk_category", "outstanding_balance",
    ]
    st.markdown(f"**Level 3 — Matching Loan Records ({len(drill_df):,} rows, showing top 200 by balance)**")
    display_df = drill_df.sort_values(["default_flag", "outstanding_balance"], ascending=[False, False])[show_cols].head(200)
    st.dataframe(display_df, use_container_width=True, hide_index=True)
    render_loan_detail_inspector(drill_df, key_prefix="dd1")
