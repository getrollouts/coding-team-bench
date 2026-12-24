"""Member management: applying changes, duplicate detection, anonymisation.

Tickets: T02 (apply changes), T03 (members_current), T04 (duplicates).
"""
from typing import List, Dict, Tuple, Optional
from .data_types import Member, Change, RejectedChange, AuditEntry, Duplicate
from .config import normalize_name


MEMBER_COLUMNS = [
    'member_id', 'first_name', 'last_name', 'birth_date', 'street',
    'zip', 'city', 'email', 'iban', 'family_id', 'status', 'joined', 'left'
]


def apply_changes(
    members: List[Member],
    changes: List[Change],
    today: str,
) -> Tuple[List[Member], List[RejectedChange], List[AuditEntry]]:
    """Apply member changes according to R-10 and R-13.

    Args:
        members: List of all members (original data, will be modified in place).
        changes: List of change requests.
        today: Today's date as YYYY-MM-DD.

    Returns:
        Tuple of (updated_members, rejected_changes, audit_entries).
    """
    # Build a dict of members by member_id
    member_dict: Dict[str, Member] = {m.member_id: m for m in members}

    # Sort changes by date, then change_id
    sorted_changes = sorted(changes, key=lambda c: (c.date, c.change_id))

    rejected: List[RejectedChange] = []
    audit: List[AuditEntry] = []

    for change in sorted_changes:
        member = member_dict.get(change.member_id)

        # Check if member exists
        if member is None:
            rejected.append(RejectedChange(
                change_id=change.change_id,
                member_id=change.member_id,
                field=change.field,
                reason='unknown_member',
            ))
            continue

        # Check if field is valid
        if change.field == 'member_id' or change.field not in MEMBER_COLUMNS:
            rejected.append(RejectedChange(
                change_id=change.change_id,
                member_id=change.member_id,
                field=change.field,
                reason='unknown_field',
            ))
            continue

        # Only apply changes with date <= today
        if change.date > today:
            continue

        # Record old value
        old_value = getattr(member, change.field, '')

        # Handle field=status specially
        if change.field == 'status':
            # Status changes from the date on
            member.status = change.new_value
        elif change.field == 'left':
            # Set the leaving date
            member.left = change.new_value
        else:
            # For all other fields, only the final value after all changes counts
            setattr(member, change.field, change.new_value)

        # Record audit entry
        audit.append(AuditEntry(
            date=change.date,
            change_id=change.change_id,
            member_id=change.member_id,
            field=change.field,
            old_value=old_value,
            new_value=change.new_value,
        ))

    return list(member_dict.values()), rejected, audit


def get_status_at_date(member: Member, changes: List[Change], as_of_date: str) -> str:
    """Get the status of a member at a given date, considering status changes.

    Uses the ORIGINAL status from the member object (before apply_changes),
    and applies status changes that happened on or before as_of_date.

    Args:
        member: The original member object (before changes applied).
        changes: List of all changes (filtered to this member's status changes).
        as_of_date: The date to check.

    Returns:
        The status at the given date.
    """
    # Find status changes that happened on or before as_of_date
    status_changes = [c for c in changes if c.field == 'status' and c.date <= as_of_date]

    if status_changes:
        # Sort by date and take the last one
        status_changes.sort(key=lambda c: c.date)
        last_change = status_changes[-1]
        return last_change.new_value

    # No status change before as_of_date, return original status
    return member.status


def detect_duplicates(
    members: List[Member],
) -> List[Duplicate]:
    """Detect probable duplicates according to R-12.

    Two members are probable duplicates if:
    (a) they have the same email (case-insensitive, not empty), or
    (b) the same birth date and the Levenshtein distance between their
        normalised 'first_name last_name' is at most 2.

    Args:
        members: List of members as of today (F-01 data).

    Returns:
        List of Duplicate objects sorted by member_id_a, member_id_b.
    """
    duplicates: List[Duplicate] = []

    # Index members by normalised email
    email_index: Dict[str, List[Member]] = {}
    for m in members:
        email = m.email.strip().lower()
        if email:
            email_index.setdefault(email, []).append(m)

    # Check email duplicates
    for email, email_members in email_index.items():
        if len(email_members) < 2:
            continue
        for i in range(len(email_members)):
            for j in range(i + 1, len(email_members)):
                a, b = email_members[i], email_members[j]
                id_a, id_b = _sort_ids(a.member_id, b.member_id)
                duplicates.append(Duplicate(
                    member_id_a=id_a,
                    member_id_b=id_b,
                    reason='email',
                ))

    # Check name_birth duplicates
    for i in range(len(members)):
        for j in range(i + 1, len(members)):
            a, b = members[i], members[j]
            # Same birth date
            if a.birth_date != b.birth_date:
                continue
            # Skip if already found by email
            id_a, id_b = _sort_ids(a.member_id, b.member_id)
            already = any(
                d.member_id_a == id_a and d.member_id_b == id_b and d.reason == 'email'
                for d in duplicates
            )
            if already:
                continue
            # Check Levenshtein distance
            norm_a = normalize_name(a.first_name + ' ' + a.last_name)
            norm_b = normalize_name(b.first_name + ' ' + b.last_name)
            dist = levenshtein_distance(norm_a, norm_b)
            if dist <= 2:
                duplicates.append(Duplicate(
                    member_id_a=id_a,
                    member_id_b=id_b,
                    reason='name_birth',
                ))

    # Sort by member_id_a, member_id_b
    duplicates.sort(key=lambda d: (d.member_id_a, d.member_id_b))
    return duplicates


def anonymise_deleted(
    members: List[Member],
    deleted_ids: List[str],
) -> List[Member]:
    """Anonymise deleted members: first_name='deleted', other fields empty.

    Args:
        members: List of members.
        deleted_ids: List of member_ids that are deleted.

    Returns:
        Updated list of members.
    """
    deleted_set = set(deleted_ids)
    for m in members:
        if m.member_id in deleted_set:
            m.first_name = 'deleted'
            m.last_name = ''
            m.street = ''
            m.zip = ''
            m.city = ''
            m.email = ''
            m.iban = ''
    return members


def _sort_ids(a: str, b: str) -> Tuple[str, str]:
    """Return (smaller_id, larger_id) based on member_id comparison."""
    if a < b:
        return a, b
    return b, a


def levenshtein_distance(s1: str, s2: str) -> int:
    """Compute the Levenshtein distance between two strings."""
    if len(s1) < len(s2):
        return levenshtein_distance(s2, s1)
    if len(s2) == 0:
        return len(s1)
    prev_row = list(range(len(s2) + 1))
    for i, c1 in enumerate(s1):
        curr_row = [i + 1]
        for j, c2 in enumerate(s2):
            insertions = prev_row[j + 1] + 1
            deletions = curr_row[j] + 1
            substitutions = prev_row[j] + (c1 != c2)
            curr_row.append(min(insertions, deletions, substitutions))
        prev_row = curr_row
    return prev_row[-1]


def process_members(
    members: List[Member],
    changes: List[Change],
    today: str,
) -> Tuple[List[Member], List[RejectedChange], List[AuditEntry], List[Duplicate], List[Change]]:
    """Full member processing pipeline.

    Args:
        members: Original member list (will be modified in place).
        changes: Change requests.
        today: Today's date.

    Returns:
        Tuple of (current_members, rejected_changes, audit_entries, duplicates, original_changes).
    """
    current_members, rejected, audit = apply_changes(members, changes, today)
    duplicates = detect_duplicates(current_members)
    return current_members, rejected, audit, duplicates, changes
