"""Build multi-sheet, formula-driven Excel analytics dashboard with OpenPyXL."""

from __future__ import annotations

from pathlib import Path

import openpyxl
from openpyxl.chart import BarChart, LineChart, Reference
from openpyxl.formatting.rule import ColorScaleRule
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter
import pandas as pd

from src.config import (
    DATA_QUALITY_LOG_CSV,
    EXCEL_DASHBOARD_PATH,
    INCOME_BAND_ORDER,
    PALETTE,
    PROCESSED_LOANS_CSV,
    RAW_SYNTHETIC_CSV,
    RISK_CATEGORY_ORDER,
    VALID_LOAN_GRADES,
    VALID_LOAN_PURPOSES,
    ensure_directories,
)


def _col_letter(df: pd.DataFrame, col_name: str) -> str:
    idx = list(df.columns).index(col_name) + 1
    return get_column_letter(idx)


def _write_dataframe_sheet(
    ws: openpyxl.worksheet.worksheet.Worksheet,
    df: pd.DataFrame,
    header_fill: PatternFill,
    header_font: Font,
    body_font: Font,
    thin_border: Border,
    currency_cols: set[str] | None = None,
    pct_cols: set[str] | None = None,
) -> None:
    currency_cols = currency_cols or set()
    pct_cols = pct_cols or set()

    ws.append(list(df.columns))
    for c_idx in range(1, len(df.columns) + 1):
        cell = ws.cell(row=1, column=c_idx)
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        cell.border = thin_border

    for row in df.itertuples(index=False, name=None):
        ws.append(list(row))

    max_row = len(df) + 1
    for col_idx, col_name in enumerate(df.columns, start=1):
        col_let = get_column_letter(col_idx)
        max_len = max([len(str(col_name))] + [len(str(v)) for v in df[col_name].head(200).tolist()])
        ws.column_dimensions[col_let].width = min(max(max_len + 4, 12), 34)
        if col_name in currency_cols:
            for r in range(2, max_row + 1):
                ws.cell(row=r, column=col_idx).number_format = "$#,##0.00"
        elif col_name in pct_cols:
            for r in range(2, max_row + 1):
                ws.cell(row=r, column=col_idx).number_format = "0.00"

    ws.freeze_panes = "A2"
    ws.auto_filter.ref = f"A1:{get_column_letter(len(df.columns))}{max_row}"


