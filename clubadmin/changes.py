"""
Member change processing (T02).

Implements R-10: Applying changes to the member list.
"""

# Valid fields that can be changed (columns of members.csv except member_id)
VALID_FIELDS = {
    "first_name", "last_name", "birth_date", "street", "zip", "city",
    "email", "iban", "family_id", "status", "joined", "left"
}


def _change_id_sort_key(change_id):
    """Sort key for change_id: numeric if all digits, else string.

    Per R-03: an id that consists only of digits is compared as a number,
    any other id as text.
    """
    if change_id.isdigit():
        return (0, int(change_id))
    else:
        return (1, change_id)


def apply_changes(members, changes, config):
    """Apply member changes to the member list.

    Args:
        members: List of member dicts from members.csv
        changes: List of change dicts from member_changes.csv
        config: Config dict from config.json

    Returns:
        Tuple of (updated_members, rejected_changes, applied_changes)
        - updated_members: List of member dicts after applying valid changes
        - rejected_changes: List of dicts with keys change_id, member_id, field, reason
        - applied_changes: List of dicts with keys date, change_id, member_id, field, old_value, new_value

    Rules:
        R-10: Changes with date <= today are applied; later changes are ignored.
              Changes are applied in order of date, then change_id.
              field=status changes the status from date on.
              For other fields only the value after all changes counts.
              field=left sets the leaving date.
              Empty new_value clears the field.
              Unknown member -> reason=unknown_member
              Unknown field (or member_id) -> reason=unknown_field
    """
    today = config.get("today", "")

    # Make a copy of members so we don't modify the original
    members = [dict(m) for m in members]

    # Build a lookup for member_id -> index
    member_by_id = {m["member_id"]: i for i, m in enumerate(members)}

    rejected_changes = []
    applied_changes = []

    # Sort by date, then change_id (numeric if all digits, else string)
    sorted_changes = sorted(changes, key=lambda c: (c["date"], _change_id_sort_key(c["change_id"])))

    for change in sorted_changes:
        change_id = change["change_id"]
        change_date = change["date"]
        member_id = change["member_id"]
        field = change["field"]
        new_value = change["new_value"]

        # Check if the change date is <= today
        if change_date > today:
            # Later changes are ignored - they appear nowhere
            continue

        # Check if member exists
        if member_id not in member_by_id:
            rejected_changes.append({
                "change_id": change_id,
                "member_id": member_id,
                "field": field,
                "reason": "unknown_member"
            })
            continue

        # Check if field is valid
        if field not in VALID_FIELDS:
            rejected_changes.append({
                "change_id": change_id,
                "member_id": member_id,
                "field": field,
                "reason": "unknown_field"
            })
            continue

        # Get the old value
        idx = member_by_id[member_id]
        old_value = members[idx].get(field, "")

        # Handle status specially: changes status from date on
        if field == "status":
            # For status, we track all status changes
            if "_status_changes" not in members[idx]:
                members[idx]["_status_changes"] = []
            members[idx]["_status_changes"].append((change_date, change_id, new_value, old_value))

            # Apply the status change immediately (will be finalized at the end)
            members[idx][field] = new_value

            applied_changes.append({
                "date": change_date,
                "change_id": change_id,
                "member_id": member_id,
                "field": field,
                "old_value": old_value,
                "new_value": new_value
            })
        else:
            # For other fields, just apply the change
            members[idx][field] = new_value

            applied_changes.append({
                "date": change_date,
                "change_id": change_id,
                "member_id": member_id,
                "field": field,
                "old_value": old_value,
                "new_value": new_value
            })

    # After applying all changes, finalize the effective status for each member
    # The status is the one from the latest change (date, change_id order)
    for m in members:
        if "_status_changes" in m:
            status_changes = m["_status_changes"]
            # Sort by date, then change_id to find the latest
            status_changes.sort(key=lambda x: (x[0], _change_id_sort_key(x[1])))
            if status_changes:
                effective_status = status_changes[-1][2]
                m["status"] = effective_status
            del m["_status_changes"]

    return members, rejected_changes, applied_changes
