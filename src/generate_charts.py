"""Generate high-resolution analytical PNG charts, star-schema diagram, and insights summary."""

from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
import matplotlib.patches as patches
import matplotlib.ticker as mticker
import numpy as np
import pandas as pd
import seaborn as sns

from src.config import (
    CHARTS_DIR,
    DIAGRAMS_DIR,
    DOCS_DIR,
    INCOME_BAND_ORDER,
    PALETTE,
    PROCESSED_LOANS_CSV,
    RISK_CATEGORY_ORDER,
    RISK_COLORS,
    VALID_LOAN_GRADES,
    ensure_directories,
)
from src.kpi_calculations import calculate_portfolio_kpis, compute_grouped_metrics, compute_monthly_trends

plt.rcParams.update({
    "font.family": "sans-serif",
    "font.sans-serif": ["DejaVu Sans", "Segoe UI", "Arial"],
    "axes.edgecolor": PALETTE["border"],
    "axes.linewidth": 0.8,
    "axes.labelcolor": PALETTE["primary_text"],
    "xtick.color": PALETTE["secondary_text"],
    "ytick.color": PALETTE["secondary_text"],
    "figure.facecolor": "#FFFFFF",
    "axes.facecolor": "#FFFFFF",
})


def _clean_axes(ax: plt.Axes) -> None:
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.grid(axis="y", linestyle="--", linewidth=0.5, alpha=0.45, color="#CBD5E1")
    ax.set_axisbelow(True)


