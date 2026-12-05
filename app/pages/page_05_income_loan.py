"""Page 5 — Income and Loan Analysis + Drill-Down Workflow 2 (Income Band -> Loan Purpose -> Loan Details)."""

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
from app.pages.shared_charts import chart_default_by_income
from app.theme import SVG_ICONS
from src.config import INCOME_BAND_ORDER, PALETTE
from src.kpi_calculations import calculate_portfolio_kpis, compute_grouped_metrics


def render(df_all: pd.DataFrame) -> None:
    """Render Income and Loan Analysis page with Income Band -> Purpose -> Loan Details drill-down."""
    render_page_header(
        title="Income and Loan Analysis",
        subtitle="Borrower income stratification, affordability ratios (LTI / DTI), and Income Band → Purpose drill-down.",
        active_filter_count=count_active_filters(),
    )
    df = render_global_filter_toolbar(df_all, page_key="p5")
    if df.empty:
        render_empty_state(reset_callback=reset_all_filters, key="p5_empty_reset")
        return

    mean_inc = float(df["annual_income"].mean())
    median_inc = float(df["annual_income"].median())
    mean_lti = float(df["loan_to_income_ratio"].mean())
    mean_dti = float(df["debt_to_income_ratio"].mean())

    render_kpi_grid(
        [
            {"label": "Avg Annual Income", "value": f"${mean_inc:,.0f}", "subtitle": f"Median: ${median_inc:,.0f}", "icon_svg": SVG_ICONS["income"], "accent_bg": "#EFF6FF", "accent_color": PALETTE["primary_blue"]},
            {"label": "Avg Loan-to-Income", "value": f"{mean_lti:.2f}x", "subtitle": "Loan Principal / Annual Income", "icon_svg": SVG_ICONS["portfolio"], "accent_bg": "#F0FDFA", "accent_color": PALETTE["accent_teal"]},
            {"label": "Avg Debt-to-Income", "value": f"{mean_dti:.2f}%", "subtitle": "Monthly obligation burden", "icon_svg": SVG_ICONS["risk"], "accent_bg": "#FEF3C7", "accent_color": PALETTE["warning"]},
            {"label": "Imputed Income Rows", "value": f"{int(df['income_imputed_flag'].sum()):,}", "subtitle": "Audited via DQ-07 median rule", "icon_svg": SVG_ICONS["quality"], "accent_bg": "#DCFCE7", "accent_color": PALETTE["success"]},
        ],
        columns_per_row=4,
    )

    c1, c2 = st.columns(2, gap="medium")
    with c1:
        inc_dist = compute_grouped_metrics(df, "income_band", INCOME_BAND_ORDER)
        fig_dist = px.bar(
            inc_dist, x="income_band", y="total_loans",
            color="income_band",
            color_discrete_sequence=[PALETTE["danger"], PALETTE["warning"], PALETTE["primary_blue"], PALETTE["accent_teal"]],
            text_auto=",",
            labels={"income_band": "Annual Income Band", "total_loans": "Loan Volume"},
        )
        render_chart_card(fig_dist, "Income Band Volume Distribution", height=350, show_legend=False)

    with c2:
        render_chart_card(chart_default_by_income(df), "Default Rate by Income Band", height=350, show_legend=False)

    c3, c4 = st.columns(2, gap="medium")
    with c3:
        sample_df = df.sample(n=min(len(df), 2000), random_state=42)
        fig_sc = px.scatter(
            sample_df, x="annual_income", y="loan_amount", color="income_band",
            category_orders={"income_band": list(INCOME_BAND_ORDER)},
            opacity=0.65,
            labels={"annual_income": "Annual Income (USD)", "loan_amount": "Loan Amount (USD)", "income_band": "Income Band"},
        )
        render_chart_card(fig_sc, "Annual Income vs. Loan Amount", "Borrowing scale across income tiers (sampled 2,000 points).", height=350)

    with c4:
        fig_lti = px.box(
            df, x="income_band", y="loan_to_income_ratio", color="income_band",
            category_orders={"income_band": list(INCOME_BAND_ORDER)},
            color_discrete_sequence=[PALETTE["danger"], PALETTE["warning"], PALETTE["primary_blue"], PALETTE["accent_teal"]],
            labels={"income_band": "Income Band", "loan_to_income_ratio": "Loan-to-Income Ratio"},
        )
        render_chart_card(fig_lti, "Loan-to-Income (LTI) Ratio by Income Band", "Lower-income borrowers absorb steeper principal-to-income ratios.", height=350, show_legend=False)

    c5, c6 = st.columns(2, gap="medium")
    with c5:
        fig_dti = px.box(
            df, x="income_band", y="debt_to_income_ratio", color="income_band",
            category_orders={"income_band": list(INCOME_BAND_ORDER)},
            color_discrete_sequence=[PALETTE["danger"], PALETTE["warning"], PALETTE["primary_blue"], PALETTE["accent_teal"]],
            labels={"income_band": "Income Band", "debt_to_income_ratio": "Debt-to-Income Ratio (%)"},
        )
        render_chart_card(fig_dti, "Debt-to-Income (DTI) Comparison", height=350, show_legend=False)

    with c6:
        elig_df = df[df["is_eligible"] == 1]
        if not elig_df.empty:
            piv = (
                elig_df.groupby(["income_band", "loan_purpose"])["default_flag"]
                .mean()
                .mul(100.0)
                .unstack(fill_value=0.0)
                .reindex(index=list(INCOME_BAND_ORDER))
            )
            fig_ip = px.imshow(
                piv, text_auto=".1f",
                color_continuous_scale=[[0, "#DCFCE7"], [0.5, "#FEF3C7"], [1.0, "#DC2626"]],
                labels=dict(x="Loan Purpose", y="Income Band", color="Default Rate (%)"),
                aspect="auto",
            )
            render_chart_card(fig_ip, "Income Band × Loan Purpose Default Heatmap (%)", height=350, show_legend=False)

    # ==========================================================================
    # MANDATORY DRILL-DOWN WORKFLOW 2: Income Band -> Loan Purpose -> Loan Details
    # ==========================================================================
    render_section_header(
        "Interactive Drill-Down 2: Income Band → Loan Purpose → Loan Details",
        "Filter from borrower income bracket down to specific borrowing purpose and underlying loan accounts.",
    )
    avail_bands = [b for b in INCOME_BAND_ORDER if b in df["income_band"].unique()]
    dd_c1, dd_c2 = st.columns(2, gap="medium")
    with dd_c1:
        sel_band = st.selectbox("Level 1 — Select Income Band", options=["All Income Bands"] + avail_bands, key="dd2_band")
    band_df = df if sel_band == "All Income Bands" else df[df["income_band"] == sel_band]

    avail_purp = sorted(band_df["loan_purpose"].unique().tolist())
    with dd_c2:
        sel_purp = st.selectbox("Level 2 — Select Loan Purpose", options=["All Purposes"] + avail_purp, key="dd2_purpose")
    drill_df = band_df if sel_purp == "All Purposes" else band_df[band_df["loan_purpose"] == sel_purp]

    dd_kpis = calculate_portfolio_kpis(drill_df)
    st.caption(
        f"Drill-Down Selection: **Income Band = {sel_band}** → **Purpose = {sel_purp}** | "
        f"Loans: **{dd_kpis['total_loans']:,}** | Eligible: **{dd_kpis['eligible_loans']:,}** | "
        f"Defaulted: **{dd_kpis['defaulted_loans']:,}** | Default Rate: **{dd_kpis['default_rate']:.2f}%**"
    )

    p_sub = compute_grouped_metrics(band_df, "loan_purpose")
    fig_dd2 = go.Figure(
        go.Bar(
            x=p_sub["loan_purpose"],
            y=p_sub["default_rate"],
            marker_color=PALETTE["accent_teal"],
            text=p_sub["default_rate"].map(lambda v: f"{v:.1f}%"),
            textposition="outside",
            customdata=list(zip(p_sub["defaulted_loans"], p_sub["eligible_loans"], p_sub["total_loans"])),
            hovertemplate="<b>%{x}</b><br>Default Rate: %{y:.2f}%<br>Defaulted / Eligible: %{customdata[0]:,} / %{customdata[1]:,} (Total: %{customdata[2]:,})<extra></extra>",
        )
    )
    fig_dd2.update_yaxes(title_text="Default Rate (%)", range=[0, max(p_sub["default_rate"].max() * 1.25, 10) if not p_sub.empty else 10])
    render_chart_card(fig_dd2, f"Level 2 Breakdown — Purpose Default Rates within {sel_band}", height=300, show_legend=False)

    show_cols = ["loan_id", "customer_id", "income_band", "annual_income", "loan_purpose", "loan_amount", "loan_to_income_ratio", "loan_grade", "loan_status", "risk_category"]
    st.markdown(f"**Level 3 — Matching Records ({len(drill_df):,} rows, showing top 200)**")
    st.dataframe(drill_df.sort_values("loan_amount", ascending=False)[show_cols].head(200), use_container_width=True, hide_index=True)
    render_loan_detail_inspector(drill_df, key_prefix="dd2")
