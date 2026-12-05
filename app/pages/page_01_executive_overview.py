"""Page 1 — Executive Overview."""

from __future__ import annotations

import pandas as pd
import streamlit as st

from app.components import (
    render_chart_card,
    render_empty_state,
    render_insight_card,
    render_kpi_grid,
    render_page_header,
    render_section_header,
)
from app.filters import count_active_filters, render_global_filter_toolbar, reset_all_filters
from app.pages.shared_charts import (
    chart_default_by_grade,
    chart_default_by_income,
    chart_default_by_purpose,
    chart_monthly_default_trend,
    chart_portfolio_composition_donut,
    chart_risk_distribution,
)
from app.theme import SVG_ICONS
from src.config import INCOME_BAND_ORDER, PALETTE, RISK_CATEGORY_ORDER, VALID_LOAN_GRADES
from src.kpi_calculations import calculate_portfolio_kpis, compute_grouped_metrics


def render(df_all: pd.DataFrame) -> None:
    """Render Executive Overview dashboard page."""
    render_page_header(
        title="Executive Overview",
        subtitle="Real-time credit portfolio health, default exposure, and underwriting risk distribution across matured and active cohorts.",
        active_filter_count=count_active_filters(),
    )

    df = render_global_filter_toolbar(df_all, page_key="p1")
    if df.empty:
        render_empty_state(reset_callback=reset_all_filters, key="p1_empty_reset")
        return

    kpis = calculate_portfolio_kpis(df)

    cards = [
        {
            "label": "Total Loans",
            "value": f"{kpis['total_loans']:,}",
            "subtitle": "Validated clean loan accounts",
            "icon_svg": SVG_ICONS["portfolio"],
            "accent_bg": "#EFF6FF",
            "accent_color": PALETTE["primary_blue"],
        },
        {
            "label": "Eligible Loans",
            "value": f"{kpis['eligible_loans']:,}",
            "subtitle": "Matured cohort (Paid + Charged Off + Default)",
            "icon_svg": SVG_ICONS["quality"],
            "accent_bg": "#F0FDFA",
            "accent_color": PALETTE["accent_teal"],
        },
        {
            "label": "Total Borrowers",
            "value": f"{kpis['total_borrowers']:,}",
            "subtitle": "Distinct customer IDs represented",
            "icon_svg": SVG_ICONS["borrower"],
            "accent_bg": "#F1F5F9",
            "accent_color": PALETTE["primary_navy"],
        },
        {
            "label": "Total Loan Amount",
            "value": f"${kpis['total_loan_amount'] / 1e6:,.2f}M",
            "subtitle": f"Exact: ${kpis['total_loan_amount']:,.0f}",
            "icon_svg": SVG_ICONS["income"],
            "accent_bg": "#EFF6FF",
            "accent_color": PALETTE["primary_blue"],
        },
        {
            "label": "Defaulted Loans",
            "value": f"{kpis['defaulted_loans']:,}",
            "subtitle": "Charged Off + Default eligible accounts",
            "icon_svg": SVG_ICONS["default"],
            "accent_bg": "#FEF2F2",
            "accent_color": PALETTE["danger"],
        },
        {
            "label": "Default Rate",
            "value": f"{kpis['default_rate']:.2f}%",
            "subtitle": f"{kpis['defaulted_loans']:,} / {kpis['eligible_loans']:,} eligible loans",
            "icon_svg": SVG_ICONS["default"],
            "accent_bg": "#FEF2F2",
            "accent_color": PALETTE["danger"],
        },
        {
            "label": "Avg Loan Amount",
            "value": f"${kpis['avg_loan_amount']:,.0f}",
            "subtitle": f"Mean interest rate: {kpis['avg_interest_rate']:.2f}%",
            "icon_svg": SVG_ICONS["income"],
            "accent_bg": "#F0FDFA",
            "accent_color": PALETTE["accent_teal"],
        },
        {
            "label": "Avg Credit Score",
            "value": f"{kpis['avg_credit_score']:.1f}",
            "subtitle": f"Mean DTI ratio: {kpis['avg_dti']:.1f}%",
            "icon_svg": SVG_ICONS["risk"],
            "accent_bg": "#DCFCE7",
            "accent_color": PALETTE["success"],
        },
        {
            "label": "Outstanding Balance",
            "value": f"${kpis['outstanding_balance'] / 1e6:,.2f}M",
            "subtitle": f"Exact: ${kpis['outstanding_balance']:,.0f}",
            "icon_svg": SVG_ICONS["portfolio"],
            "accent_bg": "#FEF3C7",
            "accent_color": PALETTE["warning"],
        },
        {
            "label": "High-Risk Loans",
            "value": f"{kpis['high_risk_loans']:,}",
            "subtitle": f"{(kpis['high_risk_loans'] / kpis['total_loans'] * 100):.1f}% in High/Critical Risk",
            "icon_svg": SVG_ICONS["risk"],
            "accent_bg": "#FEF3C7",
            "accent_color": PALETTE["warning"],
        },
    ]
    render_kpi_grid(cards, columns_per_row=5)

    render_section_header("Portfolio Trends & Risk Composition", "Monthly origination volume, default trajectory, status mix, and risk stratification")
    col1, col2 = st.columns([1.45, 1.0], gap="medium")
    with col1:
        render_chart_card(
            chart_monthly_default_trend(df),
            title="Monthly Loan Originations & Default Rate Trend",
            subtitle="Bars show total loans originated; red line tracks eligible cohort default rate %.",
            height=360,
        )
    with col2:
        render_chart_card(
            chart_portfolio_composition_donut(df),
            title="Portfolio Composition by Loan Status",
            subtitle="Share of matured outcomes vs. active in-flight balances.",
            height=360,
        )

    col3, col4 = st.columns(2, gap="medium")
    with col3:
        render_chart_card(
            chart_risk_distribution(df),
            title="Prospective Risk Band Distribution",
            subtitle="Loan volume and realized default rate across the 4 underwriting tiers.",
            height=350,
            show_legend=False,
        )
    with col4:
        render_chart_card(
            chart_default_by_grade(df),
            title="Default Rate by Loan Grade (A–G)",
            subtitle="Hover bars to view exact Defaulted / Eligible numerator-denominator counts.",
            height=350,
            show_legend=False,
        )

    col5, col6 = st.columns(2, gap="medium")
    with col5:
        render_chart_card(
            chart_default_by_income(df),
            title="Default Rate by Annual Income Band",
            subtitle="Comparison of default risk across borrower income brackets.",
            height=350,
            show_legend=False,
        )
    with col6:
        render_chart_card(
            chart_default_by_purpose(df),
            title="Default Rate by Loan Purpose",
            subtitle="Ranked borrowing purposes by matured default percentage.",
            height=350,
            show_legend=False,
        )

    # Dynamic Data-Driven Insights
    render_section_header("Executive Portfolio Insights", "Automatically derived from the currently filtered cohort")
    by_grade = compute_grouped_metrics(df, "loan_grade", VALID_LOAN_GRADES)
    by_inc = compute_grouped_metrics(df, "income_band", INCOME_BAND_ORDER)
    by_purp = compute_grouped_metrics(df, "loan_purpose")
    by_risk = compute_grouped_metrics(df, "risk_category", RISK_CATEGORY_ORDER)

    ic1, ic2, ic3 = st.columns(3, gap="medium")
    with ic1:
        if not by_grade.empty:
            top_g = by_grade.sort_values("default_rate", ascending=False).iloc[0]
            low_g = by_grade.sort_values("default_rate", ascending=True).iloc[0]
            render_insight_card(
                "Grade Risk Separation",
                f"Grade <b>{top_g['loan_grade']}</b> leads defaults at <b>{top_g['default_rate']:.2f}%</b> "
                f"({int(top_g['defaulted_loans']):,}/{int(top_g['eligible_loans']):,}), compared with "
                f"<b>{low_g['default_rate']:.2f}%</b> for Grade <b>{low_g['loan_grade']}</b>.",
                PALETTE["danger"],
            )
    with ic2:
        if not by_inc.empty and not by_purp.empty:
            top_p = by_purp.iloc[0]
            top_i = by_inc.sort_values("default_rate", ascending=False).iloc[0]
            render_insight_card(
                "Income & Purpose Concentration",
                f"<b>{top_p['loan_purpose']}</b> exhibits the highest purpose default rate at <b>{top_p['default_rate']:.2f}%</b>, "
                f"while <b>{top_i['income_band']}</b> borrowers record <b>{top_i['default_rate']:.2f}%</b> defaults.",
                PALETTE["primary_blue"],
            )
    with ic3:
        if not by_risk.empty:
            crit = by_risk.sort_values("default_rate", ascending=False).iloc[0]
            render_insight_card(
                "Underwriting Risk Alignment",
                f"<b>{crit['risk_category']}</b> loans experience a <b>{crit['default_rate']:.2f}%</b> default rate "
                f"({int(crit['defaulted_loans']):,}/{int(crit['eligible_loans']):,} eligible), validating prospective tier calibration.",
                PALETTE["accent_teal"],
            )
