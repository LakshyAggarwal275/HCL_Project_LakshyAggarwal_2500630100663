"""Export Power BI star-schema CSV tables from the verified SQLite warehouse."""

from __future__ import annotations

import sqlite3
from pathlib import Path

import pandas as pd

from src.config import DATABASE_PATH, POWERBI_DATASETS_DIR, ensure_directories


def export_powerbi_datasets(
    db_path: Path = DATABASE_PATH,
    out_dir: Path = POWERBI_DATASETS_DIR,
) -> dict[str, int]:
    """Export all 5 star-schema tables plus full analytics view CSVs for Power BI."""
    ensure_directories()
    tables = {
        "fact_loans": "SELECT * FROM FACT_LOANS",
        "dim_customer": "SELECT * FROM DIM_CUSTOMER",
        "dim_date": "SELECT * FROM DIM_DATE",
        "dim_loan_purpose": "SELECT * FROM DIM_LOAN_PURPOSE",
        "dim_loan_grade": "SELECT * FROM DIM_LOAN_GRADE",
        "vw_loan_analytics_full": "SELECT * FROM VW_LOAN_ANALYTICS_FULL",
    }
    row_counts: dict[str, int] = {}
    with sqlite3.connect(db_path) as conn:
        for fname, query in tables.items():
            df = pd.read_sql_query(query, conn)
            df.to_csv(out_dir / f"{fname}.csv", index=False)
            row_counts[fname] = len(df)
    return row_counts


if __name__ == "__main__":
    counts = export_powerbi_datasets()
    print("Power BI datasets exported:", counts)
