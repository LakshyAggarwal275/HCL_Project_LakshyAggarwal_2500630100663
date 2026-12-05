"""Page 10 — Dataset Explorer."""

from __future__ import annotations

import math
import pandas as pd
import streamlit as st

from app.components import (
    render_empty_state,
    render_kpi_grid,
    render_loan_detail_inspector,
    render_page_header,
    render_section_header,
)
from app.data_loader import load_public_reference, load_raw_loans
from app.filters import count_active_filters, render_global_filter_toolbar, reset_all_filters
from app.theme import SVG_ICONS
from src.config import PALETTE, PUBLIC_GERMAN_CREDIT_CSV, RAW_SYNTHETIC_CSV, SUBMISSION_CLEAN_CSV, SUBMISSION_RAW_CSV


def render(df_all: pd.DataFrame) -> None:
    """Render searchable, sortable, paginated Dataset Explorer with downloads."""
    render_page_header(
        title="Dataset Explorer",
        subtitle="Searchable, column-customizable portfolio explorer with pagination, summary stats, and dataset downloads.",
        active_filter_count=count_active_filters(),
    )

    tab_clean, tab_public = st.tabs(["Primary Analytical Portfolio (Cleaned Synthetic)", "Public Reference Dataset (UCI German Credit)"])

    with tab_clean:
        df = render_global_filter_toolbar(df_all, page_key="p10")
        if df.empty:
            render_empty_state(reset_callback=reset_all_filters, key="p10_empty_reset")
            return

        render_kpi_grid(
            [
                {"label": "Matching Records", "value": f"{len(df):,}", "subtitle": f"Out of {len(df_all):,} clean rows", "icon_svg": SVG_ICONS["explorer"], "accent_bg": "#EFF6FF", "accent_color": PALETTE["primary_blue"]},
                {"label": "Mean Loan Amount", "value": f"${df['loan_amount'].mean():,.0f}", "subtitle": f"Max: ${df['loan_amount'].max():,.0f}", "icon_svg": SVG_ICONS["income"], "accent_bg": "#F0FDFA", "accent_color": PALETTE["accent_teal"]},
                {"label": "Mean Credit Score", "value": f"{df['credit_score'].mean():.1f}", "subtitle": f"Median: {df['credit_score'].median():.0f}", "icon_svg": SVG_ICONS["risk"], "accent_bg": "#DCFCE7", "accent_color": PALETTE["success"]},
                {"label": "Mean Risk Score", "value": f"{df['risk_score'].mean():.2f}", "subtitle": "Prospective 0–100 scale", "icon_svg": SVG_ICONS["default"], "accent_bg": "#FEF3C7", "accent_color": PALETTE["warning"]},
            ],
            columns_per_row=4,
        )

        render_section_header("Search, Column Selection & Sorting")
        s_c1, s_c2, s_c3 = st.columns([1.8, 1.2, 1.0], gap="small")
        with s_c1:
            search_term = st.text_input("Search by Loan ID, Customer ID, Purpose, or Status", value="", placeholder="e.g. LN-000105 or Small Business", key="exp_search").strip()
        with s_c2:
            sort_options = ["loan_issue_date", "loan_amount", "credit_score", "risk_score", "annual_income", "outstanding_balance", "interest_rate"]
            sort_col = st.selectbox("Sort By", options=sort_options, key="exp_sort_col")
        with s_c3:
            sort_dir = st.selectbox("Order", options=["Descending", "Ascending"], key="exp_sort_dir")

        work_df = df.drop(columns=["loan_issue_date_dt"], errors="ignore").copy()
        if search_term:
            q = search_term.lower()
            search_mask = (
                work_df["loan_id"].astype(str).str.lower().str.contains(q, na=False)
                | work_df["customer_id"].astype(str).str.lower().str.contains(q, na=False)
                | work_df["loan_purpose"].astype(str).str.lower().str.contains(q, na=False)
                | work_df["loan_status"].astype(str).str.lower().str.contains(q, na=False)
            )
            work_df = work_df.loc[search_mask]

        if work_df.empty:
            st.warning(f"No records matched search query `{search_term}`.")
            return

        work_df = work_df.sort_values(sort_col, ascending=(sort_dir == "Ascending")).reset_index(drop=True)

        default_cols = [
            "loan_id", "customer_id", "loan_issue_date", "loan_grade", "loan_purpose",
            "annual_income", "credit_score", "loan_amount", "interest_rate",
            "loan_status", "risk_score", "risk_category", "outstanding_balance",
        ]
        selected_cols = st.multiselect(
            "Visible Table Columns",
            options=list(work_df.columns),
            default=[c for c in default_cols if c in work_df.columns],
            key="exp_cols",
        )
        if not selected_cols:
            selected_cols = default_cols

        # Pagination controls
        p1, p2, p3 = st.columns([1, 1, 2])
        with p1:
            page_size = st.selectbox("Rows per Page", options=[25, 50, 100, 250], index=1, key="exp_page_size")
        total_pages = max(1, math.ceil(len(work_df) / page_size))
        with p2:
            page_num = st.number_input("Page", min_value=1, max_value=total_pages, value=1, step=1, key="exp_page_num")
        with p3:
            start_idx = (page_num - 1) * page_size
            end_idx = min(start_idx + page_size, len(work_df))
            st.markdown(f"<div style='padding-top:30px;color:#64748B;font-size:13px'>Showing rows <b>{start_idx + 1:,}–{end_idx:,}</b> of <b>{len(work_df):,}</b> (Page {page_num} of {total_pages})</div>", unsafe_allow_html=True)

        page_slice = work_df.iloc[start_idx:end_idx][selected_cols]
        st.dataframe(page_slice, use_container_width=True, hide_index=True)

        render_loan_detail_inspector(work_df, key_prefix="p10")

        render_section_header("Dataset Downloads & Summary Statistics")
        dl1, dl2, dl3 = st.columns(3)
        with dl1:
            if SUBMISSION_RAW_CSV.exists():
                st.download_button("Download Raw Synthetic CSV", data=SUBMISSION_RAW_CSV.read_bytes(), file_name=SUBMISSION_RAW_CSV.name, mime="text/csv", key="exp_dl_raw", use_container_width=True)
        with dl2:
            if SUBMISSION_CLEAN_CSV.exists():
                st.download_button("Download Cleaned Synthetic CSV", data=SUBMISSION_CLEAN_CSV.read_bytes(), file_name=SUBMISSION_CLEAN_CSV.name, mime="text/csv", key="exp_dl_clean", use_container_width=True)
        with dl3:
            st.download_button("Download Filtered View CSV", data=work_df[selected_cols].to_csv(index=False).encode("utf-8"), file_name="filtered_loans_view.csv", mime="text/csv", key="exp_dl_filt", use_container_width=True)

        with st.expander("View Numerical Dataset Statistics", expanded=False):
            num_df = work_df.select_dtypes(include="number").describe().T.round(2)
            st.dataframe(num_df, use_container_width=True)

    with tab_public:
        st.info("Strict Separation Policy: This UCI Statlog German Credit dataset (CC BY 4.0) is stored separately in `data/raw/public_reference/` for domain benchmarking and is never mixed into the primary analytical warehouse.")
        pub_df = load_public_reference()
        if pub_df.empty:
            st.warning("Public reference dataset file not found.")
        else:
            st.write(f"Rows: **{len(pub_df):,}** | Columns: **{len(pub_df.columns)}** | Bad Credit Rate: **{(pub_df['default_indicator'].mean() * 100):.2f}%**")
            st.dataframe(pub_df.head(100), use_container_width=True, hide_index=True)
            if PUBLIC_GERMAN_CREDIT_CSV.exists():
                st.download_button("Download UCI German Credit Reference CSV", data=PUBLIC_GERMAN_CREDIT_CSV.read_bytes(), file_name=PUBLIC_GERMAN_CREDIT_CSV.name, mime="text/csv", key="exp_dl_pub")
