"""Member changes processing (T02).

Implements R-10: Apply member changes.
"""
import pandas as pd


# Valid fields for member changes (columns of members.csv except member_id)
VALID_FIELDS = [
    "first_name", "last_name", "birth_date", "street", "zip", "city",
    "email", "iban", "family_id", "status", "joined", "left"
]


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
    # Handle None inputs gracefully
    if members_df is None or changes_df is None:
        raise NotImplementedError("apply_changes not yet fully implemented")

    # Make a copy of members to avoid modifying the original
    members = members_df.copy()

    # Build a rejected changes list
    rejected = []

    # Track applied changes for audit (date, change_id, member_id, field, old_value, new_value)
    applied_changes = []

    # If no changes, return early
    if changes_df.empty:
        rejected_df = pd.DataFrame(columns=["change_id", "member_id", "field", "reason"])
        return members, rejected_df

    # Filter changes with date <= today
    # Sort by date, then change_id
    changes = changes_df.copy()
    changes["date"] = pd.to_datetime(changes["date"])
    today_dt = pd.to_datetime(today)

    # Only keep changes with date <= today
    valid_changes = changes[changes["date"] <= today_dt].copy()
    valid_changes["date"] = valid_changes["date"].dt.strftime("%Y-%m-%d")

    # Sort by date, then change_id
    valid_changes = valid_changes.sort_values(["date", "change_id"]).reset_index(drop=True)

    # Process each change in order
    for _, change in valid_changes.iterrows():
        change_id = str(change["change_id"])
        change_date = str(change["date"])
        member_id = str(change["member_id"])
        field = str(change["field"])
        new_value = str(change["new_value"]) if pd.notna(change["new_value"]) else ""

        # Check if member_id is valid (M followed by 4 digits)
        if not (member_id.startswith("M") and len(member_id) == 5 and member_id[1:].isdigit()):
            rejected.append({
                "change_id": change_id,
                "member_id": member_id,
                "field": field,
                "reason": "unknown_member"
            })
            continue

        # Check if member exists (exact match)
        if member_id not in members["member_id"].values:
            rejected.append({
                "change_id": change_id,
                "member_id": member_id,
                "field": field,
                "reason": "unknown_member"
            })
            continue

        # Check if field is valid
        if field not in VALID_FIELDS:
            rejected.append({
                "change_id": change_id,
                "member_id": member_id,
                "field": field,
                "reason": "unknown_field"
            })
            continue

        # Get old value for audit
        old_value = members.loc[members["member_id"] == member_id, field].values[0]

        # Apply the change
        if field == "status":
            # For status, the change applies from the change date onwards
            members.loc[members["member_id"] == member_id, "status"] = new_value
        elif field == "left":
            # Sets the leaving date
            members.loc[members["member_id"] == member_id, "left"] = new_value
        else:
            # For all other fields, only the value after all changes counts
            members.loc[members["member_id"] == member_id, field] = new_value

        # Record the applied change for audit
        applied_changes.append({
            "date": change_date,
            "change_id": change_id,
            "member_id": member_id,
            "field": field,
            "old_value": old_value,
            "new_value": new_value
        })

    # Store applied changes in config for audit module
    config["_applied_changes"] = applied_changes

    # Create rejected changes DataFrame
    if rejected:
        rejected_df = pd.DataFrame(rejected, columns=["change_id", "member_id", "field", "reason"])
    else:
        rejected_df = pd.DataFrame(columns=["change_id", "member_id", "field", "reason"])

    return members, rejected_df
