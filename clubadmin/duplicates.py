"""Duplicate detection (T05).

Implements R-11, R-12: Detect probable duplicates.
"""
import pandas as pd


def find_duplicates(members_df: pd.DataFrame) -> pd.DataFrame:
    """Detect probable duplicate members.

    Args:
        members_df: DataFrame of members after changes applied

    Returns:
        DataFrame with columns: member_id_a, member_id_b, reason
        member_id_a < member_id_b, reason is 'email' or 'name_birth'
        Sorted by member_id_a, member_id_b.

    Rules:
        R-11: Normalised names - lowercase, ae/oe/ue/ss, accents removed,
              non a-z replaced by space, spaces collapsed.
        R-12: Duplicates if same email (case-insensitive, not empty)
              OR same birth date and Levenshtein distance <= 2 between
              normalised "first_name last_name".
        R-02: Sorted by member_id_a, member_id_b.
        R-03: Member id comparisons are exact.
    """
    raise NotImplementedError
