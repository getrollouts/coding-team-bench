"""Members current output (T04).

Implements F-01: members_current.csv output.
"""
import pandas as pd


def write_members_current(members_df: pd.DataFrame, deleted_members: list) -> pd.DataFrame:
    """Output all members as of today after applying changes.

    Args:
        members_df: DataFrame of members after changes applied
        deleted_members: list of dicts for deleted members

    Returns:
        DataFrame with columns of members.csv, sorted by member_id.
        Deleted members have first_name='deleted', other PII fields empty.

    Rules:
        R-02: Sorted by member_id ascending.
        R-03: Member id format M followed by 4 digits.
    """
    raise NotImplementedError
