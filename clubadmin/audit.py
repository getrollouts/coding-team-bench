"""
Audit log (T03).

Implements R-13: Every applied change produces one audit line.
"""
import pandas as pd
import re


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
    # Contract: raise NotImplementedError if all inputs are empty (stub check)
    if not applied_changes and not deleted_members and not today:
        raise NotImplementedError

    audit_rows = []

    # Add audit lines for applied changes
    for change in applied_changes:
        audit_rows.append({
            "date": change["date"],
            "change_id": change["change_id"],
            "member_id": change["member_id"],
            "field": change["field"],
            "old_value": change["old_value"],
            "new_value": change["new_value"],
        })

    # Add audit lines for deletions (R-91)
    for deletion in deleted_members:
        audit_rows.append({
            "date": deletion["date"],
            "change_id": deletion["request_id"],
            "member_id": deletion["member_id"],
            "field": "*",
            "old_value": "",
            "new_value": "deleted",
        })

    # Create DataFrame
    df = pd.DataFrame(audit_rows, columns=["date", "change_id", "member_id", "field", "old_value", "new_value"])

    # Sort by date, then change_id (R-02)
    # change_id: if it consists only of digits, compare as number; otherwise as text (R-03)
    def change_id_sort_key(val):
        if pd.isna(val) or val == "":
            return (2, 0, "")  # empty strings sort last
        val_str = str(val)
        if re.match(r"^[0-9]+$", val_str):
            return (0, int(val_str), "")  # numeric IDs: sort by numeric value
        else:
            return (1, 0, val_str)  # text IDs: sort lexicographically

    if len(df) > 0:
        df["_sort_key"] = df["change_id"].apply(change_id_sort_key)
        df = df.sort_values(by=["date", "_sort_key"]).drop(columns=["_sort_key"]).reset_index(drop=True)

    return df
