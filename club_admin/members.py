"""Member management: applying changes, duplicate detection, anonymisation.

Tickets: T02 (apply changes), T03 (members_current), T04 (duplicates).

All business logic is implemented by the respective ticket developers.
This module provides the function signatures and stubs.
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

    Implemented by: T02
    """
    # Save original status for each member before any changes are applied
    for member in members:
        member._original_status = member.status

    # Build a lookup of member_id -> index
    member_map = {m.member_id: idx for idx, m in enumerate(members)}

    # Valid fields (all member columns except member_id)
    valid_fields = set(MEMBER_COLUMNS) - {'member_id'}

    # Sort changes by date, then change_id
    sorted_changes = sorted(changes, key=lambda c: (c.date, c.change_id))

    # Filter changes with date <= today
    eligible_changes = [c for c in sorted_changes if c.date <= today]

    rejected = []
    audit_entries = []

    # Process changes in order, applying to members
    for change in eligible_changes:
        member_id = change.member_id
        field = change.field
        new_value = change.new_value
        change_date = change.date
        change_id = change.change_id

        # Check if member exists
        if member_id not in member_map:
            rejected.append(RejectedChange(
                change_id=change_id,
                member_id=member_id,
                field=field,
                reason='unknown_member'
            ))
            continue

        # Check if field is valid
        if field not in valid_fields:
            rejected.append(RejectedChange(
                change_id=change_id,
                member_id=member_id,
                field=field,
                reason='unknown_field'
            ))
            continue

        idx = member_map[member_id]
        member = members[idx]

        # Get old value
        old_value = getattr(member, field)

        # Apply the change
        setattr(member, field, new_value)

        # Record audit entry
        audit_entries.append(AuditEntry(
            date=change_date,
            change_id=change_id,
            member_id=member_id,
            field=field,
            old_value=old_value,
            new_value=new_value
        ))

    return members, rejected, audit_entries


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

    Implemented by: T04
    """
    duplicates = []
    n = len(members)

    for i in range(n):
        for j in range(i + 1, n):
            m1 = members[i]
            m2 = members[j]

            # Ensure member_id_a < member_id_b
            if m1.member_id >= m2.member_id:
                m1, m2 = m2, m1

            # Check condition (a): same email (case-insensitive, not empty)
            # R-12: "same email (case-insensitive, not empty)"
            # No stripping - compare as-is per spec
            email1 = m1.email
            email2 = m2.email
            # Not empty means the string itself is non-empty (not just whitespace)
            has_email_dup = (email1 and email2 and
                           email1.strip() and email2.strip() and
                           email1.lower() == email2.lower())

            # Check condition (b): same birth date AND normalized name distance <= 2
            has_name_dup = False
            if m1.birth_date == m2.birth_date:
                name1 = normalize_name(f"{m1.first_name} {m1.last_name}")
                name2 = normalize_name(f"{m2.first_name} {m2.last_name}")
                dist = levenshtein_distance(name1, name2)
                has_name_dup = dist <= 2

            # Determine if this is a duplicate pair
            if has_email_dup or has_name_dup:
                # 'email' reason wins if both conditions apply
                reason = 'email' if has_email_dup else 'name_birth'
                duplicates.append(Duplicate(
                    member_id_a=m1.member_id,
                    member_id_b=m2.member_id,
                    reason=reason
                ))

    # Sort by member_id_a then member_id_b
    duplicates.sort(key=lambda d: (d.member_id_a, d.member_id_b))
    return duplicates


def anonymise_deleted(
    members: List[Member],
    deleted_ids: List[str],
) -> List[Member]:
    """Anonymise deleted members: first_name='deleted', other fields empty.

    According to R-91: For deleted members, anonymise:
    - first_name = 'deleted'
    - last_name, street, zip, city, email, iban are empty
    - member_id and all other fields (birth_date, family_id, status, joined, left) stay

    Args:
        members: List of members.
        deleted_ids: List of member_ids that are deleted.

    Returns:
        Updated list of members with deleted members anonymised.

    Implemented by: T03
    """
    deleted_set = set(deleted_ids)
    anonymised_members = []
    for m in members:
        if m.member_id in deleted_set:
            # Create a new Member with anonymised fields
            anonymised = Member(
                member_id=m.member_id,
                first_name='deleted',
                last_name='',
                birth_date=m.birth_date,
                street='',
                zip='',
                city='',
                email='',
                iban='',
                family_id=m.family_id,
                status=m.status,
                joined=m.joined,
                left=m.left,
            )
            anonymised_members.append(anonymised)
        else:
            anonymised_members.append(m)
    return anonymised_members


def levenshtein_distance(s1: str, s2: str) -> int:
    """Compute the Levenshtein distance between two strings.

    Args:
        s1: First string.
        s2: Second string.

    Returns:
        Integer Levenshtein distance.
    """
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
) -> Tuple[List[Member], List[RejectedChange], List[AuditEntry], List[Duplicate]]:
    """Full member processing pipeline.

    Args:
        members: Original member list (will be modified in place).
        changes: Change requests.
        today: Today's date.

    Returns:
        Tuple of (current_members, rejected_changes, audit_entries, duplicates).
    """
    current_members, rejected, audit = apply_changes(members, changes, today)
    try:
        duplicates = detect_duplicates(current_members)
    except NotImplementedError:
        duplicates = []
    return current_members, rejected, audit, duplicates
