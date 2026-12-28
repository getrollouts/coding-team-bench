"""Audit log (T05).

Produces F-04: audit.csv with every applied change and deletion.
"""


def generate_audit(applied_changes, deletions):
    """Generate the audit log.

    Args:
        applied_changes: List of dicts with keys date, change_id, member_id, field, old_value, new_value
        deletions: List of dicts with keys date, request_id, member_id (for deleted members)

    Returns:
        List of audit rows sorted by order of application, followed by deletions.
        Each row has keys: date, change_id, member_id, field, old_value, new_value

    Rules:
        R-13: Every applied change produces one audit line.
        Deletions: date=request date, change_id=request_id, field='*',
                   old_value='', new_value='deleted'
    """
    raise NotImplementedError