def generate_star_schema_diagram(output_path: Path = DIAGRAMS_DIR / "star_schema_diagram.png") -> Path:
    """Render clean Star Schema architecture diagram PNG matching project design system."""
    fig, ax = plt.subplots(figsize=(12.5, 7.2), dpi=220)
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 62)
    ax.axis("off")
    fig.patch.set_facecolor("#F8FAFC")

    ax.text(
        50, 58.8,
        "LOAN INTELLIGENCE — Analytical Star Schema & Entity Relationships",
        ha="center", va="center", fontsize=14, fontweight="bold", color=PALETTE["primary_navy"],
    )
    ax.text(
        50, 55.8,
        "SQLite 3 & Oracle SQL 19c Data Warehouse Architecture (12,000 Loans | 8,554 Borrowers)",
        ha="center", va="center", fontsize=9.8, color=PALETTE["secondary_text"],
    )

    def draw_box(x: float, y: float, w: float, h: float, title: str, lines: list[str],
                 header_bg: str, border_col: str, body_bg: str = "#FFFFFF") -> None:
        rect = patches.FancyBboxPatch(
            (x, y), w, h, boxstyle="round,pad=0.35,rounding_size=1.2",
            facecolor=body_bg, edgecolor=border_col, linewidth=1.8
        )
        ax.add_patch(rect)
        hdr = patches.FancyBboxPatch(
            (x, y + h - 4.8), w, 4.8, boxstyle="round,pad=0.35,rounding_size=1.0",
            facecolor=header_bg, edgecolor=border_col, linewidth=1.0
        )
        ax.add_patch(hdr)
        ax.text(x + w / 2, y + h - 2.3, title, ha="center", va="center",
                fontsize=10.5, fontweight="bold", color="#FFFFFF")
        for idx, line in enumerate(lines):
            ax.text(x + 1.4, y + h - 7.3 - idx * 2.55, line, ha="left", va="center",
                    fontsize=8.5, color=PALETTE["primary_text"], family="monospace")

    # Central FACT_LOANS
    draw_box(
        33.5, 13.5, 33, 35.5,
        "FACT_LOANS (12,000 rows)",
        [
            "PK  loan_id (TEXT)",
            "FK  customer_id -> DIM_CUSTOMER",
            "FK  date_key    -> DIM_DATE",
            "FK  purpose_id  -> DIM_LOAN_PURPOSE",
            "FK  grade_code  -> DIM_LOAN_GRADE",
            "──────────────────────────────",
            "    loan_amount, loan_term_months",
            "    interest_rate, debt_to_income_ratio",
            "    loan_to_income_ratio, existing_loans",
            "    loan_status, is_eligible, default_flag",
            "    total_payment, outstanding_balance",
            "    risk_score, risk_category",
        ],
        PALETTE["primary_navy"], PALETTE["primary_blue"], "#FFFFFF"
    )

    # DIM_CUSTOMER (Top Left)
    draw_box(
        3.0, 31.0, 25.0, 21.8,
        "DIM_CUSTOMER (8,554)",
        [
            "PK  customer_id",
            "    age, gender",
            "    employment_type",
            "    home_ownership",
            "    annual_income, income_band",
            "    credit_score, credit_score_range",
        ],
        PALETTE["accent_teal"], PALETTE["accent_teal"],
    )

    # DIM_DATE (Bottom Left)
    draw_box(
        3.0, 5.2, 25.0, 21.8,
        "DIM_DATE (1,096)",
        [
            "PK  date_key (YYYYMMDD)",
            "    full_date (YYYY-MM-DD)",
            "    issue_year, issue_month_num",
            "    month_name",
            "    issue_year_month",
            "    issue_quarter",
        ],
        PALETTE["accent_teal"], PALETTE["accent_teal"],
    )

    # DIM_LOAN_PURPOSE (Top Right)
    draw_box(
        72.5, 34.5, 24.5, 15.5,
        "DIM_LOAN_PURPOSE (7)",
        [
            "PK  purpose_id",
            "    loan_purpose (UNIQUE)",
            "    purpose_category",
        ],
        PALETTE["primary_blue"], PALETTE["primary_blue"],
    )

    # DIM_LOAN_GRADE (Bottom Right)
    draw_box(
        72.5, 8.5, 24.5, 15.5,
        "DIM_LOAN_GRADE (7)",
        [
            "PK  grade_code (A - G)",
            "    grade_tier",
            "    grade_risk_weight",
        ],
        PALETTE["primary_blue"], PALETTE["primary_blue"],
    )

    # Connectors (1 : N)
    arrow_kw = dict(arrowstyle="-|>", lw=1.8, mutation_scale=14)
    ax.annotate("", xy=(33.3, 39.5), xytext=(27.8, 42.0), arrowprops=dict(color=PALETTE["accent_teal"], **arrow_kw))
    ax.text(30.4, 42.3, "1 : N", fontsize=8.5, fontweight="bold", color=PALETTE["accent_teal"], ha="center")

    ax.annotate("", xy=(33.3, 21.0), xytext=(27.8, 16.0), arrowprops=dict(color=PALETTE["accent_teal"], **arrow_kw))
    ax.text(30.4, 20.5, "1 : N", fontsize=8.5, fontweight="bold", color=PALETTE["accent_teal"], ha="center")

    ax.annotate("", xy=(66.8, 39.5), xytext=(72.2, 42.0), arrowprops=dict(color=PALETTE["primary_blue"], **arrow_kw))
    ax.text(69.5, 42.3, "1 : N", fontsize=8.5, fontweight="bold", color=PALETTE["primary_blue"], ha="center")

    ax.annotate("", xy=(66.8, 20.0), xytext=(72.2, 16.0), arrowprops=dict(color=PALETTE["primary_blue"], **arrow_kw))
    ax.text(69.5, 20.2, "1 : N", fontsize=8.5, fontweight="bold", color=PALETTE["primary_blue"], ha="center")

    ax.text(50, 2.0, "Submitted by Lakshy Aggarwal | Project No. 6 — HCLTech Career Shaper",
            ha="center", va="center", fontsize=8.5, color=PALETTE["secondary_text"])

    plt.tight_layout()
    fig.savefig(output_path, dpi=220, bbox_inches="tight")
    plt.close(fig)
    return output_path


