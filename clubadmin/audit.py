"""Audit log (T05).

Produces F-04: audit.csv with every applied change and deletion.
"""


def generate_audit(applied_changes, deletions):
    """Generate the audit log.

    Args:
        applied_changes: List of dicts with keys date, change_id, member_id,
            field, old_value, new_value (in the order the changes were applied)
        deletions: List of dicts with keys date, request_id, member_id
            (for deleted members, as per R-91)

    Returns:
        List of audit rows sorted by order of application, followed by deletions.
        Each row has keys: date, change_id, member_id, field, old_value, new_value

    Rules:
        R-13: Every applied change produces one audit line.
        Deletions: date=request date, change_id=request_id, field='*',
                   old_value='', new_value='deleted'
    """
    audit_rows = []

    # Add all applied changes in the order they were applied
    for change in applied_changes:
        audit_rows.append({
            "date": change["date"],
            "change_id": change["change_id"],
            "member_id": change["member_id"],
            "field": change["field"],
            "old_value": change["old_value"],
            "new_value": change["new_value"],
        })

    # Add deletions after all applied changes
    for deletion in deletions:
        audit_rows.append({
            "date": deletion["date"],
            "change_id": deletion["request_id"],
            "member_id": deletion["member_id"],
            "field": "*",
            "old_value": "",
            "new_value": "deleted",
        })

    return audit_rows
