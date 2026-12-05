"""SQLite star-schema builder, query parser, CSV exporter, and safe read-only SQL runner."""

from __future__ import annotations

import re
import sqlite3
from dataclasses import dataclass
from pathlib import Path

import pandas as pd

from src.config import (
    DATABASE_PATH,
    DATA_REPORTS_DIR,
    PROCESSED_LOANS_CSV,
    SQL_DIR,
    SQL_VIEWS_DIR,
    ensure_directories,
)
from src.risk_scoring import GRADE_RISK_WEIGHTS

PURPOSE_CATEGORIES: dict[str, str] = {
    "Debt Consolidation": "Debt Restructuring",
    "Home Improvement": "Property & Asset",
    "Small Business": "Commercial",
    "Education": "Human Capital",
    "Medical": "Personal Welfare",
    "Personal": "Personal Consumption",
    "Auto": "Vehicle & Mobility",
}

GRADE_TIERS: dict[str, str] = {
    "A": "Prime",
    "B": "Near-Prime",
    "C": "Standard",
    "D": "Sub-Standard",
    "E": "Elevated Risk",
    "F": "High Risk",
    "G": "Speculative",
}

FORBIDDEN_SQL_KEYWORDS: tuple[str, ...] = (
    "DROP",
    "DELETE",
    "UPDATE",
    "INSERT",
    "ALTER",
    "TRUNCATE",
    "CREATE",
    "REPLACE",
    "ATTACH",
    "DETACH",
    "PRAGMA",
    "VACUUM",
    "REINDEX",
)


@dataclass
class NamedSQLQuery:
    """Parsed analytical query metadata and SQL text."""

    query_id: str
    title: str
    description: str
    sql: str


def build_star_schema_database(
    processed_path: Path = PROCESSED_LOANS_CSV,
    db_path: Path = DATABASE_PATH,
) -> dict[str, int]:
    """Create SQLite star schema database and load FACT_LOANS plus all 4 dimension tables."""
    ensure_directories()
    df = pd.read_csv(processed_path)

    schema_sql = (SQL_DIR / "schema.sql").read_text(encoding="utf-8")
    views_sql = (SQL_VIEWS_DIR / "analytical_views.sql").read_text(encoding="utf-8")

    # Build normalized dimensions
    dim_customer = (
        df[
            [
                "customer_id",
                "age",
                "gender",
                "employment_type",
                "home_ownership",
                "annual_income",
                "income_band",
                "credit_score",
                "credit_score_range",
            ]
        ]
        .drop_duplicates(subset=["customer_id"], keep="first")
        .sort_values("customer_id")
        .reset_index(drop=True)
    )

    dt_series = pd.to_datetime(df["loan_issue_date"])
    dim_date = pd.DataFrame({
        "date_key": dt_series.dt.strftime("%Y%m%d").astype(int),
        "full_date": df["loan_issue_date"],
        "issue_year": df["issue_year"],
        "issue_month_num": df["issue_month_num"],
        "month_name": dt_series.dt.strftime("%B"),
        "issue_year_month": df["issue_year_month"],
        "issue_quarter": df["issue_quarter"],
    }).drop_duplicates(subset=["date_key"]).sort_values("date_key").reset_index(drop=True)

    purposes_sorted = sorted(df["loan_purpose"].unique())
    purpose_id_map = {p: idx + 1 for idx, p in enumerate(purposes_sorted)}
    dim_purpose = pd.DataFrame([
        {
            "purpose_id": pid,
            "loan_purpose": pname,
            "purpose_category": PURPOSE_CATEGORIES.get(pname, "General"),
        }
        for pname, pid in purpose_id_map.items()
    ])

    dim_grade = pd.DataFrame([
        {
            "grade_code": g,
            "grade_tier": GRADE_TIERS[g],
            "grade_risk_weight": GRADE_RISK_WEIGHTS[g],
        }
        for g in sorted(GRADE_RISK_WEIGHTS.keys())
    ])

    fact_loans = pd.DataFrame({
        "loan_id": df["loan_id"],
        "customer_id": df["customer_id"],
        "date_key": dt_series.dt.strftime("%Y%m%d").astype(int),
        "purpose_id": df["loan_purpose"].map(purpose_id_map).astype(int),
        "grade_code": df["loan_grade"],
        "loan_amount": df["loan_amount"],
        "loan_term_months": df["loan_term_months"],
        "interest_rate": df["interest_rate"],
        "debt_to_income_ratio": df["debt_to_income_ratio"],
        "loan_to_income_ratio": df["loan_to_income_ratio"],
        "existing_loans": df["existing_loans"],
        "loan_status": df["loan_status"],
        "is_eligible": df["is_eligible"],
        "default_flag": df["default_flag"],
        "total_payment": df["total_payment"],
        "outstanding_balance": df["outstanding_balance"],
        "risk_score": df["risk_score"],
        "risk_category": df["risk_category"],
        "income_imputed_flag": df["income_imputed_flag"],
        "grade_imputed_flag": df["grade_imputed_flag"],
        "default_flag_corrected": df["default_flag_corrected"],
    })

    if db_path.exists():
        db_path.unlink()

    with sqlite3.connect(db_path) as conn:
        conn.executescript(schema_sql)
        dim_customer.to_sql("DIM_CUSTOMER", conn, if_exists="append", index=False)
        dim_date.to_sql("DIM_DATE", conn, if_exists="append", index=False)
        dim_purpose.to_sql("DIM_LOAN_PURPOSE", conn, if_exists="append", index=False)
        dim_grade.to_sql("DIM_LOAN_GRADE", conn, if_exists="append", index=False)
        fact_loans.to_sql("FACT_LOANS", conn, if_exists="append", index=False)
        conn.executescript(views_sql)
        conn.commit()

    return {
        "DIM_CUSTOMER": len(dim_customer),
        "DIM_DATE": len(dim_date),
        "DIM_LOAN_PURPOSE": len(dim_purpose),
        "DIM_LOAN_GRADE": len(dim_grade),
        "FACT_LOANS": len(fact_loans),
    }