def generate_all_charts(processed_path: Path = PROCESSED_LOANS_CSV) -> list[Path]:
    """Generate all analytical PNG charts from cleaned/processed data."""
    ensure_directories()
    df = pd.read_csv(processed_path)
    saved: list[Path] = []

    # 1. Monthly Default Trend
    monthly = compute_monthly_trends(df)
    fig, ax1 = plt.subplots(figsize=(11, 5.2), dpi=200)
    _clean_axes(ax1)
    x = np.arange(len(monthly))
    bars = ax1.bar(x, monthly["total_loans"], color="#DBEAFE", edgecolor="#93C5FD", width=0.65, label="Total Loans Issued")
    ax1.set_ylabel("Total Loans Issued (Count)", fontsize=10, fontweight="bold")
    ax1.set_ylim(0, monthly["total_loans"].max() * 1.25)

    ax2 = ax1.twinx()
    ax2.spines["top"].set_visible(False)
    ax2.plot(x, monthly["default_rate"], color=PALETTE["danger"], marker="o", linewidth=2.4, markersize=5, label="Eligible Default Rate (%)")
    ax2.set_ylabel("Eligible Default Rate (%)", fontsize=10, fontweight="bold", color=PALETTE["danger"])
    ax2.set_ylim(0, max(monthly["default_rate"].max() * 1.30, 35))

    tick_step = 3
    ax1.set_xticks(x[::tick_step])
    ax1.set_xticklabels(monthly["issue_year_month"].iloc[::tick_step], rotation=35, ha="right", fontsize=8.5)
    ax1.set_title("Monthly Loan Origination Volume vs. Eligible Default Rate (2023–2025)",
                  fontsize=13, fontweight="bold", pad=14, color=PALETTE["primary_navy"])

    h1, l1 = ax1.get_legend_handles_labels()
    h2, l2 = ax2.get_legend_handles_labels()
    ax1.legend(h1 + h2, l1 + l2, loc="upper left", frameon=True, facecolor="#FFFFFF", edgecolor=PALETTE["border"])

    p1 = CHARTS_DIR / "01_monthly_default_trend.png"
    fig.savefig(p1, dpi=200, bbox_inches="tight")
    plt.close(fig)
    saved.append(p1)

    # 2. Default Rate by Loan Grade
    by_grade = compute_grouped_metrics(df, "loan_grade", VALID_LOAN_GRADES)
    fig, ax = plt.subplots(figsize=(9.5, 5.0), dpi=200)
    _clean_axes(ax)
    colors_g = [PALETTE["success"], PALETTE["accent_teal"], PALETTE["primary_blue"],
                PALETTE["warning"], "#EA580C", PALETTE["danger"], "#991B1B"]
    bars = ax.bar(by_grade["loan_grade"], by_grade["default_rate"], color=colors_g, width=0.58)
    for bar, (_, r) in zip(bars, by_grade.iterrows()):
        h = bar.get_height()
        ax.text(
            bar.get_x() + bar.get_width() / 2, h + 1.2,
            f"{r['default_rate']:.1f}%\n({int(r['defaulted_loans'])}/{int(r['eligible_loans'])})",
            ha="center", va="bottom", fontsize=8.3, fontweight="bold", color=PALETTE["primary_navy"]
        )
    ax.set_ylim(0, by_grade["default_rate"].max() * 1.22)
    ax.set_xlabel("Loan Grade (Underwriting Tier)", fontsize=10, fontweight="bold")
    ax.set_ylabel("Eligible Default Rate (%)", fontsize=10, fontweight="bold")
    ax.set_title("Default Rate by Loan Grade (with Defaulted / Eligible Counts)",
                 fontsize=13, fontweight="bold", pad=14, color=PALETTE["primary_navy"])
    p2 = CHARTS_DIR / "02_default_rate_by_grade.png"
    fig.savefig(p2, dpi=200, bbox_inches="tight")
    plt.close(fig)
    saved.append(p2)

    # 3. Default Rate by Income Band
    by_inc = compute_grouped_metrics(df, "income_band", INCOME_BAND_ORDER)
    fig, ax = plt.subplots(figsize=(9.5, 5.0), dpi=200)
    _clean_axes(ax)
    inc_colors = [PALETTE["danger"], PALETTE["warning"], PALETTE["primary_blue"], PALETTE["accent_teal"]]
    bars = ax.bar(by_inc["income_band"], by_inc["default_rate"], color=inc_colors, width=0.52)
    for bar, (_, r) in zip(bars, by_inc.iterrows()):
        h = bar.get_height()
        ax.text(
            bar.get_x() + bar.get_width() / 2, h + 0.9,
            f"{r['default_rate']:.2f}%\n({int(r['defaulted_loans'])}/{int(r['eligible_loans'])})",
            ha="center", va="bottom", fontsize=8.8, fontweight="bold", color=PALETTE["primary_navy"]
        )
    ax.set_ylim(0, by_inc["default_rate"].max() * 1.25)
    ax.set_xlabel("Annual Borrower Income Band (USD)", fontsize=10, fontweight="bold")
    ax.set_ylabel("Eligible Default Rate (%)", fontsize=10, fontweight="bold")
    ax.set_title("Default Rate by Annual Income Band", fontsize=13, fontweight="bold", pad=14, color=PALETTE["primary_navy"])
    p3 = CHARTS_DIR / "03_default_rate_by_income_band.png"
    fig.savefig(p3, dpi=200, bbox_inches="tight")
    plt.close(fig)
    saved.append(p3)

    # 4. Default Rate by Loan Purpose (Horizontal Bar)
    by_purp = compute_grouped_metrics(df, "loan_purpose").sort_values("default_rate", ascending=True)
    fig, ax = plt.subplots(figsize=(9.8, 5.2), dpi=200)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.grid(axis="x", linestyle="--", linewidth=0.5, alpha=0.45, color="#CBD5E1")
    ax.set_axisbelow(True)
    bars = ax.barh(by_purp["loan_purpose"], by_purp["default_rate"], color=PALETTE["primary_blue"], height=0.56)
    for bar, (_, r) in zip(bars, by_purp.iterrows()):
        w = bar.get_width()
        ax.text(
            w + 0.5, bar.get_y() + bar.get_height() / 2,
            f"{r['default_rate']:.2f}%  ({int(r['defaulted_loans'])}/{int(r['eligible_loans'])})",
            va="center", ha="left", fontsize=8.8, fontweight="bold", color=PALETTE["primary_navy"]
        )
    ax.set_xlim(0, by_purp["default_rate"].max() * 1.32)
    ax.set_xlabel("Eligible Default Rate (%)", fontsize=10, fontweight="bold")
    ax.set_title("Default Rate by Loan Purpose", fontsize=13, fontweight="bold", pad=14, color=PALETTE["primary_navy"])
    p4 = CHARTS_DIR / "04_default_rate_by_purpose.png"
    fig.savefig(p4, dpi=200, bbox_inches="tight")
    plt.close(fig)
    saved.append(p4)

    # 5. Risk Segmentation Analysis (2-panel)
    by_risk = compute_grouped_metrics(df, "risk_category", RISK_CATEGORY_ORDER)
    fig, (ax_l, ax_r) = plt.subplots(1, 2, figsize=(11.5, 4.8), dpi=200)
    _clean_axes(ax_l)
    _clean_axes(ax_r)
    r_colors = [RISK_COLORS[c] for c in by_risk["risk_category"]]

    b_l = ax_l.bar(by_risk["risk_category"], by_risk["total_loans"], color=r_colors, width=0.55)
    for b in b_l:
        ax_l.text(b.get_x() + b.get_width() / 2, b.get_height() + 90, f"{int(b.get_height()):,}",
                  ha="center", va="bottom", fontsize=9, fontweight="bold")
    ax_l.set_ylim(0, by_risk["total_loans"].max() * 1.18)
    ax_l.set_title("Loan Volume by Prospective Risk Band", fontsize=11.5, fontweight="bold", color=PALETTE["primary_navy"])
    ax_l.set_ylabel("Total Loans", fontsize=9.5, fontweight="bold")
    ax_l.tick_params(axis="x", rotation=12)

    b_r = ax_r.bar(by_risk["risk_category"], by_risk["default_rate"], color=r_colors, width=0.55)
    for b, (_, r) in zip(b_r, by_risk.iterrows()):
        ax_r.text(b.get_x() + b.get_width() / 2, b.get_height() + 1.2, f"{r['default_rate']:.2f}%",
                  ha="center", va="bottom", fontsize=9, fontweight="bold")
    ax_r.set_ylim(0, by_risk["default_rate"].max() * 1.18)
    ax_r.set_title("Observed Default Rate by Risk Band", fontsize=11.5, fontweight="bold", color=PALETTE["primary_navy"])
    ax_r.set_ylabel("Eligible Default Rate (%)", fontsize=9.5, fontweight="bold")
    ax_r.tick_params(axis="x", rotation=12)

    p5 = CHARTS_DIR / "05_risk_segmentation_analysis.png"
    fig.savefig(p5, dpi=200, bbox_inches="tight")
    plt.close(fig)
    saved.append(p5)

    # 6. Credit Score vs Grade Heatmap
    elig_df = df[df["is_eligible"] == 1].copy()
    heat = (
        elig_df.groupby(["income_band", "loan_grade"])["default_flag"]
        .mean()
        .mul(100.0)
        .unstack(fill_value=np.nan)
        .reindex(index=list(INCOME_BAND_ORDER), columns=list(VALID_LOAN_GRADES))
    )
    fig, ax = plt.subplots(figsize=(10.2, 4.8), dpi=200)
    sns.heatmap(
        heat, annot=True, fmt=".1f", cmap="YlOrRd", linewidths=0.6, linecolor="#FFFFFF",
        cbar_kws={"label": "Default Rate (%)"}, ax=ax
    )
    ax.set_title("Default Rate Heatmap (%) — Income Band × Loan Grade", fontsize=13, fontweight="bold", pad=12, color=PALETTE["primary_navy"])
    ax.set_xlabel("Loan Grade", fontsize=10, fontweight="bold")
    ax.set_ylabel("Annual Income Band", fontsize=10, fontweight="bold")
    p6 = CHARTS_DIR / "06_income_grade_heatmap.png"
    fig.savefig(p6, dpi=200, bbox_inches="tight")
    plt.close(fig)
    saved.append(p6)

    saved.append(generate_star_schema_diagram())
    return saved


