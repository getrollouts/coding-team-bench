"""Audit log (T03).

Implements R-13: Every applied change produces one audit line.
"""
import pandas as pd


def write_audit(applied_changes: list, deleted_members: list, today: str) -> pd.DataFrame:
    """Create audit log entries for applied changes and deletions.

    Args:
        applied_changes: list of dicts with keys: date, change_id, member_id,
            field, old_value, new_value
        deleted_members: list of dicts with keys: request_id, member_id, date
        today: str, YYYY-MM-DD format

    Returns:
        DataFrame with columns: date, change_id, member_id, field, old_value, new_value

    Rules:
        R-13: Every applied change produces one audit line.
        R-02: Sorted by date, then change_id.
        R-03: Member id comparisons are exact.
    """
    raise NotImplementedError
