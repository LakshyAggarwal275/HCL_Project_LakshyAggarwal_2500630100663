"""Page 8 — Data Quality Monitor."""

from __future__ import annotations

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from app.components import (
    render_chart_card,
    render_kpi_grid,
    render_page_header,
    render_section_header,
)
from app.data_loader import load_quality_log, load_raw_loans, load_rejected_loans
from app.theme import SVG_ICONS
from src.config import DATA_QUALITY_LOG_CSV, PALETTE, REJECTED_LOANS_CSV


def render(df_clean: pd.DataFrame) -> None:
    """Render Data Quality Monitor showing raw vs clean metrics, rules, and rejected records."""
    raw_df = load_raw_loans()
    rejected_df = load_rejected_loans()
    dq_log = load_quality_log()

    render_page_header(
        title="Data Quality Monitor",
        subtitle="Complete ETL auditability: missing values, duplicates, range violations, status standardization, and quarantined rows.",
        dataset_source="raw_loans + data_quality_log + rejected_loans",
        active_filter_count=0,
    )

    raw_n = len(raw_df)
    clean_n = len(df_clean)
    rej_n = len(rejected_df)
    dup_n = int((rejected_df["rejection_reason"] == "DUPLICATE_LOAN_ID").sum()) if not rejected_df.empty else 0
    inc_imp_n = int(df_clean["income_imputed_flag"].sum()) if "income_imputed_flag" in df_clean.columns else 0
    raw_missing_total = int(raw_df.isna().sum().sum())

    render_kpi_grid(
        [
            {"label": "Raw Records Read", "value": f"{raw_n:,}", "subtitle": f"{raw_missing_total:,} raw null cells detected", "icon_svg": SVG_ICONS["explorer"], "accent_bg": "#F1F5F9", "accent_color": PALETTE["primary_navy"]},
            {"label": "Clean Records Kept", "value": f"{clean_n:,}", "subtitle": f"{clean_n / max(raw_n, 1) * 100:.2f}% pass rate", "icon_svg": SVG_ICONS["quality"], "accent_bg": "#DCFCE7", "accent_color": PALETTE["success"]},
            {"label": "Quarantined Rows", "value": f"{rej_n:,}", "subtitle": f"Accounting check: {clean_n + rej_n == raw_n}", "icon_svg": SVG_ICONS["default"], "accent_bg": "#FEF2F2", "accent_color": PALETTE["danger"]},
            {"label": "Duplicates Removed", "value": f"{dup_n:,}", "subtitle": "Preserved in rejected_loans.csv", "icon_svg": SVG_ICONS["portfolio"], "accent_bg": "#FEF3C7", "accent_color": PALETTE["warning"]},
            {"label": "Missing Income Fixed", "value": f"{inc_imp_n:,}", "subtitle": "Imputed via group median", "icon_svg": SVG_ICONS["income"], "accent_bg": "#EFF6FF", "accent_color": PALETTE["primary_blue"]},
        ],
        columns_per_row=5,
    )

    c1, c2 = st.columns(2, gap="medium")
    with c1:
        comp_df = pd.DataFrame({
            "Stage": ["Raw Input", "Validated Clean", "Quarantined / Rejected"],
            "Record Count": [raw_n, clean_n, rej_n],
        })
        fig_comp = go.Figure(
            go.Bar(
                x=comp_df["Stage"], y=comp_df["Record Count"],
                marker_color=[PALETTE["primary_navy"], PALETTE["success"], PALETTE["danger"]],
                text=comp_df["Record Count"].map(lambda v: f"{int(v):,}"),
                textposition="outside",
            )
        )
        fig_comp.update_yaxes(title_text="Row Count", range=[0, raw_n * 1.18])
        render_chart_card(fig_comp, "Before vs. After ETL Record Reconciliation", "Clean + Quarantined equals 100% of raw input records.", height=340, show_legend=False)

    with c2:
        if not rejected_df.empty:
            rej_grp = rejected_df.groupby("rejection_reason").size().reset_index(name="rows").sort_values("rows", ascending=True)
            fig_rej = go.Figure(
                go.Bar(
                    x=rej_grp["rows"], y=rej_grp["rejection_reason"], orientation="h",
                    marker_color=PALETTE["danger"], text=rej_grp["rows"].map(lambda v: f"{int(v):,}"), textposition="outside",
                )
            )
            fig_rej.update_xaxes(title_text="Quarantined Row Count", range=[0, rej_grp["rows"].max() * 1.25])
            render_chart_card(fig_rej, "Quarantined Records by Rejection Reason", height=340, show_legend=False)

    render_section_header("Applied Cleaning Rules & Measured Impact")
    st.dataframe(dq_log, use_container_width=True, hide_index=True)

    col_dl1, col_dl2 = st.columns(2)
    with col_dl1:
        if DATA_QUALITY_LOG_CSV.exists():
            st.download_button(
                "Download Data Quality Log CSV",
                data=DATA_QUALITY_LOG_CSV.read_bytes(),
                file_name="data_quality_log.csv",
                mime="text/csv",
                key="dl_dq_log",
            )
    with col_dl2:
        if REJECTED_LOANS_CSV.exists():
            st.download_button(
                "Download Rejected Records CSV",
                data=REJECTED_LOANS_CSV.read_bytes(),
                file_name="rejected_loans.csv",
                mime="text/csv",
                key="dl_rej_csv",
            )

    render_section_header("Rejected & Unresolved Record Explorer")
    if not rejected_df.empty:
        reasons = ["All Reasons"] + sorted(rejected_df["rejection_reason"].unique().tolist())
        sel_reason = st.selectbox("Filter Quarantined Records by Reason", reasons, key="dq_rej_filter")
        view_rej = rejected_df if sel_reason == "All Reasons" else rejected_df[rejected_df["rejection_reason"] == sel_reason]
        st.dataframe(view_rej, use_container_width=True, hide_index=True)
