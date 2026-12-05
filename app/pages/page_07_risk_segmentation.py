"""Page 7 — Risk Segmentation + Drill-Down Workflow 3 + Educational Risk Simulator."""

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
    render_risk_badge_html,
    render_section_header,
)
from app.filters import count_active_filters, render_global_filter_toolbar, reset_all_filters
from app.pages.shared_charts import chart_risk_distribution
from app.theme import SVG_ICONS
from src.config import CREDIT_SCORE_RANGE_ORDER, PALETTE, RISK_CATEGORY_ORDER, RISK_COLORS, VALID_LOAN_GRADES, VALID_LOAN_TERMS
from src.kpi_calculations import calculate_portfolio_kpis, compute_grouped_metrics
from src.risk_scoring import compute_single_risk_score


def render(df_all: pd.DataFrame) -> None:
    """Render Risk Segmentation page with Risk Bands, Simulator, and Risk -> Score Range -> Loan Details drill-down."""
    render_page_header(
        title="Risk Segmentation",
        subtitle="Documented 4-tier prospective risk bands, credit score alignment, educational risk simulator, and Drill-Down Workflow 3.",
        active_filter_count=count_active_filters(),
    )
    df = render_global_filter_toolbar(df_all, page_key="p7")
    if df.empty:
        render_empty_state(reset_callback=reset_all_filters, key="p7_empty_reset")
        return

    by_risk = compute_grouped_metrics(df, "risk_category", RISK_CATEGORY_ORDER)
    cards = []
    for band in RISK_CATEGORY_ORDER:
        match = by_risk[by_risk["risk_category"] == band]
        cnt = int(match["total_loans"].iloc[0]) if not match.empty else 0
        dr = float(match["default_rate"].iloc[0]) if not match.empty else 0.0
        elig = int(match["eligible_loans"].iloc[0]) if not match.empty else 0
        defs = int(match["defaulted_loans"].iloc[0]) if not match.empty else 0
        cards.append({
            "label": band,
            "value": f"{cnt:,}",
            "subtitle": f"Default Rate: {dr:.2f}% ({defs:,}/{elig:,})",
            "icon_svg": SVG_ICONS["risk"],
            "accent_bg": "#F8FAFC",
            "accent_color": RISK_COLORS[band],
        })
    render_kpi_grid(cards, columns_per_row=4)

    c1, c2 = st.columns(2, gap="medium")
    with c1:
        render_chart_card(chart_risk_distribution(df), "Risk Category Distribution & Default Rate", height=350, show_legend=False)
    with c2:
        fig_hist = px.histogram(
            df, x="risk_score", nbins=30, color="risk_category",
            color_discrete_map=RISK_COLORS,
            category_orders={"risk_category": list(RISK_CATEGORY_ORDER)},
            labels={"risk_score": "Prospective Risk Score (0–100)", "risk_category": "Risk Band"},
        )
        fig_hist.add_vline(x=25, line_dash="dash", line_color=PALETTE["success"])
        fig_hist.add_vline(x=45, line_dash="dash", line_color=PALETTE["warning"])
        fig_hist.add_vline(x=65, line_dash="dash", line_color=PALETTE["danger"])
        fig_hist.update_yaxes(title_text="Loan Count")
        render_chart_card(fig_hist, "Prospective Risk Score Distribution (Threshold Boundaries: 25, 45, 65)", height=350)

    render_section_header("Risk Band Summary & Threshold Documentation", "Prospective score excludes post-origination payment outcomes and protected demographics.")
    tbl = by_risk.copy()
    tbl["Threshold Range"] = tbl["risk_category"].map({
        "Low Risk": "0.00 – 24.99",
        "Moderate Risk": "25.00 – 44.99",
        "High Risk": "45.00 – 64.99",
        "Critical Risk": "65.00 – 100.00",
    })
    tbl = tbl[["risk_category", "Threshold Range", "total_loans", "eligible_loans", "defaulted_loans", "default_rate", "avg_credit_score", "avg_interest_rate", "outstanding_balance"]]
    tbl.columns = ["Risk Category", "Score Range", "Total Loans", "Eligible Loans", "Defaulted Loans", "Default Rate (%)", "Avg Credit Score", "Avg Rate (%)", "Outstanding Balance ($)"]
    st.dataframe(tbl, use_container_width=True, hide_index=True)

    # ==========================================================================
    # EDUCATIONAL RISK ASSESSMENT SIMULATOR (Non-Approval, Zero Demographics)
    # ==========================================================================
    render_section_header(
        "Educational Credit Risk Assessment Simulator",
        "Interactive simulation strictly for educational credit-risk modeling — NOT an actual loan approval or underwriting system.",
    )
    with st.container(border=True):
        st.info("Compliance Notice: This educational simulator uses strictly origination credit indicators (Credit Score, DTI, LTI, Grade, Existing Loans, Term) and never uses demographic traits (age/gender) or outcome data.")
        s1, s2, s3, s4 = st.columns(4, gap="small")
        with s1:
            sim_cs = st.slider("Credit Score", 300, 850, 680, key="sim_cs")
            sim_grade = st.selectbox("Assigned Grade", list(VALID_LOAN_GRADES), index=2, key="sim_grade")
        with s2:
            sim_income = st.number_input("Annual Income (USD)", min_value=10000, max_value=500000, value=62000, step=2000, key="sim_inc")
            sim_amt = st.number_input("Requested Loan Amount (USD)", min_value=1000, max_value=100000, value=18000, step=500, key="sim_amt")
        with s3:
            sim_dti = st.slider("Debt-to-Income Ratio (%)", 1.0, 45.0, 21.5, step=0.5, key="sim_dti")
            sim_existing = st.slider("Existing Open Loans", 0, 6, 1, key="sim_exist")
        with s4:
            sim_term = st.selectbox("Loan Term (Months)", list(VALID_LOAN_TERMS), index=2, key="sim_term")

        sim_res = compute_single_risk_score(
            credit_score=sim_cs,
            debt_to_income_ratio=sim_dti,
            annual_income=sim_income,
            loan_amount=sim_amt,
            loan_grade=sim_grade,
            existing_loans=sim_existing,
            loan_term_months=sim_term,
        )
        badge = render_risk_badge_html(str(sim_res["risk_category"]))
        r_c1, r_c2 = st.columns([1.2, 2.0])
        with r_c1:
            st.markdown(
                f"### Simulated Score: `{sim_res['risk_score']:.2f} / 100`\n"
                f"**Classification:** {badge}<br>"
                f"**Loan-to-Income Ratio:** `{sim_res['loan_to_income_ratio']:.2f}x`",
                unsafe_allow_html=True,
            )
        with r_c2:
            comp_df = pd.DataFrame({
                "Risk Factor": ["Credit Quality (40)", "Debt-to-Income (25)", "Loan-to-Income (15)", "Loan Grade (12)", "Existing Load & Term (8)"],
                "Points": [sim_res["credit_component"], sim_res["dti_component"], sim_res["lti_component"], sim_res["grade_component"], sim_res["debt_load_term_component"]],
            })
            fig_comp = go.Figure(go.Bar(x=comp_df["Points"], y=comp_df["Risk Factor"], orientation="h", marker_color=PALETTE["primary_blue"], text=comp_df["Points"].map(lambda v: f"{v:.1f} pts"), textposition="outside"))
            fig_comp.update_xaxes(title_text="Risk Score Contribution (Points)", range=[0, 45])
            render_chart_card(fig_comp, "Simulated Risk Score Breakdown", height=230, show_legend=False)

    # ==========================================================================
    # MANDATORY DRILL-DOWN WORKFLOW 3: Risk Category -> Credit Score Range -> Loan Details
    # ==========================================================================
    render_section_header(
        "Interactive Drill-Down 3: Risk Category → Credit Score Range → Loan Details",
        "Select a prospective Risk Category and narrow down by Credit Score Range to inspect specific borrower accounts.",
    )
    avail_risks = [r for r in RISK_CATEGORY_ORDER if r in df["risk_category"].unique()]
    dd_c1, dd_c2 = st.columns(2, gap="medium")
    with dd_c1:
        sel_risk = st.selectbox("Level 1 — Select Risk Category", options=["All Risk Categories"] + avail_risks, key="dd3_risk")
    risk_df = df if sel_risk == "All Risk Categories" else df[df["risk_category"] == sel_risk]

    avail_cs_ranges = [c for c in CREDIT_SCORE_RANGE_ORDER if c in risk_df["credit_score_range"].unique()]
    with dd_c2:
        sel_cs_rng = st.selectbox("Level 2 — Select Credit Score Range", options=["All Score Ranges"] + avail_cs_ranges, key="dd3_cs")
    drill_df = risk_df if sel_cs_rng == "All Score Ranges" else risk_df[risk_df["credit_score_range"] == sel_cs_rng]

    dd_kpis = calculate_portfolio_kpis(drill_df)
    st.caption(
        f"Drill-Down Selection: **Risk = {sel_risk}** → **Credit Bracket = {sel_cs_rng}** | "
        f"Loans: **{dd_kpis['total_loans']:,}** | Eligible: **{dd_kpis['eligible_loans']:,}** | "
        f"Defaulted: **{dd_kpis['defaulted_loans']:,}** | Default Rate: **{dd_kpis['default_rate']:.2f}%**"
    )

    cs_sub = compute_grouped_metrics(risk_df, "credit_score_range", CREDIT_SCORE_RANGE_ORDER)
    fig_dd3 = go.Figure(
        go.Bar(
            x=cs_sub["credit_score_range"], y=cs_sub["total_loans"],
            marker_color=PALETTE["primary_navy"],
            text=cs_sub.apply(lambda r: f"{int(r['total_loans']):,}<br>({r['default_rate']:.1f}% DR)", axis=1),
            textposition="outside",
        )
    )
    fig_dd3.update_yaxes(title_text="Loan Volume", range=[0, max(cs_sub["total_loans"].max() * 1.25, 5) if not cs_sub.empty else 5])
    render_chart_card(fig_dd3, f"Level 2 Breakdown — Credit Score Brackets inside {sel_risk}", height=300, show_legend=False)

    cols = ["loan_id", "customer_id", "risk_category", "risk_score", "credit_score", "credit_score_range", "loan_grade", "debt_to_income_ratio", "loan_amount", "loan_status"]
    st.markdown(f"**Level 3 — Matching Records ({len(drill_df):,} rows, showing top 200 by risk score)**")
    st.dataframe(drill_df.sort_values("risk_score", ascending=False)[cols].head(200), use_container_width=True, hide_index=True)
    render_loan_detail_inspector(drill_df, key_prefix="dd3")
