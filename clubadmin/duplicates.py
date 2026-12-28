"""Duplicate detection (T04).

Implements R-12: Finding probable duplicate members.
"""


def find_duplicates(members):
    """Find probable duplicate members.

    Args:
        members: List of member dicts (as of today, F-01)

    Returns:
        List of dicts with keys: member_id_a, member_id_b, reason
        member_id_a < member_id_b. Sorted by member_id_a, member_id_b.
        Reason is 'email' or 'name_birth'; 'email' wins if both apply.

    Rules:
        R-11: Normalised names for comparison
        R-12: Duplicates if same email (case-insensitive, not empty),
              or same birth date and Levenshtein distance <= 2
              between normalised first_name last_name
    """
    raise NotImplementedError
