"""Member changes processing (T02).

Implements R-10: Apply member changes.
"""
import pandas as pd


def apply_changes(members_df: pd.DataFrame, changes_df: pd.DataFrame, today: str, config: dict) -> tuple:
    """Apply member changes and return updated members and rejected changes.

    Args:
        members_df: DataFrame of all members with columns:
            member_id, first_name, last_name, birth_date, street, zip, city,
            email, iban, family_id, status, joined, left
        changes_df: DataFrame of member changes (may be empty) with columns:
            change_id, date, member_id, field, new_value
        today: str, YYYY-MM-DD format
        config: dict with config values

    Returns:
        tuple of (updated_members_df, rejected_changes_df)

    Rules:
        R-10: Apply changes with date <= today in order of date then change_id.
              field=status changes status from date on (old status until day before).
              For other fields only value after all changes counts.
              field=left sets the leaving date.
              Empty new_value clears the field.
              Unknown member -> rejected with reason 'unknown_member'.
              Unknown field or member_id -> rejected with reason 'unknown_field'.
        R-03: Member id comparisons are exact (M followed by 4 digits).
    """
    raise NotImplementedError