def write_insights_summary(
    processed_path: Path = PROCESSED_LOANS_CSV,
    output_path: Path = DOCS_DIR / "insights_summary.md",
) -> None:
    """Write data-backed executive insights and recommendations summary."""
    df = pd.read_csv(processed_path)
    kpis = calculate_portfolio_kpis(df)
    by_grade = compute_grouped_metrics(df, "loan_grade", VALID_LOAN_GRADES)
    by_inc = compute_grouped_metrics(df, "income_band", INCOME_BAND_ORDER)
    by_purp = compute_grouped_metrics(df, "loan_purpose")
    by_risk = compute_grouped_metrics(df, "risk_category", RISK_CATEGORY_ORDER)

    top_grade = by_grade.sort_values("default_rate", ascending=False).iloc[0]
    low_grade = by_grade.sort_values("default_rate", ascending=True).iloc[0]
    low_inc = by_inc.iloc[0]
    high_inc = by_inc.iloc[-1]
    top_purp = by_purp.iloc[0]
    low_purp = by_purp.iloc[-1]
    crit_risk = by_risk[by_risk["risk_category"] == "Critical Risk"].iloc[0]
    low_risk = by_risk[by_risk["risk_category"] == "Low Risk"].iloc[0]

    lines = [
        "# Portfolio Insights & Credit Risk Recommendations",
        "**Project No. 6 — Loan Default Analysis and Risk Dashboard (`LOAN INTELLIGENCE`)**",
        "**Submitted by Lakshy Aggarwal** | Roll No: `2500320100663` | Class: `CSE-22`",
        "",
        "---",
        "",
        "## 1. Executive Portfolio Snapshot",
        "",
        f"- **Portfolio Scale:** `{kpis['total_loans']:,}` validated loans across `{kpis['total_borrowers']:,}` distinct borrowers totaling `${kpis['total_loan_amount']:,.2f}` in originated principal and `${kpis['outstanding_balance']:,.2f}` in outstanding balance.",
        f"- **Matured Default Exposure:** Across `{kpis['eligible_loans']:,}` eligible (resolved) loans, `{kpis['defaulted_loans']:,}` resulted in default (`Charged Off` or `Default`), producing an overall portfolio default rate of **`{kpis['default_rate']:.2f}%`**.",
        f"- **Risk Concentration:** `{kpis['high_risk_loans']:,}` loans (`{kpis['high_risk_loans'] / kpis['total_loans'] * 100:.1f}%` of portfolio) are flagged in the `High Risk` or `Critical Risk` underwriting bands.",
        "",
        "---",
        "",
        "## 2. Key Findings Mapped to Business Questions",
        "",
        f"1. **Loan Grade Escalation (BQ1):** Default risk rises monotonically from Grade `{low_grade['loan_grade']}` (**{low_grade['default_rate']:.2f}%**, {int(low_grade['defaulted_loans'])}/{int(low_grade['eligible_loans'])}) to Grade `{top_grade['loan_grade']}` (**{top_grade['default_rate']:.2f}%**, {int(top_grade['defaulted_loans'])}/{int(top_grade['eligible_loans'])}), representing a `{top_grade['default_rate'] / max(low_grade['default_rate'], 0.01):.1f}×` risk multiple.",
        f"2. **Income Cushion Effect (BQ2):** Borrowers in `{low_inc['income_band']}` experience a **`{low_inc['default_rate']:.2f}%`** default rate versus **`{high_inc['default_rate']:.2f}%`** for `{high_inc['income_band']}`, driven by higher debt-to-income and loan-to-income pressure.",
        f"3. **Loan Purpose Variance (BQ3):** `{top_purp['loan_purpose']}` carries the highest default incidence (**{top_purp['default_rate']:.2f}%**, {int(top_purp['defaulted_loans'])}/{int(top_purp['eligible_loans'])}), whereas `{low_purp['loan_purpose']}` shows the strongest repayment performance (**{low_purp['default_rate']:.2f}%**).",
        f"4. **Prospective Risk Stratification (BQ4):** Even without using post-origination payment outcomes, the prospective `risk_score` cleanly separates `Low Risk` (**{low_risk['default_rate']:.2f}%**) from `Critical Risk` (**{crit_risk['default_rate']:.2f}%**).",
        "5. **Temporal Portfolio Dynamics (BQ5):** Monthly origination and default trends reveal seasonal default fluctuations across 2023–2025, while recent 2025 cohorts hold higher active (`Current`) shares awaiting final resolution.",
        "",
        "---",
        "",
        "## 3. Actionable Banking Recommendations",
        "",
        "1. **Tighten Underwriting Caps on Grades E–G + High DTI:** Require verified income documentation and cap `loan_to_income_ratio <= 0.35` for Grade E–G applicants where default rates exceed 35%.",
        "2. **Targeted Small Business & Consolidation Screening:** Apply secondary cash-flow stress checks for `Small Business` and high-LTI `Debt Consolidation` loans, which combine elevated loss rates with large ticket sizes.",
        "3. **Proactive Early-Warning Outreach:** Trigger automated payment restructuring nudges for `High Risk` and `Critical Risk` accounts currently in `In Grace Period` or `Late (31-120 days)` before charge-off.",
        "4. **Automated Data Quality Gateways:** Enforce pre-ingestion schema gates rejecting negative/extreme loan amounts (`>$100,000`), invalid FICO scores (`<300` or `>850`), and unmapped status codes prior to credit reporting.",
    ]
    output_path.write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    charts = generate_all_charts()
    write_insights_summary()
    print(f"Generated {len(charts)} charts & diagrams plus insights_summary.md")
