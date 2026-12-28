"""Members current list (T03).

Produces F-01: members_current.csv with all members as of today,
after applying changes. Deleted members are anonymised.
"""


def generate_members_current(members, deleted_members):
    """Generate the current members list.

    Args:
        members: List of member dicts after applying changes
        deleted_members: List of member_ids that have been deleted (left)

    Returns:
        List of member dicts for F-01, sorted by member_id ascending.
        Deleted members have first_name='deleted' and PII fields empty.

    Rules:
        R-02: Sorted by member_id ascending
        R-11: Normalised names for comparison
    """
    raise NotImplementedError
