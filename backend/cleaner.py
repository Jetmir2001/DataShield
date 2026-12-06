
import pandas as pd


def clean_dataframe(df):

    # Make a copy so we don't change the original dataset
    cleaned_df = df.copy()

    cleaning_report = {
        "duplicates_removed": 0,
        "missing_values_filled": 0,
        "emails_normalized": 0
    }

    # --------------------------------------
    # 1. REMOVE DUPLICATE ROWS
    # --------------------------------------

    duplicate_count = int(cleaned_df.duplicated().sum())

    cleaned_df = cleaned_df.drop_duplicates()

    cleaning_report["duplicates_removed"] = duplicate_count

    # --------------------------------------
    # 2. FILL MISSING VALUES
    # --------------------------------------

    missing_before = int(cleaned_df.isnull().sum().sum())

    for column in cleaned_df.columns:

        # Numeric columns
        if pd.api.types.is_numeric_dtype(cleaned_df[column]):

            median_value = cleaned_df[column].median()

            if pd.notna(median_value):
                cleaned_df[column] = cleaned_df[column].fillna(
                    median_value
                )

        # Text and other non-numeric columns
        else:

            cleaned_df[column] = cleaned_df[column].fillna("Unknown")

    cleaning_report["missing_values_filled"] = missing_before

    # --------------------------------------
    # 3. NORMALIZE EMAIL ADDRESSES
    # --------------------------------------

    email_column = next(
        (
            column for column in cleaned_df.columns
            if str(column).strip().lower()
            in ["email", "email_address"]
        ),
        None
    )

    if email_column is not None:

        emails = cleaned_df[email_column]

        # Only normalize actual email values,
        # not the placeholder "Unknown"
        email_mask = (
            emails.notna()
            & emails.astype(str).str.lower().ne("unknown")
        )

        original_emails = emails.loc[email_mask].copy()

        normalized_emails = (
            original_emails.astype(str)
            .str.strip()
            .str.lower()
        )

        cleaning_report["emails_normalized"] = int(
            (original_emails.astype(str) != normalized_emails).sum()
        )

        cleaned_df.loc[email_mask, email_column] = normalized_emails

    return cleaned_df, cleaning_report
