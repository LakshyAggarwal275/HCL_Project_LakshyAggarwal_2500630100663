"""End-to-end master pipeline runner for LOAN INTELLIGENCE (Project No. 6)."""

from __future__ import annotations

from src.config import ensure_directories
from src.create_excel_dashboard import create_excel_dashboard
from src.create_notebook import build_notebook
from src.data_cleaning import run_cleaning_pipeline
from src.data_generator import generate_synthetic_loans, prepare_public_german_credit_reference
from src.database import build_star_schema_database, export_all_sql_query_results
from src.export_powerbi_assets import export_powerbi_datasets
from src.feature_engineering import run_feature_engineering
from src.generate_charts import generate_all_charts, write_insights_summary
from src.generate_data_dictionary import generate_data_dictionary
from src.generate_reports import generate_all_pdf_reports
from src.kpi_calculations import build_and_save_kpis
from src.reconciliation import generate_reconciliation_report


def main() -> None:
    """Execute complete Project No. 6 data, BI, and reporting pipeline."""
    ensure_directories()
    print("[1/11] Preparing public reference & generating synthetic raw dataset...")
    prepare_public_german_credit_reference()
    raw_df = generate_synthetic_loans()
    print(f"       Raw rows: {len(raw_df):,}")

    print("[2/11] Running data cleaning pipeline & audit log...")
    clean_res = run_cleaning_pipeline()
    print(f"       Clean rows: {clean_res.summary['clean_rows']:,} | Rejected: {clean_res.summary['rejected_rows']:,}")

    print("[3/11] Engineering analytical features & prospective risk scores...")
    proc_df = run_feature_engineering()
    print(f"       Analytics-ready rows: {len(proc_df):,}")

    print("[4/11] Computing portfolio KPIs...")
    kpis = build_and_save_kpis()
    print(f"       Default Rate: {kpis['portfolio_kpis']['default_rate']:.2f}% ({kpis['portfolio_kpis']['defaulted_loans']:,}/{kpis['portfolio_kpis']['eligible_loans']:,})")

    print("[5/11] Building SQLite star schema & exporting SQL query CSVs...")
    db_counts = build_star_schema_database()
    sql_exports = export_all_sql_query_results()
    print(f"       Warehouse loaded: {db_counts} | Queries exported: {len(sql_exports)}")

    print("[6/11] Exporting Power BI star-schema datasets...")
    pbi_counts = export_powerbi_datasets()
    print(f"       Power BI tables: {len(pbi_counts)}")

    print("[7/11] Generating Data Dictionary (Markdown + Excel)...")
    dd_df = generate_data_dictionary()
    print(f"       Dictionary entries: {len(dd_df)}")

    print("[8/11] Rendering high-DPI analytical charts & insights summary...")
    charts = generate_all_charts()
    write_insights_summary()
    print(f"       Charts & diagrams saved: {len(charts)}")

    print("[9/11] Creating formula-driven Excel dashboard...")
    xl_path = create_excel_dashboard()
    print(f"       Excel saved: {xl_path.name}")

    print("[10/11] Running cross-tool reconciliation...")
    rec_df = generate_reconciliation_report(attempt_excel_recalc=False)
    print(f"       Reconciliation metrics verified: {len(rec_df)}")

    print("[11/11] Building Jupyter Notebook & ReportLab PDFs...")
    nb_path = build_notebook()
    ds_pdf, final_pdf = generate_all_pdf_reports()
    print(f"       Notebook: {nb_path.name} | PDFs: {ds_pdf.name}, {final_pdf.name}")
    print("Pipeline completed successfully.")


if __name__ == "__main__":
    main()
