"""Reproducible synthetic loan dataset generator and UCI public reference parser."""

from __future__ import annotations

from pathlib import Path
import numpy as np
import pandas as pd

from src.config import (
    DATASET_END_DATE,
    DATASET_START_DATE,
    PUBLIC_GERMAN_CREDIT_CSV,
    PUBLIC_REF_DATA_DIR,
    RANDOM_SEED,
    RAW_SYNTHETIC_CSV,
    SUBMISSION_RAW_CSV,
    TARGET_BORROWERS,
    TARGET_CLEAN_RECORDS,
    VALID_EMPLOYMENT_TYPES,
    VALID_GENDERS,
    VALID_HOME_OWNERSHIP,
    VALID_LOAN_GRADES,
    VALID_LOAN_PURPOSES,
    VALID_LOAN_TERMS,
    ensure_directories,
)

GERMAN_CREDIT_COLUMNS: list[str] = [
    "checking_account_status",
    "duration_months",
    "credit_history",
    "purpose",
    "credit_amount_dm",
    "savings_account",
    "employment_since",
    "installment_rate_pct",
    "personal_status_sex",
    "other_debtors",
    "present_residence_years",
    "property",
    "age_years",
    "other_installment_plans",
    "housing",
    "existing_credits_count",
    "job_type",
    "dependents_count",
    "telephone",
    "foreign_worker",
    "credit_risk_class",
]


def prepare_public_german_credit_reference() -> Path | None:
    """Convert raw downloaded UCI German Credit data into a clean labeled reference CSV."""
    raw_file = PUBLIC_REF_DATA_DIR / "german.data"
    if not raw_file.exists():
        return None

    df = pd.read_csv(raw_file, sep=r"\s+", header=None, names=GERMAN_CREDIT_COLUMNS)
    df.insert(0, "source_dataset", "UCI Statlog German Credit (CC BY 4.0)")
    df["default_indicator"] = (df["credit_risk_class"] == 2).astype(int)
    df.to_csv(PUBLIC_GERMAN_CREDIT_CSV, index=False)
    return PUBLIC_GERMAN_CREDIT_CSV


def _assign_grade_from_credit(credit_scores: np.ndarray, rng: np.random.Generator) -> np.ndarray:
    """Map credit scores to realistic loan grades A-G with slight underwriting dispersion."""
    noisy_score = credit_scores + rng.normal(0, 18, size=len(credit_scores))
    bins = [-np.inf, 555, 600, 645, 685, 725, 765, np.inf]
    labels = ["G", "F", "E", "D", "C", "B", "A"]
    return pd.cut(noisy_score, bins=bins, labels=labels).astype(str).to_numpy()


