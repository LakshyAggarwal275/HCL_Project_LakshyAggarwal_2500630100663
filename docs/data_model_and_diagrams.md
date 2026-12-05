# Data Model, Star Schema & Draw.io Diagram Guide (Phase P7)
**Project No. 6 — Loan Default Analysis and Risk Dashboard (`LOAN INTELLIGENCE`)**  
**Submitted by Lakshy Aggarwal** | Roll No: `2500320100663` | Class: `CSE-22`

---

## 1. Star Schema Architecture

The analytical data warehouse uses a 5-table **Star Schema** (`sql/schema.sql` for SQLite and `sql/oracle/01_oracle_ddl.sql` for Oracle 19c):

| Table Name | Role | Primary Key | Row Count | Grain / Description |
| :--- | :--- | :--- | ---: | :--- |
| **`FACT_LOANS`** | Central Fact Table | `loan_id` | `12,000` | One row per validated retail loan account with financial measures, eligibility, default outcome, and prospective risk tier |
| **`DIM_CUSTOMER`** | Dimension | `customer_id` | `8,554` | Unique borrower demographic, income band, and credit score attributes |
| **`DIM_DATE`** | Dimension | `date_key` | `1,096` | Daily calendar table spanning `2023-01-01` to `2025-12-31` (`YYYYMMDD` integer surrogate keys) |
| **`DIM_LOAN_PURPOSE`** | Dimension | `purpose_id` | `7` | Standardized loan intents and higher-level category groupings |
| **`DIM_LOAN_GRADE`** | Dimension | `grade_code` | `7` | Underwriting grades `A`–`G`, credit tiers (`Prime`..`Speculative`), and risk scoring weights |

### Consistency Rule Between Customer and Loan Entities
Every repeat borrower (`customer_id`) holds deterministic baseline borrower attributes (`age`, `gender`, `employment_type`, `home_ownership`, `annual_income`, `credit_score`) verified to have `nunique == 1` across `FACT_LOANS`, preventing dimension drift or join ambiguity.

---

## 2. Mermaid Entity-Relationship Diagram

```mermaid
erDiagram
    DIM_CUSTOMER ||--o{ FACT_LOANS : "borrows (1:N)"
    DIM_DATE ||--o{ FACT_LOANS : "originated_on (1:N)"
    DIM_LOAN_PURPOSE ||--o{ FACT_LOANS : "classifies (1:N)"
    DIM_LOAN_GRADE ||--o{ FACT_LOANS : "grades (1:N)"
```

*(Full Mermaid sources are stored in `assets/diagrams/er_diagram.mmd` and `assets/diagrams/star_schema.mmd`, with rendered PNG at `assets/diagrams/star_schema_diagram.png`.)*

---

## 3. How to Open or Recreate the Diagram in Draw.io

1. **Direct Import (Recommended):** Open [app.diagrams.net](https://app.diagrams.net/) or Draw.io Desktop → `File` → `Open from` → `Device` → select `assets/diagrams/loan_star_schema.drawio`.
2. **Manual Recreation Steps:**
   - Enable the **Entity Relation** shape library (`+ More Shapes` → `Software` → `Entity Relation`).
   - Place `FACT_LOANS` centrally in Navy (`#0F172A`, border `#2563EB`) listing `loan_id (PK)` and the four foreign keys (`customer_id`, `date_key`, `purpose_id`, `grade_code`) plus fact metrics.
   - Surround `FACT_LOANS` with the four dimension tables (`DIM_CUSTOMER`, `DIM_DATE`, `DIM_LOAN_PURPOSE`, `DIM_LOAN_GRADE`) in white cards (`#FFFFFF`) with Teal (`#0D9488`) / Blue (`#2563EB`) borders.
   - Connect each dimension's `PK` to `FACT_LOANS`'s matching `FK` using orthogonal crow's-foot connectors labeled `1 : N` (`One` on dimension side, `Many` on fact side).
   - Export as high-resolution PNG (`300 DPI`) or SVG for documentation.