def create_excel_dashboard(
    raw_path: Path = RAW_SYNTHETIC_CSV,
    processed_path: Path = PROCESSED_LOANS_CSV,
    dq_log_path: Path = DATA_QUALITY_LOG_CSV,
    output_path: Path = EXCEL_DASHBOARD_PATH,
) -> Path:
    """Create 6-sheet Excel workbook with dynamic Excel formulas, charts, and conditional formatting."""
    ensure_directories()
    raw_df = pd.read_csv(raw_path)
    clean_df = pd.read_csv(processed_path)
    dq_df = pd.read_csv(dq_log_path)

    wb = openpyxl.Workbook()
    ws_dash = wb.active
    ws_dash.title = "Dashboard"
    ws_kpi = wb.create_sheet("KPI Summary")
    ws_pivot = wb.create_sheet("Pivot Analysis")
    ws_dq = wb.create_sheet("Data Quality")
    ws_clean = wb.create_sheet("Cleaned Data")
    ws_raw = wb.create_sheet("Raw Data")

    # Shared styles matching design system
    navy_fill = PatternFill("solid", fgColor=PALETTE["primary_navy"].lstrip("#"))
    blue_fill = PatternFill("solid", fgColor=PALETTE["primary_blue"].lstrip("#"))
    teal_fill = PatternFill("solid", fgColor=PALETTE["accent_teal"].lstrip("#"))
    soft_fill = PatternFill("solid", fgColor="F8FAFC")
    card_fill = PatternFill("solid", fgColor="FFFFFF")

    title_font = Font(name="Calibri", size=16, bold=True, color="FFFFFF")
    subtitle_font = Font(name="Calibri", size=10, italic=True, color="E2E8F0")
    sec_font = Font(name="Calibri", size=12, bold=True, color=PALETTE["primary_navy"].lstrip("#"))
    hdr_font = Font(name="Calibri", size=10, bold=True, color="FFFFFF")
    body_font = Font(name="Calibri", size=10, color="0F172A")
    bold_font = Font(name="Calibri", size=10, bold=True, color="0F172A")
    kpi_val_font = Font(name="Calibri", size=16, bold=True, color=PALETTE["primary_navy"].lstrip("#"))
    kpi_lbl_font = Font(name="Calibri", size=9, bold=True, color=PALETTE["secondary_text"].lstrip("#"))

    thin_side = Side(style="thin", color="CBD5E1")
    med_navy = Side(style="medium", color="0F172A")
    border_all = Border(left=thin_side, right=thin_side, top=thin_side, bottom=thin_side)
    card_border = Border(left=thin_side, right=thin_side, top=med_navy, bottom=thin_side)

    # 1. Populate Raw Data, Cleaned Data, Data Quality
    _write_dataframe_sheet(
        ws_raw, raw_df, navy_fill, hdr_font, body_font, border_all,
        currency_cols={"annual_income", "loan_amount", "total_payment", "outstanding_balance"},
    )
    _write_dataframe_sheet(
        ws_clean, clean_df, navy_fill, hdr_font, body_font, border_all,
        currency_cols={"annual_income", "loan_amount", "total_payment", "outstanding_balance"},
        pct_cols={"interest_rate", "debt_to_income_ratio", "risk_score"},
    )
    _write_dataframe_sheet(ws_dq, dq_df, teal_fill, hdr_font, body_font, border_all)

    # Add Data Quality Summary Header above/beside DQ sheet note
    ws_dq.insert_rows(1, amount=4)
    ws_dq.merge_cells("A1:G1")
    ws_dq["A1"] = "LOAN INTELLIGENCE — DATA QUALITY AUDIT LOG"
    ws_dq["A1"].fill = navy_fill
    ws_dq["A1"].font = title_font
    ws_dq["A1"].alignment = Alignment(horizontal="left", vertical="center", indent=1)
    ws_dq.row_dimensions[1].height = 28

    ws_dq["A2"] = "Raw Rows:"
    ws_dq["B2"] = f"=COUNTA('Raw Data'!A2:A{len(raw_df)+1})"
    ws_dq["C2"] = "Clean Rows:"
    ws_dq["D2"] = f"=COUNTA('Cleaned Data'!A2:A{len(clean_df)+1})"
    ws_dq["E2"] = "Rejected Rows:"
    ws_dq["F2"] = "=B2-D2"
    for c in ("A2", "C2", "E2"):
        ws_dq[c].font = bold_font
    for c in ("B2", "D2", "F2"):
        ws_dq[c].font = bold_font
        ws_dq[c].number_format = "#,##0"
    ws_dq.freeze_panes = "A6"
    ws_dq.auto_filter.ref = f"A5:G{5 + len(dq_df)}"

    # Resolve exact column letters in 'Cleaned Data'
    n_clean = len(clean_df)
    r_start, r_end = 2, n_clean + 1
    c_loan = _col_letter(clean_df, "loan_id")
    c_cust = _col_letter(clean_df, "customer_id")
    c_cs = _col_letter(clean_df, "credit_score")
    c_amt = _col_letter(clean_df, "loan_amount")
    c_rate = _col_letter(clean_df, "interest_rate")
    c_purp = _col_letter(clean_df, "loan_purpose")
    c_grade = _col_letter(clean_df, "loan_grade")
    c_bal = _col_letter(clean_df, "outstanding_balance")
    c_def = _col_letter(clean_df, "default_flag")
    c_inc_band = _col_letter(clean_df, "income_band")
    c_elig = _col_letter(clean_df, "is_eligible")
    c_ym = _col_letter(clean_df, "issue_year_month")
    c_risk = _col_letter(clean_df, "risk_category")

    def rng(col_let: str) -> str:
        return f"'Cleaned Data'!${col_let}${r_start}:${col_let}${r_end}"

    # 2. Populate KPI Summary Sheet (100% Formula Driven)
    ws_kpi.merge_cells("A1:D1")
    ws_kpi["A1"] = "LOAN INTELLIGENCE — PORTFOLIO KPI SUMMARY (FORMULA-LINKED)"
    ws_kpi["A1"].fill = navy_fill
    ws_kpi["A1"].font = title_font
    ws_kpi["A1"].alignment = Alignment(horizontal="left", vertical="center", indent=1)
    ws_kpi.row_dimensions[1].height = 30

    kpi_headers = ["Metric", "Formula Value", "Format / Unit", "Definition & Business Meaning"]
    for idx, h in enumerate(kpi_headers, start=1):
        cell = ws_kpi.cell(row=3, column=idx, value=h)
        cell.fill = blue_fill
        cell.font = hdr_font
        cell.border = border_all
        cell.alignment = Alignment(horizontal="left", vertical="center")

    kpi_rows = [
        ("Total Loans", f"=COUNTA({rng(c_loan)})", "#,##0", "Total validated clean loans in analytical portfolio"),
        ("Eligible Loans", f"=COUNTIF({rng(c_elig)}, 1)", "#,##0", "Matured loans (Fully Paid, Charged Off, Default) used as Default Rate denominator"),
        ("Defaulted Loans", f"=COUNTIFS({rng(c_elig)}, 1, {rng(c_def)}, 1)", "#,##0", "Eligible loans with Charged Off or Default outcome"),
        ("Default Rate (%)", "=IFERROR((B5/B4)*100, 0)", "0.00", "Defaulted Eligible Loans / Eligible Loans * 100"),
        ("Total Loan Amount", f"=SUM({rng(c_amt)})", "$#,##0.00", "Total principal disbursed across portfolio"),
        ("Average Loan Amount", f"=AVERAGE({rng(c_amt)})", "$#,##0.00", "Mean loan principal across validated loans"),
        ("Average Credit Score", f"=AVERAGE({rng(c_cs)})", "0.0", "Mean borrower bureau credit score at origination"),
        ("Outstanding Balance", f"=SUM({rng(c_bal)})", "$#,##0.00", "Remaining unpaid principal balance across portfolio"),
        ("Average Interest Rate (%)", f"=AVERAGE({rng(c_rate)})", "0.00", "Mean annual contractual interest rate"),
        ("High-Risk Loans (High + Critical)", f'=COUNTIF({rng(c_risk)}, "High Risk")+COUNTIF({rng(c_risk)}, "Critical Risk")', "#,##0", "Loans flagged in High Risk or Critical Risk tiers"),
    ]

    for offset, (m_name, formula, num_fmt, desc) in enumerate(kpi_rows, start=4):
        ws_kpi.cell(row=offset, column=1, value=m_name).font = bold_font
        val_cell = ws_kpi.cell(row=offset, column=2, value=formula)
        val_cell.font = bold_font
        val_cell.number_format = num_fmt
        ws_kpi.cell(row=offset, column=3, value="Currency (USD)" if "$" in num_fmt else ("Percent (%)" if m_name.endswith("(%)") else "Count / Score")).font = body_font
        ws_kpi.cell(row=offset, column=4, value=desc).font = body_font
        for c_i in range(1, 5):
            cell = ws_kpi.cell(row=offset, column=c_i)
            cell.border = border_all
            if offset % 2 == 0:
                cell.fill = soft_fill

    ws_kpi.column_dimensions["A"].width = 34
    ws_kpi.column_dimensions["B"].width = 22
    ws_kpi.column_dimensions["C"].width = 18
    ws_kpi.column_dimensions["D"].width = 64
    ws_kpi.freeze_panes = "A4"

    # 3. Populate Pivot Analysis Sheet (Dynamic Formula Tables + Pivot/Slicer Setup Instructions)
    ws_pivot.merge_cells("A1:H1")
    ws_pivot["A1"] = "LOAN INTELLIGENCE — SEGMENTED SUMMARY TABLES & PIVOT GUIDE"
    ws_pivot["A1"].fill = navy_fill
    ws_pivot["A1"].font = title_font
    ws_pivot["A1"].alignment = Alignment(horizontal="left", vertical="center", indent=1)
    ws_pivot.row_dimensions[1].height = 30

    ws_pivot["A2"] = "Note: All numeric tables below use live Excel COUNTIFS / SUMIFS / AVERAGEIF formulas linked to 'Cleaned Data'. Native PivotTable + Slicer creation instructions are provided on rows 68–78."
    ws_pivot["A2"].font = Font(name="Calibri", size=9.5, italic=True, color="475569")

    def build_formula_table(
        start_row: int,
        section_title: str,
        dim_label: str,
        categories: list[str],
        clean_dim_col: str,
    ) -> tuple[int, int]:
        ws_pivot.cell(row=start_row, column=1, value=section_title).font = sec_font
        hdr_row = start_row + 1
        headers = [dim_label, "Total Loans", "Eligible Loans", "Defaulted Loans", "Default Rate (%)", "Total Loan Amount", "Outstanding Balance", "Avg Interest Rate (%)"]
        for c_i, h in enumerate(headers, start=1):
            cell = ws_pivot.cell(row=hdr_row, column=c_i, value=h)
            cell.fill = teal_fill
            cell.font = hdr_font
            cell.border = border_all
            cell.alignment = Alignment(horizontal="center", vertical="center")

        first_data = hdr_row + 1
        for idx, cat in enumerate(categories):
            r = first_data + idx
            ws_pivot.cell(row=r, column=1, value=cat).font = bold_font
            ws_pivot.cell(row=r, column=2, value=f"=COUNTIF({rng(clean_dim_col)}, A{r})").number_format = "#,##0"
            ws_pivot.cell(row=r, column=3, value=f"=COUNTIFS({rng(clean_dim_col)}, A{r}, {rng(c_elig)}, 1)").number_format = "#,##0"
            ws_pivot.cell(row=r, column=4, value=f"=COUNTIFS({rng(clean_dim_col)}, A{r}, {rng(c_elig)}, 1, {rng(c_def)}, 1)").number_format = "#,##0"
            ws_pivot.cell(row=r, column=5, value=f"=IFERROR((D{r}/C{r})*100, 0)").number_format = "0.00"
            ws_pivot.cell(row=r, column=6, value=f"=SUMIF({rng(clean_dim_col)}, A{r}, {rng(c_amt)})").number_format = "$#,##0.00"
            ws_pivot.cell(row=r, column=7, value=f"=SUMIF({rng(clean_dim_col)}, A{r}, {rng(c_bal)})").number_format = "$#,##0.00"
            ws_pivot.cell(row=r, column=8, value=f"=IFERROR(AVERAGEIF({rng(clean_dim_col)}, A{r}, {rng(c_rate)}), 0)").number_format = "0.00"
            for c_i in range(1, 9):
                cell = ws_pivot.cell(row=r, column=c_i)
                cell.border = border_all
                if c_i > 1:
                    cell.font = body_font
                if r % 2 == 0:
                    cell.fill = soft_fill

        last_data = first_data + len(categories) - 1
        ws_pivot.conditional_formatting.add(
            f"E{first_data}:E{last_data}",
            ColorScaleRule(start_type="min", start_color="16A34A", mid_type="percentile", mid_value=50, mid_color="F59E0B", end_type="max", end_color="DC2626"),
        )
        return first_data, last_data

    g_s, g_e = build_formula_table(4, "1. Default Rate by Loan Grade", "Loan Grade", list(VALID_LOAN_GRADES), c_grade)
    i_s, i_e = build_formula_table(14, "2. Default Rate by Income Band", "Income Band", list(INCOME_BAND_ORDER), c_inc_band)
    p_s, p_e = build_formula_table(21, "3. Default Rate by Loan Purpose", "Loan Purpose", list(VALID_LOAN_PURPOSES), c_purp)
    r_s, r_e = build_formula_table(31, "4. Risk Category Distribution", "Risk Category", list(RISK_CATEGORY_ORDER), c_risk)

    months_sorted = sorted(clean_df["issue_year_month"].unique().tolist())
    m_s, m_e = build_formula_table(38, "5. Monthly Default Trends (2023–2025)", "Year-Month", months_sorted, c_ym)

    # Native PivotTable & Slicer Instructions block below monthly table
    guide_start = m_e + 3
    ws_pivot.cell(row=guide_start, column=1, value="How to Add Native Interactive Excel PivotTables, Power Query & Slicers").font = sec_font
    instructions = [
        "1. Power Query Refresh: Data -> Get Data -> From File -> From Text/CSV -> select data/processed/loans_analytics_ready.csv -> Load to Data Model.",
        "2. Create Native PivotTable: Click any cell inside 'Cleaned Data' -> Insert -> PivotTable -> New Worksheet.",
        "3. Drag 'loan_grade' (or 'income_band' / 'loan_purpose') to Rows, 'loan_id' (Count) to Values, and insert a Calculated Field for Default Rate.",
        "4. Insert Slicers: PivotTable Analyze -> Insert Slicer -> check 'loan_grade', 'income_band', 'loan_purpose', 'risk_category'.",
        "5. Connect Slicers to Multiple PivotTables: Right-click each Slicer -> Report Connections -> select all PivotTables.",
    ]
    for off, txt in enumerate(instructions, start=1):
        ws_pivot.cell(row=guide_start + off, column=1, value=txt).font = body_font

    pivot_widths = [28, 15, 16, 17, 17, 22, 22, 22]
    for idx, w in enumerate(pivot_widths, start=1):
        ws_pivot.column_dimensions[get_column_letter(idx)].width = w
    ws_pivot.freeze_panes = "A4"

    # 4. Build Executive Dashboard Sheet (KPI Cards + Charts Linked to KPI Summary & Pivot Analysis)
    ws_dash.views.sheetView[0].showGridLines = True
    ws_dash.merge_cells("B2:M2")
    ws_dash["B2"] = "LOAN INTELLIGENCE — CREDIT RISK & PORTFOLIO ANALYTICS DASHBOARD"
    ws_dash["B2"].fill = navy_fill
    ws_dash["B2"].font = title_font
    ws_dash["B2"].alignment = Alignment(horizontal="left", vertical="center", indent=1)
    ws_dash.row_dimensions[2].height = 34

    ws_dash.merge_cells("B3:M3")
    ws_dash["B3"] = "Project No. 6 | Submitted by Lakshy Aggarwal (Roll No: 2500320100663, CSE-22) | All values dynamically calculated from 'Cleaned Data'"
    ws_dash["B3"].fill = PatternFill("solid", fgColor=PALETTE["secondary_navy"].lstrip("#"))
    ws_dash["B3"].font = subtitle_font
    ws_dash["B3"].alignment = Alignment(horizontal="left", vertical="center", indent=1)
    ws_dash.row_dimensions[3].height = 22

    # 6 KPI Cards on Row 5-7 across columns B..M (2 columns per card)
    dash_cards = [
        ("B", "C", "TOTAL LOANS", "='KPI Summary'!B4", "#,##0"),
        ("D", "E", "ELIGIBLE LOANS", "='KPI Summary'!B5", "#,##0"),
        ("F", "G", "DEFAULTED LOANS", "='KPI Summary'!B6", "#,##0"),
        ("H", "I", "DEFAULT RATE (%)", "='KPI Summary'!B7", "0.00\"%\""),
        ("J", "K", "TOTAL PRINCIPAL", "='KPI Summary'!B8", "$#,##0"),
        ("L", "M", "HIGH-RISK LOANS", "='KPI Summary'!B13", "#,##0"),
    ]
    ws_dash.row_dimensions[5].height = 20
    ws_dash.row_dimensions[6].height = 30
    for c1, c2, lbl, fml, fmt in dash_cards:
        ws_dash.merge_cells(f"{c1}5:{c2}5")
        ws_dash.merge_cells(f"{c1}6:{c2}6")
        lbl_cell = ws_dash[f"{c1}5"]
        lbl_cell.value = lbl
        lbl_cell.font = kpi_lbl_font
        lbl_cell.fill = soft_fill
        lbl_cell.alignment = Alignment(horizontal="center", vertical="center")
        lbl_cell.border = Border(left=thin_side, right=thin_side, top=med_navy)

        val_cell = ws_dash[f"{c1}6"]
        val_cell.value = fml
        val_cell.font = kpi_val_font
        val_cell.fill = card_fill
        val_cell.number_format = fmt
        val_cell.alignment = Alignment(horizontal="center", vertical="center")
        val_cell.border = Border(left=thin_side, right=thin_side, bottom=thin_side)

        # Ensure merged sibling borders render cleanly
        ws_dash[f"{c2}5"].border = Border(right=thin_side, top=med_navy)
        ws_dash[f"{c2}6"].border = Border(right=thin_side, bottom=thin_side)

    # Chart 1: Default Rate by Loan Grade
    ch_grade = BarChart()
    ch_grade.type = "col"
    ch_grade.title = "Default Rate (%) by Loan Grade"
    ch_grade.y_axis.title = "Default Rate (%)"
    ch_grade.x_axis.title = "Loan Grade"
    ch_grade.style = 10
    ch_grade.legend = None
    data_ref = Reference(ws_pivot, min_col=5, min_row=g_s - 1, max_row=g_e)
    cats_ref = Reference(ws_pivot, min_col=1, min_row=g_s, max_row=g_e)
    ch_grade.add_data(data_ref, titles_from_data=True)
    ch_grade.set_categories(cats_ref)
    ch_grade.series[0].graphicalProperties.solidFill = PALETTE["primary_blue"].lstrip("#")
    ch_grade.width = 16
    ch_grade.height = 9.5
    ws_dash.add_chart(ch_grade, "B8")

    # Chart 2: Default Rate by Income Band
    ch_inc = BarChart()
    ch_inc.type = "col"
    ch_inc.title = "Default Rate (%) by Annual Income Band"
    ch_inc.y_axis.title = "Default Rate (%)"
    ch_inc.style = 10
    ch_inc.legend = None
    ch_inc.add_data(Reference(ws_pivot, min_col=5, min_row=i_s - 1, max_row=i_e), titles_from_data=True)
    ch_inc.set_categories(Reference(ws_pivot, min_col=1, min_row=i_s, max_row=i_e))
    ch_inc.series[0].graphicalProperties.solidFill = PALETTE["accent_teal"].lstrip("#")
    ch_inc.width = 16
    ch_inc.height = 9.5
    ws_dash.add_chart(ch_inc, "H8")

    # Chart 3: Default Rate by Loan Purpose (Horizontal Bar)
    ch_purp = BarChart()
    ch_purp.type = "bar"
    ch_purp.title = "Default Rate (%) by Loan Purpose"
    ch_purp.x_axis.title = "Default Rate (%)"
    ch_purp.style = 10
    ch_purp.legend = None
    ch_purp.add_data(Reference(ws_pivot, min_col=5, min_row=p_s - 1, max_row=p_e), titles_from_data=True)
    ch_purp.set_categories(Reference(ws_pivot, min_col=1, min_row=p_s, max_row=p_e))
    ch_purp.series[0].graphicalProperties.solidFill = PALETTE["warning"].lstrip("#")
    ch_purp.width = 16
    ch_purp.height = 9.5
    ws_dash.add_chart(ch_purp, "B27")

    # Chart 4: Monthly Default Rate Trend (Line)
    ch_month = LineChart()
    ch_month.title = "Monthly Eligible Default Rate Trend (%)"
    ch_month.y_axis.title = "Default Rate (%)"
    ch_month.x_axis.title = "Month (YYYY-MM)"
    ch_month.style = 10
    ch_month.legend = None
    ch_month.add_data(Reference(ws_pivot, min_col=5, min_row=m_s - 1, max_row=m_e), titles_from_data=True)
    ch_month.set_categories(Reference(ws_pivot, min_col=1, min_row=m_s, max_row=m_e))
    ch_month.series[0].graphicalProperties.line.solidFill = PALETTE["danger"].lstrip("#")
    ch_month.series[0].graphicalProperties.line.width = 28000
    ch_month.width = 16
    ch_month.height = 9.5
    ws_dash.add_chart(ch_month, "H27")

    # Chart 5: Risk Category Distribution on Pivot Analysis sheet
    ch_risk = BarChart()
    ch_risk.type = "col"
    ch_risk.title = "Loan Volume by Prospective Risk Category"
    ch_risk.y_axis.title = "Total Loans"
    ch_risk.style = 10
    ch_risk.legend = None
    ch_risk.add_data(Reference(ws_pivot, min_col=2, min_row=r_s - 1, max_row=r_e), titles_from_data=True)
    ch_risk.set_categories(Reference(ws_pivot, min_col=1, min_row=r_s, max_row=r_e))
    ch_risk.series[0].graphicalProperties.solidFill = PALETTE["primary_navy"].lstrip("#")
    ch_risk.width = 16
    ch_risk.height = 9
    ws_pivot.add_chart(ch_risk, "J4")

    for col_let in ["A", "B", "C", "D", "E", "F", "G", "H", "I", "J", "K", "L", "M"]:
        ws_dash.column_dimensions[col_let].width = 14 if col_let != "A" else 3

    wb.save(output_path)
    return output_path


if __name__ == "__main__":
    out = create_excel_dashboard()
    print(f"Excel dashboard created: {out}")
