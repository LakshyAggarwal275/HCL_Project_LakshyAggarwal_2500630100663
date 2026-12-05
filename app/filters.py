"""Persistent global filter state and interactive toolbar across analytical pages."""

from __future__ import annotations

from datetime import date
import pandas as pd
import streamlit as st

from src.config import (
    ALL_VALID_LOAN_STATUSES,
    INCOME_BAND_ORDER,
    RISK_CATEGORY_ORDER,
    VALID_EMPLOYMENT_TYPES,
    VALID_LOAN_GRADES,
    VALID_LOAN_PURPOSES,
)


def init_filter_state(df: pd.DataFrame) -> None:
    """Initialize global session-state filters cleanly if not already set."""
    min_dt = df["loan_issue_date_dt"].min().date() if not df.empty else date(2023, 1, 1)
    max_dt = df["loan_issue_date_dt"].max().date() if not df.empty else date(2025, 12, 31)
    min_cs = int(df["credit_score"].min()) if not df.empty else 300
    max_cs = int(df["credit_score"].max()) if not df.empty else 850
    min_amt = float(df["loan_amount"].min()) if not df.empty else 500.0
    max_amt = float(df["loan_amount"].max()) if not df.empty else 50000.0

    defaults = {
        "flt_date_range": (min_dt, max_dt),
        "flt_grades": [],
        "flt_purposes": [],
        "flt_statuses": [],
        "flt_employment": [],
        "flt_income_bands": [],
        "flt_risk_categories": [],
        "flt_credit_range": (min_cs, max_cs),
        "flt_amount_range": (min_amt, max_amt),
        "flt_defaults_bounds": {
            "date": (min_dt, max_dt),
            "cs": (min_cs, max_cs),
            "amt": (min_amt, max_amt),
        },
    }
    for k, v in defaults.items():
        if k not in st.session_state:
            st.session_state[k] = v


def reset_all_filters() -> None:
    """Reset every global filter and all widget UI keys back to portfolio defaults."""
    bounds = st.session_state.get("flt_defaults_bounds", {})
    st.session_state["flt_date_range"] = bounds.get("date", (date(2023, 1, 1), date(2025, 12, 31)))
    st.session_state["flt_grades"] = []
    st.session_state["flt_purposes"] = []
    st.session_state["flt_statuses"] = []
    st.session_state["flt_employment"] = []
    st.session_state["flt_income_bands"] = []
    st.session_state["flt_risk_categories"] = []
    st.session_state["flt_credit_range"] = bounds.get("cs", (300, 850))
    st.session_state["flt_amount_range"] = bounds.get("amt", (1500.0, 45000.0))

    # Clear cached widget keys so Streamlit widgets reinitialize cleanly from flt_* defaults
    for key in list(st.session_state.keys()):
        if key.startswith("_ui_"):
            del st.session_state[key]
    st.session_state["_active_filter_page"] = None


def _sync_page_widget_keys(page_key: str) -> None:
    """Ensure widget keys for page_key reflect shared flt_* state whenever switching pages or resetting."""
    mapping = {
        f"_ui_date_{page_key}": "flt_date_range",
        f"_ui_grade_{page_key}": "flt_grades",
        f"_ui_risk_{page_key}": "flt_risk_categories",
        f"_ui_purp_{page_key}": "flt_purposes",
        f"_ui_status_{page_key}": "flt_statuses",
        f"_ui_inc_{page_key}": "flt_income_bands",
        f"_ui_emp_{page_key}": "flt_employment",
        f"_ui_cs_{page_key}": "flt_credit_range",
        f"_ui_amt_{page_key}": "flt_amount_range",
    }
    switched_page = st.session_state.get("_active_filter_page") != page_key
    for w_key, state_key in mapping.items():
        if switched_page or w_key not in st.session_state:
            val = st.session_state[state_key]
            st.session_state[w_key] = list(val) if isinstance(val, list) else val
    st.session_state["_active_filter_page"] = page_key


def count_active_filters() -> int:
    """Compute exact count of currently active user-applied filters."""
    bounds = st.session_state.get("flt_defaults_bounds", {})
    count = 0
    if st.session_state.get("flt_date_range") != bounds.get("date"):
        count += 1
    for list_key in ("flt_grades", "flt_purposes", "flt_statuses", "flt_employment", "flt_income_bands", "flt_risk_categories"):
        if st.session_state.get(list_key):
            count += 1
    if st.session_state.get("flt_credit_range") != bounds.get("cs"):
        count += 1
    if st.session_state.get("flt_amount_range") != bounds.get("amt"):
        count += 1
    return count


