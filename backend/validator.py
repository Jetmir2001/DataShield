
import re
import pandas as pd


def check_duplicates(df):

    duplicate_rows = df.duplicated(keep=False)

    return {
        "count": int(duplicate_rows.sum()),
        "rows": [
            int(index) + 2
            for index in df.index[duplicate_rows]
        ]
    }


def check_missing_values(df):

    missing = df.isnull().sum()

    return {
        column: int(count)
        for column, count in missing.items()
        if count > 0
    }


def check_invalid_emails(df):

    email_column = next(
        (
            column for column in df.columns
            if str(column).strip().lower() in ["email", "email_address"]
        ),
        None
    )

    if email_column is None:
        return {"count": 0, "rows": []}

    email_pattern = r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$"


    emails = df[email_column].astype("string").str.strip()

    invalid = (
        emails.notna()
        & ~emails.str.match(email_pattern, na=False)
    )

    return {
        "count": int(invalid.sum()),
        "rows": [
            int(index) + 2
            for index in df.index[invalid]
        ]
    }


def check_invalid_ages(df):

    age_column = next(
        (
            column for column in df.columns
            if str(column).strip().lower() == "age"
        ),
        None
    )

    if age_column is None:
        return {"count": 0, "rows": []}

    ages = pd.to_numeric(df[age_column], errors="coerce")

    invalid = (
        df[age_column].notna()
        & (
            ages.isna()
            | (ages < 0)
            | (ages > 120)
        )
    )

    return {
        "count": int(invalid.sum()),
        "rows": [
            int(index) + 2
            for index in df.index[invalid]
        ]
    }



def analyze_dataframe(df):

    validation = {
        "duplicates": check_duplicates(df),
        "missing_values": check_missing_values(df),
        "invalid_emails": check_invalid_emails(df),
        "invalid_ages": check_invalid_ages(df)
    }

    quality_score = calculate_quality_score(df, validation)

    validation["quality_score"] = quality_score

    return validation


def calculate_quality_score(df, validation):

    total_rows = len(df)

    if total_rows == 0:
        return {
            "score": 0,
            "rating": "Not analyzed",
            "penalty": 0
        }

    duplicate_count = validation["duplicates"]["count"]

    missing_count = sum(
        validation["missing_values"].values()
    )

    invalid_email_count = validation["invalid_emails"]["count"]
    invalid_age_count = validation["invalid_ages"]["count"]

    # Weighted issue penalties
    penalty = (
        (duplicate_count * 5)
        + (missing_count * 2)
        + (invalid_email_count * 3)
        + (invalid_age_count * 3)
    )

    # Normalize the penalty according to dataset size
    penalty_percentage = (penalty / (total_rows * 5)) * 100

    score = max(0, round(100 - penalty_percentage))

    if score >= 90:
        rating = "Excellent"
    elif score >= 75:
        rating = "Good"
    elif score >= 50:
        rating = "Needs Improvement"
    else:
        rating = "Poor"

    return {
        "score": score,
        "rating": rating,
        "penalty": penalty
    }
