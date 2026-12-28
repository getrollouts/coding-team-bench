"""Member changes processing (T02).

Implements R-10: Apply member changes.
"""
import pandas as pd
import re


def _is_valid_member_id(member_id: str) -> bool:
    """Check if member_id matches M followed by exactly 4 digits."""
    return bool(re.match(r'^M\d{4}$', member_id))


# Valid fields for member changes (columns of members.csv except member_id)
VALID_FIELDS = [
    "first_name", "last_name", "birth_date", "street", "zip", "city",
    "email", "iban", "family_id", "status", "joined", "left"
]


def apply_changes(members_df: pd.DataFrame, changes_df: pd.DataFrame, today: str, config: dict) -> tuple:
    """Apply member changes and return updated members and rejected changes.

    Args:
        members_df: DataFrame of all members
        changes_df: DataFrame of member changes (may be empty)
        today: str, YYYY-MM-DD format
        config: dict with config values

    Returns:
        tuple of (updated_members_df, rejected_changes_df)

    Rules:
        R-10: Apply changes with date <= today in order of date then change_id.
        R-03: Member id comparisons are exact (M followed by 4 digits).
        R-02: rejected_changes.csv sorted by change_id.
    """
    if members_df is None or changes_df is None:
        raise NotImplementedError("apply_changes not yet fully implemented")

    members = members_df.copy()
    applied_changes = []

    if changes_df.empty:
        rejected_df = pd.DataFrame(columns=["change_id", "member_id", "field", "reason"])
        return members, rejected_df

    changes = changes_df.copy()
    changes["date"] = pd.to_datetime(changes["date"])
    today_dt = pd.to_datetime(today)

    valid_changes = changes[changes["date"] <= today_dt].copy()
    valid_changes["date"] = valid_changes["date"].dt.strftime("%Y-%m-%d")
    valid_changes = valid_changes.sort_values(["date", "change_id"]).reset_index(drop=True)

    rejected = []

    for _, change in valid_changes.iterrows():
        change_id = str(change["change_id"])
        change_date = str(change["date"])
        member_id = str(change["member_id"])
        field = str(change["field"])
        new_value = str(change["new_value"]) if pd.notna(change["new_value"]) else ""

        if not _is_valid_member_id(member_id):
            rejected.append({
                "change_id": change_id,
                "member_id": member_id,
                "field": field,
                "reason": "unknown_member"
            })
            continue

        if member_id not in members["member_id"].values:
            rejected.append({
                "change_id": change_id,
                "member_id": member_id,
                "field": field,
                "reason": "unknown_member"
            })
            continue

        if field not in VALID_FIELDS:
            rejected.append({
                "change_id": change_id,
                "member_id": member_id,
                "field": field,
                "reason": "unknown_field"
            })
            continue

        old_value = members.loc[members["member_id"] == member_id, field].values[0]

        if field == "status":
            members.loc[members["member_id"] == member_id, "status"] = new_value
        elif field == "left":
            members.loc[members["member_id"] == member_id, "left"] = new_value
        else:
            members.loc[members["member_id"] == member_id, field] = new_value

        applied_changes.append({
            "date": change_date,
            "change_id": change_id,
            "member_id": member_id,
            "field": field,
            "old_value": old_value,
            "new_value": new_value
        })

    config["_applied_changes"] = applied_changes

    if rejected:
        rejected_df = pd.DataFrame(rejected, columns=["change_id", "member_id", "field", "reason"])
        rejected_df = rejected_df.sort_values("change_id").reset_index(drop=True)
    else:
        rejected_df = pd.DataFrame(columns=["change_id", "member_id", "field", "reason"])

    return members, rejected_df