def generate_synthetic_loans(
    output_path: Path = RAW_SYNTHETIC_CSV,
    submission_path: Path = SUBMISSION_RAW_CSV,
    seed: int = RANDOM_SEED,
) -> pd.DataFrame:
    """Generate 12,250 raw synthetic loan records (12,000 valid base + 250 controlled defects).

    All 12,250 records contain realistic financial correlations and 8 controlled defect types:
    - 120 duplicate loan_id rows
    - 35 extreme or invalid loan amounts (<= 0 or > $100,000)
    - 35 invalid credit scores (< 300 or > 850)
    - 30 invalid or unparseable issue dates
    - 30 unrecognized loan status codes
    - 180 missing annual incomes (recoverable via imputation)
    - 110 missing loan grades (recoverable via deterministic grade rule)
    - 140 inconsistent recoverable loan status aliases + 150 inconsistent text/date formatting rows
    """
    ensure_directories()
    rng = np.random.default_rng(seed)

    n_unrecoverable = 130
    n_base = TARGET_CLEAN_RECORDS + n_unrecoverable  # 12,130 unique base loans

    # 1. Generate borrower master pool (TARGET_BORROWERS distinct borrowers)
    borrower_ids = np.array([f"CUST-{i:05d}" for i in range(1, TARGET_BORROWERS + 1)])
    b_age = rng.integers(22, 68, size=TARGET_BORROWERS)
    b_gender = rng.choice(VALID_GENDERS, size=TARGET_BORROWERS, p=[0.51, 0.47, 0.02])
    b_emp = rng.choice(VALID_EMPLOYMENT_TYPES, size=TARGET_BORROWERS, p=[0.54, 0.19, 0.12, 0.09, 0.06])
    b_home = rng.choice(VALID_HOME_OWNERSHIP, size=TARGET_BORROWERS, p=[0.43, 0.39, 0.15, 0.03])

    emp_income_mu = {
        "Salaried": 10.95,
        "Self-Employed": 10.85,
        "Business Owner": 11.20,
        "Contract": 10.72,
        "Freelancer": 10.65,
    }
    home_income_boost = {"MORTGAGE": 1.18, "OWN": 1.12, "RENT": 0.90, "OTHER": 0.88}

    b_income = np.zeros(TARGET_BORROWERS)
    for i in range(TARGET_BORROWERS):
        mu = emp_income_mu[b_emp[i]]
        inc = rng.lognormal(mean=mu, sigma=0.45) * home_income_boost[b_home[i]]
        b_income[i] = float(np.round(np.clip(inc, 18000.0, 240000.0), 2))

    # Correlate borrower credit score gently with income & home ownership
    income_z = (np.log(b_income) - 10.9) / 0.5
    raw_cs = 685 + 32 * income_z + np.where(b_home == "MORTGAGE", 15, np.where(b_home == "OWN", 12, -10))
    raw_cs += rng.normal(0, 58, size=TARGET_BORROWERS)
    b_credit = np.round(np.clip(raw_cs, 420, 845)).astype(int)

    # 2. Sample borrowers for 12,130 loans (all borrowers represented + repeat borrowers)
    remaining_loans = n_base - TARGET_BORROWERS
    extra_idx = rng.integers(0, TARGET_BORROWERS, size=remaining_loans)
    loan_borrower_idx = np.concatenate([np.arange(TARGET_BORROWERS), extra_idx])
    rng.shuffle(loan_borrower_idx)

    loan_ids = np.array([f"LN-{i:06d}" for i in range(1, n_base + 1)])
    customer_id = borrower_ids[loan_borrower_idx]
    age = b_age[loan_borrower_idx]
    gender = b_gender[loan_borrower_idx]
    employment_type = b_emp[loan_borrower_idx]
    home_ownership = b_home[loan_borrower_idx]
    annual_income = b_income[loan_borrower_idx].copy()
    credit_score = b_credit[loan_borrower_idx].copy()

    # 3. Assign loan purpose, grade, term, amount, interest rate, DTI, existing loans
    loan_purpose = rng.choice(
        VALID_LOAN_PURPOSES,
        size=n_base,
        p=[0.32, 0.15, 0.12, 0.10, 0.10, 0.12, 0.09],
    )
    loan_grade = _assign_grade_from_credit(credit_score, rng)

    grade_rate_base = {"A": 7.2, "B": 10.1, "C": 13.4, "D": 16.9, "E": 20.5, "F": 23.8, "G": 26.8}
    interest_rate = np.array([
        np.round(np.clip(grade_rate_base[g] + rng.normal(0, 1.15), 5.2, 29.9), 2)
        for g in loan_grade
    ])

    loan_term_months = rng.choice(VALID_LOAN_TERMS, size=n_base, p=[0.08, 0.18, 0.42, 0.14, 0.18])

    # Loan amount scales realistically with income, purpose, and caps cleanly
    purpose_mult = {
        "Small Business": 1.35,
        "Debt Consolidation": 1.15,
        "Home Improvement": 1.10,
        "Auto": 0.95,
        "Education": 0.90,
        "Medical": 0.72,
        "Personal": 0.78,
    }
    raw_amount = np.array([
        np.clip(
            (annual_income[i] * rng.uniform(0.10, 0.48)) * purpose_mult[loan_purpose[i]],
            1500.0,
            45000.0,
        )
        for i in range(n_base)
    ])
    loan_amount = np.round(raw_amount / 100.0) * 100.0

    # DTI & existing loans
    dti_base = 24.0 - (credit_score - 650) * 0.045 - (annual_income - 65000) / 25000.0
    debt_to_income_ratio = np.round(np.clip(dti_base + rng.normal(0, 6.8, size=n_base), 3.0, 44.5), 2)
    existing_loans = np.clip(
        rng.poisson(lam=np.where(debt_to_income_ratio > 25, 2.3, 1.3)),
        0,
        6,
    ).astype(int)

    # 4. Issue dates across 2023-01-01 to 2025-12-31
    start_ts = pd.Timestamp(DATASET_START_DATE)
    end_ts = pd.Timestamp(DATASET_END_DATE)
    total_days = (end_ts - start_ts).days + 1
    day_offsets = rng.integers(0, total_days, size=n_base)
    issue_dates = pd.to_datetime(start_ts) + pd.to_timedelta(day_offsets, unit="D")
    issue_date_strs = issue_dates.strftime("%Y-%m-%d").to_numpy()

    # 5. Realistic default probability driven by credit score, grade, DTI, LTI, purpose, and time
    lti_ratio = loan_amount / annual_income
    purpose_logit = {
        "Small Business": 0.42,
        "Personal": 0.22,
        "Debt Consolidation": 0.14,
        "Medical": 0.08,
        "Education": -0.05,
        "Home Improvement": -0.18,
        "Auto": -0.28,
    }
    grade_logit = {"A": -1.75, "B": -0.95, "C": -0.35, "D": 0.18, "E": 0.62, "F": 1.02, "G": 1.42}
    emp_logit = {"Salaried": -0.18, "Self-Employed": 0.12, "Business Owner": 0.18, "Contract": 0.20, "Freelancer": 0.24}

    month_idx = (issue_dates.year - 2023) * 12 + issue_dates.month
    macro_wave = 0.22 * np.sin((month_idx - 6) / 6.0)

    logit = np.array([
        -1.65
        + grade_logit[loan_grade[i]]
        + purpose_logit[loan_purpose[i]]
        + emp_logit[employment_type[i]]
        + (660 - credit_score[i]) * 0.0055
        + (debt_to_income_ratio[i] - 18.0) * 0.032
        + (lti_ratio[i] - 0.25) * 1.15
        + (existing_loans[i] - 1.5) * 0.09
        + macro_wave[i]
        for i in range(n_base)
    ])
    default_prob = 1.0 / (1.0 + np.exp(-logit))

    # Newer loans (especially late 2024 & 2025) have higher active ("Current" / "In Grace Period") share
    loan_age_months = ((pd.Timestamp("2026-03-01") - issue_dates).days / 30.4).to_numpy()
    active_prob = np.clip(0.55 - (loan_age_months / loan_term_months) * 0.65, 0.04, 0.68)

    loan_status = np.empty(n_base, dtype=object)
    default_flag = np.zeros(n_base, dtype=int)
    total_payment = np.zeros(n_base)
    outstanding_balance = np.zeros(n_base)

    for i in range(n_base):
        r_active = rng.random()
        if r_active < active_prob[i]:
            # Active / unresolved loan
            r_sub = rng.random()
            if r_sub < 0.72:
                loan_status[i] = "Current"
            elif r_sub < 0.85:
                loan_status[i] = "In Grace Period"
            else:
                loan_status[i] = "Late (31-120 days)"
            default_flag[i] = 0
            frac_paid = float(np.clip(loan_age_months[i] / loan_term_months[i], 0.10, 0.82))
            total_interest = loan_amount[i] * (interest_rate[i] / 100.0) * (loan_term_months[i] / 12.0) * 0.55
            total_payment[i] = round(float(loan_amount[i] * frac_paid + total_interest * frac_paid), 2)
            outstanding_balance[i] = round(float(max(loan_amount[i] * (1.0 - frac_paid), 250.0)), 2)
        else:
            # Matured / resolved eligible loan
            if rng.random() < default_prob[i]:
                loan_status[i] = "Default" if rng.random() < 0.30 else "Charged Off"
                default_flag[i] = 1
                recovery_frac = float(rng.uniform(0.12, 0.58))
                total_payment[i] = round(float(loan_amount[i] * recovery_frac), 2)
                outstanding_balance[i] = round(float(loan_amount[i] * (1.0 - recovery_frac)), 2)
            else:
                loan_status[i] = "Fully Paid"
                default_flag[i] = 0
                total_interest = loan_amount[i] * (interest_rate[i] / 100.0) * (loan_term_months[i] / 12.0) * 0.54
                total_payment[i] = round(float(loan_amount[i] + total_interest), 2)
                outstanding_balance[i] = 0.0

    df = pd.DataFrame({
        "loan_id": loan_ids,
        "customer_id": customer_id,
        "age": age,
        "gender": gender,
        "employment_type": employment_type,
        "annual_income": annual_income,
        "credit_score": credit_score,
        "loan_amount": loan_amount,
        "loan_term_months": loan_term_months,
        "interest_rate": interest_rate,
        "loan_purpose": loan_purpose,
        "loan_grade": loan_grade,
        "debt_to_income_ratio": debt_to_income_ratio,
        "existing_loans": existing_loans,
        "home_ownership": home_ownership,
        "loan_issue_date": issue_date_strs,
        "loan_status": loan_status,
        "total_payment": total_payment,
        "outstanding_balance": outstanding_balance,
        "default_flag": default_flag,
    })

    # Convert object/float columns cleanly before injecting mixed raw defects
    df["annual_income"] = df["annual_income"].astype(float)
    df["credit_score"] = df["credit_score"].astype(float)
    df["loan_amount"] = df["loan_amount"].astype(float)
    df["loan_grade"] = df["loan_grade"].astype(object)
    df["loan_status"] = df["loan_status"].astype(object)
    df["loan_purpose"] = df["loan_purpose"].astype(object)
    df["employment_type"] = df["employment_type"].astype(object)
    df["home_ownership"] = df["home_ownership"].astype(object)
    df["gender"] = df["gender"].astype(object)
    df["loan_issue_date"] = df["loan_issue_date"].astype(object)

    # ==========================================================================
    # CONTROLLED DATA-QUALITY DEFECT INJECTION (DISJOINT INDEX BLOCKS)
    # ==========================================================================
    perm = rng.permutation(n_base)

    # Unrecoverable defects (130 rows -> quarantined to data/rejected/rejected_loans.csv)
    idx_extreme_amt = perm[0:35]
    idx_bad_cs = perm[35:70]
    idx_bad_date = perm[70:100]
    idx_bad_status = perm[100:130]

    # Recoverable defects (cleaned cleanly inside the remaining 12,000 rows)
    idx_missing_income = perm[130:310]     # 180 rows
    idx_missing_grade = perm[310:420]      # 110 rows
    idx_alias_status = perm[420:560]       # 140 rows
    idx_messy_text = perm[560:710]         # 150 rows
    idx_alt_date = perm[710:770]           # 60 rows
    idx_flag_mismatch = perm[770:815]      # 45 rows

    # 1. Extreme / invalid loan amounts (mandatory test case #2)
    for k, i in enumerate(idx_extreme_amt):
        if k < 12:
            df.loc[i, "loan_amount"] = -float(rng.choice([1500, 4200, 9500]))
        elif k < 18:
            df.loc[i, "loan_amount"] = 0.0
        else:
            df.loc[i, "loan_amount"] = float(rng.choice([245000, 480000, 950000, 1750000]))

    # 2. Invalid credit scores (<300 or >850)
    for k, i in enumerate(idx_bad_cs):
        df.loc[i, "credit_score"] = float(rng.choice([120, 210, -45]) if k < 17 else rng.choice([880, 950, 1120]))

    # 3. Invalid dates (unparseable or out-of-window)
    bad_date_samples = ["2024/13/45", "not_a_date", "99-99-2024", "1995-04-12", "2099-12-31"]
    for k, i in enumerate(idx_bad_date):
        df.loc[i, "loan_issue_date"] = bad_date_samples[k % len(bad_date_samples)]

    # 4. Unrecognized loan statuses (mandatory test case #3)
    bad_statuses = ["UNKNOWN_CODE", "VOID_99", "PENDING_ERR", "SYSTEM_ERR"]
    for k, i in enumerate(idx_bad_status):
        df.loc[i, "loan_status"] = bad_statuses[k % len(bad_statuses)]

    # 5. Missing annual income (mandatory test case #1)
    df.loc[idx_missing_income, "annual_income"] = np.nan

    # 6. Missing or whitespace loan grade
    for k, i in enumerate(idx_missing_grade):
        df.loc[i, "loan_grade"] = np.nan if k < 85 else ""

    # 7. Inconsistent recoverable loan status aliases (mandatory test case #3)
    status_alias_map = {
        "Fully Paid": ["Paid", "FULLY_PAID", " fully paid "],
        "Charged Off": ["charged_off", "CHARGED OFF", "Charge Off"],
        "Default": ["defaulted", "DEFAULT", " default "],
        "Current": ["curr", "CURRENT", " current "],
        "In Grace Period": ["Grace", "IN_GRACE", "grace period"],
        "Late (31-120 days)": ["late_31_120", "LATE", "Late 31-120"],
    }
    for k, i in enumerate(idx_alias_status):
        orig = str(df.loc[i, "loan_status"])
        choices = status_alias_map[orig]
        df.loc[i, "loan_status"] = choices[k % len(choices)]

    # 8. Inconsistent text casing / spacing / abbreviations
    purpose_messy = {
        "Debt Consolidation": " debt consolidation ",
        "Home Improvement": "HOME_IMPROVEMENT",
        "Small Business": "small biz",
        "Education": "education ",
        "Medical": "MEDICAL",
        "Personal": " personal",
        "Auto": "auto loan",
    }
    emp_messy = {
        "Salaried": " salaried ",
        "Self-Employed": "SELF-EMPLOYED",
        "Business Owner": "business_owner",
        "Contract": "contract ",
        "Freelancer": "freelance",
    }
    gender_messy = {"Male": "m", "Female": "FEMALE", "Other": "other "}
    for k, i in enumerate(idx_messy_text):
        p = str(df.loc[i, "loan_purpose"])
        e = str(df.loc[i, "employment_type"])
        g = str(df.loc[i, "gender"])
        df.loc[i, "loan_purpose"] = purpose_messy[p]
        if k % 2 == 0:
            df.loc[i, "employment_type"] = emp_messy[e]
        if k % 3 == 0:
            df.loc[i, "gender"] = gender_messy[g]
        df.loc[i, "home_ownership"] = f" {str(df.loc[i, 'home_ownership']).lower()} "

    # 9. Valid alternate date string formats (parseable -> standardized to YYYY-MM-DD)
    for k, i in enumerate(idx_alt_date):
        ts = pd.Timestamp(df.loc[i, "loan_issue_date"])
        df.loc[i, "loan_issue_date"] = ts.strftime("%d-%m-%Y") if k % 2 == 0 else ts.strftime("%Y/%m/%d")

    # 10. Mismatched default_flag vs canonical loan_status
    for i in idx_flag_mismatch:
        df.loc[i, "default_flag"] = 1 - int(df.loc[i, "default_flag"])

    # 11. Duplicate loan rows (120 rows appended -> total raw = 12,250)
    clean_candidate_pool = np.setdiff1d(perm[130:], idx_missing_income)
    dup_source_indices = clean_candidate_pool[:120]
    dup_rows = df.loc[dup_source_indices].copy()
    raw_df = pd.concat([df, dup_rows], ignore_index=True)

    # Shuffle raw row order deterministically so duplicates and defects appear throughout the file
    raw_df = raw_df.sample(frac=1.0, random_state=seed).reset_index(drop=True)

    raw_df.to_csv(output_path, index=False)
    raw_df.to_csv(submission_path, index=False)
    return raw_df


if __name__ == "__main__":
    ref = prepare_public_german_credit_reference()
    df_raw = generate_synthetic_loans()
    print(f"Public reference saved: {ref}")
    print(f"Raw synthetic rows generated: {len(df_raw):,}")
