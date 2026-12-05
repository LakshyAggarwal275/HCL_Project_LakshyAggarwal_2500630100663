"""Page 9 — SQL Analytics (Read-Only SQLite Star-Schema Query Workbench)."""

from __future__ import annotations

import pandas as pd
import plotly.express as px
import streamlit as st

from app.components import (
    render_chart_card,
    render_kpi_grid,
    render_page_header,
    render_section_header,
)
from app.data_loader import get_named_sql_queries, load_sql_table_counts, run_cached_readonly_sql
from app.theme import SVG_ICONS
from src.config import PALETTE
from src.database import validate_readonly_sql


def render(_df_clean: pd.DataFrame) -> None:
    """Render safe read-only SQL Analytics page connected to SQLite star schema."""
    render_page_header(
        title="SQL Analytics",
        subtitle="Execute curated and custom read-only SQLite star-schema queries with automatic chart visualization and CSV export.",
        dataset_source="SQLite 3 Warehouse (database/loan_analytics.db)",
        active_filter_count=0,
    )

    counts = load_sql_table_counts()
    render_kpi_grid(
        [
            {"label": "FACT_LOANS", "value": f"{counts.get('FACT_LOANS', 0):,}", "subtitle": "Fact records", "icon_svg": SVG_ICONS["sql"], "accent_bg": "#EFF6FF", "accent_color": PALETTE["primary_blue"]},
            {"label": "DIM_CUSTOMER", "value": f"{counts.get('DIM_CUSTOMER', 0):,}", "subtitle": "Unique borrowers", "icon_svg": SVG_ICONS["borrower"], "accent_bg": "#F0FDFA", "accent_color": PALETTE["accent_teal"]},
            {"label": "DIM_DATE", "value": f"{counts.get('DIM_DATE', 0):,}", "subtitle": "Origination dates", "icon_svg": SVG_ICONS["portfolio"], "accent_bg": "#F1F5F9", "accent_color": PALETTE["primary_navy"]},
            {"label": "DIM_LOAN_PURPOSE", "value": f"{counts.get('DIM_LOAN_PURPOSE', 0):,}", "subtitle": "Standard purposes", "icon_svg": SVG_ICONS["purpose"], "accent_bg": "#FEF3C7", "accent_color": PALETTE["warning"]},
            {"label": "DIM_LOAN_GRADE", "value": f"{counts.get('DIM_LOAN_GRADE', 0):,}", "subtitle": "Credit grades (A–G)", "icon_svg": SVG_ICONS["risk"], "accent_bg": "#DCFCE7", "accent_color": PALETTE["success"]},
        ],
        columns_per_row=5,
    )

    queries = get_named_sql_queries()
    query_map = {q.title: q for q in queries}

    render_section_header("Curated Analytical SQL Queries", "Includes JOIN, GROUP BY, CASE, aggregate functions, subqueries, and LAG() window analysis.")
    selected_title = st.selectbox("Select Analytical SQL Query", options=list(query_map.keys()), key="sql_query_selector")
    q_obj = query_map[selected_title]

    st.info(f"**Query Purpose:** {q_obj.description}")

    mode = st.radio(
        "Execution Mode",
        options=["Use Selected Curated Query", "Edit / Write Custom Read-Only SELECT Query"],
        horizontal=True,
        key="sql_mode",
    )

    if mode == "Use Selected Curated Query":
        st.code(q_obj.sql, language="sql")
        active_sql = q_obj.sql
    else:
        active_sql = st.text_area(
            "Read-Only SQLite Query (SELECT / WITH only — DML/DDL writes are blocked)",
            value=q_obj.sql,
            height=220,
            key="sql_custom_box",
        )

    run_btn = st.button("Execute SQL Query", type="primary", key="sql_execute_btn")

    # Auto-execute curated query on first view or when button is clicked
    if run_btn or mode == "Use Selected Curated Query":
        is_safe, reason = validate_readonly_sql(active_sql)
        if not is_safe:
            st.error(f"Query Blocked by Read-Only Security Guard: {reason}")
            return

        try:
            with st.spinner("Running SQL query on star schema..."):
                res_df = run_cached_readonly_sql(active_sql)
            st.success(f"Query executed successfully — returned {len(res_df):,} row(s) x {len(res_df.columns)} column(s).")

            st.dataframe(res_df, use_container_width=True, hide_index=True)
            st.download_button(
                "Export Query Result CSV",
                data=res_df.to_csv(index=False).encode("utf-8"),
                file_name=f"{q_obj.query_id}_result.csv",
                mime="text/csv",
                key="sql_export_csv",
            )

            # Automatic result visualization when shape is suitable
            if not res_df.empty and len(res_df) >= 2 and len(res_df.columns) >= 2:
                x_col = res_df.columns[0]
                num_cols = [c for c in res_df.columns[1:] if pd.api.types.is_numeric_dtype(res_df[c])]
                if num_cols:
                    preferred_y = "default_rate_pct" if "default_rate_pct" in num_cols else num_cols[0]
                    chosen_y = st.selectbox("Select Numeric Metric to Visualize", options=num_cols, index=num_cols.index(preferred_y), key="sql_viz_col")
                    if "month" in x_col.lower():
                        fig = px.line(res_df, x=x_col, y=chosen_y, markers=True, color_discrete_sequence=[PALETTE["danger"]])
                    else:
                        fig = px.bar(res_df.head(25), x=x_col, y=chosen_y, color_discrete_sequence=[PALETTE["primary_blue"]], text_auto=True)
                    render_chart_card(fig, f"SQL Query Visualization — {chosen_y} by {x_col}", height=340, show_legend=False)
        except Exception as exc:
            st.error(f"SQLite Execution Error: {exc}")
