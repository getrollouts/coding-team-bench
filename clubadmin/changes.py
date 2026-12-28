"""Member change processing (T02).

Implements R-10: Applying changes to the member list.
"""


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
    raise NotImplementedError