def load_named_queries(queries_path: Path = SQL_DIR / "queries.sql") -> list[NamedSQLQuery]:
    """Parse named analytical queries from sql/queries.sql."""
    text = queries_path.read_text(encoding="utf-8")
    pattern = re.compile(r"^--\s*@query:\s*([^|]+)\|([^|]+)\|(.+)$", re.MULTILINE)
    matches = list(pattern.finditer(text))
    parsed: list[NamedSQLQuery] = []

    for idx, match in enumerate(matches):
        start = match.end()
        end = matches[idx + 1].start() if idx + 1 < len(matches) else len(text)
        sql_body = text[start:end].strip()
        parsed.append(
            NamedSQLQuery(
                query_id=match.group(1).strip(),
                title=match.group(2).strip(),
                description=match.group(3).strip(),
                sql=sql_body,
            )
        )
    return parsed


def validate_readonly_sql(sql_text: str) -> tuple[bool, str]:
    """Enforce strict read-only SELECT / WITH query policy for UI execution."""
    cleaned = sql_text.strip()
    if not cleaned:
        return False, "SQL query cannot be empty."

    # Strip SQL comments before keyword check
    no_comments = re.sub(r"--.*?$", "", cleaned, flags=re.MULTILINE)
    no_comments = re.sub(r"/\*.*?\*/", "", no_comments, flags=re.DOTALL).strip()

    # Disallow multiple statements
    statements = [s.strip() for s in no_comments.split(";") if s.strip()]
    if len(statements) != 1:
        return False, "Only a single read-only SELECT statement is allowed."

    stmt_upper = statements[0].upper()
    if not (stmt_upper.startswith("SELECT") or stmt_upper.startswith("WITH")):
        return False, "Only SELECT or WITH (CTE) queries are permitted."

    for kw in FORBIDDEN_SQL_KEYWORDS:
        if re.search(rf"\b{kw}\b", stmt_upper):
            return False, f"Blocked non-read-only keyword detected: {kw}"

    return True, "OK"


def execute_readonly_query(sql_text: str, db_path: Path = DATABASE_PATH) -> pd.DataFrame:
    """Execute a validated read-only query against SQLite database."""
    ok, msg = validate_readonly_sql(sql_text)
    if not ok:
        raise ValueError(msg)
    with sqlite3.connect(f"file:{db_path}?mode=ro", uri=True) as conn:
        return pd.read_sql_query(sql_text, conn)


def export_all_sql_query_results(db_path: Path = DATABASE_PATH) -> dict[str, Path]:
    """Run all analytical queries in sql/queries.sql and export CSVs to data/reports/sql_exports/."""
    export_dir = DATA_REPORTS_DIR / "sql_exports"
    export_dir.mkdir(parents=True, exist_ok=True)
    exported: dict[str, Path] = {}

    for q in load_named_queries():
        df_res = execute_readonly_query(q.sql, db_path=db_path)
        out_path = export_dir / f"{q.query_id}.csv"
        df_res.to_csv(out_path, index=False)
        exported[q.query_id] = out_path
    return exported


if __name__ == "__main__":
    counts = build_star_schema_database()
    exports = export_all_sql_query_results()
    print("Database row counts:", counts)
    print(f"Exported {len(exports)} SQL query CSVs.")
