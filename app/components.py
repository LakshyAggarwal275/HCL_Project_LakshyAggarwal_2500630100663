"""Reusable Streamlit UI components for the Loan Intelligence enterprise design system."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from app.theme import apply_plotly_theme, risk_badge_style, status_badge_style
from src.config import ACADEMIC_ATTRIBUTION, CLASS_SECTION, EVALUATION_INSTITUTION, PALETTE, ROLL_NUMBER


def render_page_header(
    title: str,
    subtitle: str,
    dataset_source: str = "Lakshy_Loan_Default_Cleaned_Dataset.csv (12,000 Clean Loans)",
    active_filter_count: int = 0,
) -> None:
    """Render top contextual header with dataset source and active filter pill."""
    filter_badge_cls = "li-pill li-pill-blue" if active_filter_count > 0 else "li-pill"
    filter_txt = f"{active_filter_count} Active Filter{'s' if active_filter_count != 1 else ''}"
    st.markdown(
        f"""
        <div class="li-page-header">
            <div>
                <h1 class="li-page-title">{title}</h1>
                <div class="li-page-sub">{subtitle}</div>
            </div>
            <div class="li-header-badges">
                <span class="li-pill li-pill-teal">Source: {dataset_source}</span>
                <span class="{filter_badge_cls}">{filter_txt}</span>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_section_header(title: str, subtitle: str = "") -> None:
    """Render clean section divider heading."""
    sub_html = f'<div class="li-section-sub">{subtitle}</div>' if subtitle else ""
    st.markdown(
        f"""
        <div class="li-section-hdr">
            <h2 class="li-section-title">{title}</h2>
            {sub_html}
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_kpi_card(
    label: str,
    value: str,
    subtitle: str,
    icon_svg: str,
    accent_bg: str = "#EFF6FF",
    accent_color: str = "#2563EB",
) -> None:
    """Render a reusable enterprise KPI card with label, metric value, icon, and context."""
    st.markdown(
        f"""
        <div class="li-kpi-card">
            <div class="li-kpi-top">
                <span class="li-kpi-label">{label}</span>
                <span class="li-kpi-icon" style="background:{accent_bg}; color:{accent_color};">
                    {icon_svg}
                </span>
            </div>
            <div class="li-kpi-value">{value}</div>
            <div class="li-kpi-sub">{subtitle}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_kpi_grid(cards: list[dict[str, Any]], columns_per_row: int = 5) -> None:
    """Render a responsive multi-row grid of KPI cards."""
    for start in range(0, len(cards), columns_per_row):
        row_cards = cards[start : start + columns_per_row]
        cols = st.columns(len(row_cards), gap="medium")
        for col, card in zip(cols, row_cards):
            with col:
                render_kpi_card(**card)


def render_chart_card(fig: go.Figure, title: str = "", subtitle: str = "", height: int = 370, show_legend: bool = True) -> None:
    """Render a styled Plotly visualization inside a clean white bordered card container."""
    styled = apply_plotly_theme(fig, height=height, show_legend=show_legend)
    with st.container(border=True):
        if title:
            st.markdown(f"**{title}**")
        if subtitle:
            st.caption(subtitle)
        st.plotly_chart(styled, use_container_width=True, config={"displayModeBar": "hover", "displaylogo": False})


def render_insight_card(title: str, body: str, accent_color: str = PALETTE["accent_teal"]) -> None:
    """Render a structured contextual analytical insight card."""
    st.markdown(
        f"""
        <div class="li-insight-card" style="border-left-color: {accent_color};">
            <div class="li-insight-title">{title}</div>
            <div class="li-insight-body">{body}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_risk_badge_html(risk_category: str) -> str:
    """Return HTML span badge styled for risk category."""
    bg, fg = risk_badge_style(risk_category)
    return f'<span class="li-badge" style="background:{bg}; color:{fg};">{risk_category}</span>'


def render_status_badge_html(loan_status: str) -> str:
    """Return HTML span badge styled for loan status."""
    bg, fg = status_badge_style(loan_status)
    return f'<span class="li-badge" style="background:{bg}; color:{fg};">{loan_status}</span>'


def render_empty_state(message: str = "No loan records match the current filter criteria.", reset_callback: Any = None, key: str = "empty_reset") -> None:
    """Render graceful empty-data state with optional filter reset action."""
    with st.container(border=True):
        st.warning(message)
        st.caption("Try widening your date window, credit score slider, or clearing category selections.")
        if reset_callback is not None:
            if st.button("Reset All Filters", key=key, type="primary"):
                reset_callback()
                st.rerun()


def render_loan_detail_inspector(df: pd.DataFrame, key_prefix: str) -> None:
    """Render an interactive single-loan record detail inspector for drill-down inspection."""
    if df.empty:
        return
    with st.container(border=True):
        st.markdown("**Loan Record Inspector (Level 3 Detail View)**")
        loan_ids = df["loan_id"].head(500).tolist()
        selected_id = st.selectbox(
            "Select Loan ID to inspect full borrower & credit profile",
            options=loan_ids,
            key=f"{key_prefix}_loan_inspector",
        )
        row = df[df["loan_id"] == selected_id].iloc[0]
        r_badge = render_risk_badge_html(str(row["risk_category"]))
        s_badge = render_status_badge_html(str(row["loan_status"]))

        c1, c2, c3, c4 = st.columns(4)
        c1.markdown(f"**Loan ID:** `{row['loan_id']}`<br>**Customer:** `{row['customer_id']}`<br>**Issue Date:** `{row['loan_issue_date']}`", unsafe_allow_html=True)
        c2.markdown(f"**Grade:** `Grade {row['loan_grade']}`<br>**Purpose:** `{row['loan_purpose']}`<br>**Term:** `{int(row['loan_term_months'])} months`", unsafe_allow_html=True)
        c3.markdown(f"**Principal:** `${row['loan_amount']:,.2f}`<br>**Balance:** `${row['outstanding_balance']:,.2f}`<br>**Interest Rate:** `{row['interest_rate']:.2f}%`", unsafe_allow_html=True)
        c4.markdown(f"**Credit Score:** `{int(row['credit_score'])}`<br>**Income:** `${row['annual_income']:,.2f}`<br>**DTI / LTI:** `{row['debt_to_income_ratio']:.1f}% / {row['loan_to_income_ratio']:.2f}`", unsafe_allow_html=True)

        st.markdown(
            f"**Status:** {s_badge} &nbsp;&nbsp; **Prospective Risk:** {r_badge} (`Score: {row['risk_score']:.2f}/100`) &nbsp;&nbsp; **Eligible for Default Rate:** `{'Yes' if int(row['is_eligible']) == 1 else 'No (Active/In-Flight)'}`",
            unsafe_allow_html=True,
        )


def render_download_card(
    title: str,
    description: str,
    file_path: Path,
    mime: str,
    button_label: str,
    key: str,
) -> None:
    """Render a download card with existence guard and confirmation feedback."""
    with st.container(border=True):
        st.markdown(f"**{title}**")
        st.caption(description)
        if file_path.exists():
            size_kb = file_path.stat().st_size / 1024.0
            size_lbl = f"{size_kb:,.1f} KB" if size_kb < 1024 else f"{size_kb / 1024:,.2f} MB"
            st.caption(f"File: `{file_path.name}` ({size_lbl})")
            data_bytes = file_path.read_bytes()
            if st.download_button(
                label=button_label,
                data=data_bytes,
                file_name=file_path.name,
                mime=mime,
                key=key,
                use_container_width=True,
            ):
                st.toast(f"Prepared {file_path.name} for download.", icon="✅")
        else:
            st.error(f"Artifact not found at `{file_path.name}`. Run `python -m src.run_pipeline`.")


def render_footer() -> None:
    """Render professional academic and platform footer."""
    st.markdown(
        f"""
        <div class="li-footer">
            <span><strong>LOAN INTELLIGENCE</strong> — Credit Risk &amp; Portfolio Analytics (Project No. 6)</span>
            <span>{ACADEMIC_ATTRIBUTION} | Roll No: {ROLL_NUMBER} | {CLASS_SECTION} | {EVALUATION_INSTITUTION}</span>
        </div>
        """,
        unsafe_allow_html=True,
    )