def apply_global_filters(df: pd.DataFrame) -> pd.DataFrame:
    """Apply all 9 session-state filter criteria cleanly to the loan DataFrame."""
    if df.empty:
        return df

    mask = pd.Series(True, index=df.index)

    dr = st.session_state.get("flt_date_range")
    if isinstance(dr, (tuple, list)) and len(dr) == 2:
        start_d, end_d = pd.Timestamp(dr[0]), pd.Timestamp(dr[1])
        mask &= (df["loan_issue_date_dt"] >= start_d) & (df["loan_issue_date_dt"] <= end_d)

    if st.session_state.get("flt_grades"):
        mask &= df["loan_grade"].isin(st.session_state["flt_grades"])
    if st.session_state.get("flt_purposes"):
        mask &= df["loan_purpose"].isin(st.session_state["flt_purposes"])
    if st.session_state.get("flt_statuses"):
        mask &= df["loan_status"].isin(st.session_state["flt_statuses"])
    if st.session_state.get("flt_employment"):
        mask &= df["employment_type"].isin(st.session_state["flt_employment"])
    if st.session_state.get("flt_income_bands"):
        mask &= df["income_band"].isin(st.session_state["flt_income_bands"])
    if st.session_state.get("flt_risk_categories"):
        mask &= df["risk_category"].isin(st.session_state["flt_risk_categories"])

    cs_rng = st.session_state.get("flt_credit_range")
    if cs_rng and len(cs_rng) == 2:
        mask &= (df["credit_score"] >= cs_rng[0]) & (df["credit_score"] <= cs_rng[1])

    amt_rng = st.session_state.get("flt_amount_range")
    if amt_rng and len(amt_rng) == 2:
        mask &= (df["loan_amount"] >= amt_rng[0]) & (df["loan_amount"] <= amt_rng[1])

    return df.loc[mask].copy()


def render_global_filter_toolbar(df: pd.DataFrame, filtered_df: pd.DataFrame | None = None, page_key: str = "global") -> pd.DataFrame:
    """Render synchronized persistent filter toolbar with quick selectors, reset, and export."""
    init_filter_state(df)
    _sync_page_widget_keys(page_key)
    bounds = st.session_state["flt_defaults_bounds"]
    min_dt, max_dt = bounds["date"]
    min_cs, max_cs = bounds["cs"]
    min_amt, max_amt = bounds["amt"]

    with st.container(border=True):
        c1, c2, c3, c4, c5 = st.columns([2.2, 2.0, 2.0, 1.3, 1.4], gap="small")
        with c1:
            dr_val = st.date_input(
                "Issue Date Range",
                min_value=min_dt,
                max_value=max_dt,
                key=f"_ui_date_{page_key}",
            )
            if isinstance(dr_val, (tuple, list)) and len(dr_val) == 2:
                st.session_state["flt_date_range"] = (dr_val[0], dr_val[1])
        with c2:
            st.session_state["flt_grades"] = st.multiselect(
                "Loan Grade",
                options=list(VALID_LOAN_GRADES),
                placeholder="All Grades (A–G)",
                key=f"_ui_grade_{page_key}",
            )
        with c3:
            st.session_state["flt_risk_categories"] = st.multiselect(
                "Risk Category",
                options=list(RISK_CATEGORY_ORDER),
                placeholder="All Risk Tiers",
                key=f"_ui_risk_{page_key}",
            )
        with c4:
            st.markdown("<div style='height:27px'></div>", unsafe_allow_html=True)
            st.button(
                "Reset Filters",
                key=f"_btn_reset_{page_key}",
                on_click=reset_all_filters,
                use_container_width=True,
            )
        with c5:
            st.markdown("<div style='height:27px'></div>", unsafe_allow_html=True)
            current_filtered = apply_global_filters(df) if filtered_df is None else filtered_df
            st.download_button(
                "Export Filtered CSV",
                data=current_filtered.drop(columns=["loan_issue_date_dt"], errors="ignore").to_csv(index=False).encode("utf-8"),
                file_name="loan_intelligence_filtered.csv",
                mime="text/csv",
                key=f"_btn_export_{page_key}",
                use_container_width=True,
            )

        with st.expander("More Filters (Purpose, Status, Income Band, Employment, Credit Score, Loan Amount)", expanded=False):
            f1, f2, f3, f4 = st.columns(4, gap="small")
            with f1:
                st.session_state["flt_purposes"] = st.multiselect(
                    "Loan Purpose",
                    options=list(VALID_LOAN_PURPOSES),
                    placeholder="All Purposes",
                    key=f"_ui_purp_{page_key}",
                )
            with f2:
                st.session_state["flt_statuses"] = st.multiselect(
                    "Loan Status",
                    options=list(ALL_VALID_LOAN_STATUSES),
                    placeholder="All Statuses",
                    key=f"_ui_status_{page_key}",
                )
            with f3:
                st.session_state["flt_income_bands"] = st.multiselect(
                    "Income Band",
                    options=list(INCOME_BAND_ORDER),
                    placeholder="All Income Bands",
                    key=f"_ui_inc_{page_key}",
                )
            with f4:
                st.session_state["flt_employment"] = st.multiselect(
                    "Employment Type",
                    options=list(VALID_EMPLOYMENT_TYPES),
                    placeholder="All Employment",
                    key=f"_ui_emp_{page_key}",
                )

            s1, s2 = st.columns(2, gap="medium")
            with s1:
                st.session_state["flt_credit_range"] = st.slider(
                    "Credit Score Range",
                    min_value=min_cs,
                    max_value=max_cs,
                    key=f"_ui_cs_{page_key}",
                )
            with s2:
                st.session_state["flt_amount_range"] = st.slider(
                    "Loan Amount Range (USD)",
                    min_value=float(min_amt),
                    max_value=float(max_amt),
                    step=500.0,
                    key=f"_ui_amt_{page_key}",
                )

    return apply_global_filters(df)
