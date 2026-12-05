# Project Progress Checklist (P1–P20)
**Project No. 6 — Loan Default Analysis and Risk Dashboard (`LOAN INTELLIGENCE`)**  
**Submitted by Lakshy Aggarwal** (`2500320100663`, `CSE-22`)

| Phase | Title | Status | Primary Deliverable(s) | Verification Note |
| :--- | :--- | :--- | :--- | :--- |
| **P1** | Choose and Define | COMPLETED | `docs/problem_statement.md` | 3-sentence problem statement, 4 objectives, 5 business questions, scope, KPIs |
| **P2** | Project Synopsis | COMPLETED | `docs/synopsis.md` | One-page synopsis with 6-week plan and deliverables |
| **P3** | Software Requirements Specification | COMPLETED | `docs/srs.md` | Functional, non-functional (with verification), data, and acceptance criteria |
| **P4** | Dataset Generation | COMPLETED | `docs/public_datasets_review.md`, `src/data_generator.py`, `data/raw/` | 12,250 raw rows (seed 202606) + separated UCI German Credit reference |
| **P5** | Data Dictionary | COMPLETED | `docs/data_dictionary.md`, `docs/data_dictionary.xlsx` | 96 schema entries auto-inspected from live CSVs & SQLite tables |
| **P6** | Data Cleaning | COMPLETED | `src/data_cleaning.py`, `docs/data_quality_report.md`, `data/reports/data_quality_log.csv` | 12,000 clean + 250 quarantined rows (`12,000 + 250 = 12,250`) |
| **P7** | Data Model | COMPLETED | `sql/schema.sql`, `sql/oracle/01_oracle_ddl.sql`, `assets/diagrams/` | 5-table Star Schema + Mermaid, Draw.io `.drawio`, and PNG diagram |
| **P8** | Data Loading & SQL Analytics | COMPLETED (Oracle scripts unexecuted locally) | `src/database.py`, `database/loan_analytics.db`, `sql/queries.sql`, `sql/oracle/` | 10 SQLite analytical queries exported + Oracle 19c scripts provided |
| **P9** | Python Analysis & Charts | COMPLETED | `src/kpi_calculations.py`, `reports/kpis.json`, `assets/charts/`, `docs/insights_summary.md` | Real KPIs + 6 high-DPI analytical PNG charts + insights |
| **P10** | Jupyter Notebook | COMPLETED | `notebooks/loan_default_analysis.ipynb` | Executed top-to-bottom with beginner Markdown guides & Colab compatibility |
| **P11** | Streamlit Dashboard | COMPLETED | `app/streamlit_app.py`, `app/pages/` | 12-page fintech UI, 9 persistent filters, 3 interactive drill-downs, simulator, SQL workbench |
| **P12** | Power BI Data Model | COMPLETED | `powerbi/datasets/`, `powerbi/dax_measures.dax`, `powerbi/data_model.md` | 14 DAX measures + star-schema CSVs + click-by-click setup |
| **P13** | Power BI Report | COMPLETED (PBIX not generated—PBI Desktop absent) | `powerbi/theme.json`, `powerbi/setup_guide.md` | 4-page layout spec + drill-through + matching fintech theme JSON |
| **P14** | Excel Analytics | COMPLETED (COM recalc blocked in sandbox) | `src/create_excel_dashboard.py`, `excel/loan_analysis_dashboard.xlsx` | Formula-driven 6-sheet workbook, conditional formatting, 5 charts & Pivot guide |
| **P15** | Testing | COMPLETED | `tests/test_pipeline.py`, `tests/conftest.py`, `reports/test_results.csv` | 16/16 automated pytest cases passing including 12-page `AppTest` |
| **P16** | README | COMPLETED | `README.md` | Verified KPIs, live screenshots, 5-step guide, limitations & AI disclosure |
| **P17** | Final Project Report | COMPLETED | `docs/final_report.md`, `reports/Loan_Default_Analysis_Report.pdf`, `reports/Dataset_Details_Report.pdf` | Visually inspected A4 PDFs (15 pages + 5 pages) |
| **P18** | Explanation and Viva | COMPLETED | `docs/viva_questions.md` | Beginner explanations, 55 viva Q&A, mock viva & 4-min demo script |
| **P19** | Debugging | COMPLETED | Resolved SQL alias, `AppTest` path, `nbconvert` CLI, KPI alignment, PDF table wrapping | Verified zero errors across all modules and UI viewports |
| **P20** | Final Review & Packaging | COMPLETED | `docs/evaluation_checklist.md`, `setup_project.bat`, `run_project.bat`, submission `.zip` | Strict audit + cross-tool reconciliation + Windows 11 package |
