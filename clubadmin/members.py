"""Member processing module (T02, T03)."""
from __future__ import annotations
import re
from typing import Optional
from .data_types import Member, MemberChange, RejectedChange, AuditEntry, Duplicate


def _sort_key_for_change_id(change_id: str):
    """Return a sort key for change_id: numeric if all digits, else string."""
    if change_id.isdigit():
        return (0, int(change_id))
    return (1, change_id)


def apply_member_changes(
    members: list[Member],
    changes: list[MemberChange],
    today: str,
) -> tuple[list[Member], list[RejectedChange], list[AuditEntry]]:
    """Apply member changes (R-10) and detect rejected changes (F-03).

    Args:
        members: List of members from members.csv.
        changes: List of member changes from member_changes.csv.
        today: Today's date as YYYY-MM-DD.

    Returns:
        Tuple of (updated_members, rejected_changes, audit_entries).
    """
    # Build a mutable copy of members
    members_dict = {}
    for m in members:
        members_dict[m.member_id] = {
            "member_id": m.member_id,
            "first_name": m.first_name,
            "last_name": m.last_name,
            "birth_date": m.birth_date,
            "street": m.street,
            "zip": m.zip,
            "city": m.city,
            "email": m.email,
            "iban": m.iban,
            "family_id": m.family_id,
            "status": m.status,
            "joined": m.joined,
            "left": m.left,
        }

    # Valid fields (all columns of members.csv except member_id)
    valid_fields = {
        "first_name", "last_name", "birth_date", "street", "zip", "city",
        "email", "iban", "family_id", "status", "joined", "left"
    }

    # Filter changes with date <= today and sort by date, then change_id
    applicable_changes = [c for c in changes if c.date <= today]
    applicable_changes.sort(key=lambda c: (c.date, _sort_key_for_change_id(c.change_id)))

    rejected_changes: list[RejectedChange] = []
    audit_entries: list[AuditEntry] = []

    for change in applicable_changes:
        member_id = change.member_id
        field = change.field
        new_value = change.new_value

        # Check if member exists
        if member_id not in members_dict:
            rejected_changes.append(RejectedChange(
                change_id=change.change_id,
                member_id=member_id,
                field=field,
                reason="unknown_member",
            ))
            continue

        # Check if field is valid
        if field not in valid_fields:
            rejected_changes.append(RejectedChange(
                change_id=change.change_id,
                member_id=member_id,
                field=field,
                reason="unknown_field",
            ))
            continue

        # Get old value for audit
        old_value = members_dict[member_id][field]

        # Apply the change (update the value)
        members_dict[member_id][field] = new_value

        # Create audit entry
        audit_entries.append(AuditEntry(
            date=change.date,
            change_id=change.change_id,
            member_id=member_id,
            field=field,
            old_value=old_value,
            new_value=new_value,
        ))

    # Convert back to Member objects
    updated_members = []
    for m in members:
        d = members_dict[m.member_id]
        updated_members.append(Member(
            member_id=d["member_id"],
            first_name=d["first_name"],
            last_name=d["last_name"],
            birth_date=d["birth_date"],
            street=d["street"],
            zip=d["zip"],
            city=d["city"],
            email=d["email"],
            iban=d["iban"],
            family_id=d["family_id"],
            status=d["status"],
            joined=d["joined"],
            left=d["left"],
        ))

    # Ensure output is sorted by member_id ascending (F-01 requirement)
    updated_members.sort(key=lambda m: m.member_id)

    return updated_members, rejected_changes, audit_entries


def detect_duplicates(members: list[Member]) -> list[Duplicate]:
    """Detect probable duplicate members (R-12, F-02).

    Two members are probable duplicates if:
    (a) they have the same email (case-insensitive, not empty), or
    (b) the same birth date and the Levenshtein distance between their
        normalised "first_name last_name" is at most 2.

    Args:
        members: List of members (after applying changes).

    Returns:
        List of duplicate pairs.
    """
    duplicates: list[Duplicate] = []

    # Build index by email (case-insensitive, not empty)
    email_index: dict[str, list[int]] = {}
    for i, m in enumerate(members):
        email = m.email.strip()
        if email:  # not empty
            email_lower = email.lower()
            if email_lower not in email_index:
                email_index[email_lower] = []
            email_index[email_lower].append(i)

    # Build index by birth date (including empty birth dates)
    birth_date_index: dict[str, list[int]] = {}
    for i, m in enumerate(members):
        bd = m.birth_date
        # Include empty birth dates - "same birth date" includes empty == empty
        if bd not in birth_date_index:
            birth_date_index[bd] = []
        birth_date_index[bd].append(i)

    # Track duplicate pairs already added (by member_id pair)
    seen_pairs: set[tuple[str, str]] = set()

    # Check email duplicates
    for email_lower, indices in email_index.items():
        if len(indices) < 2:
            continue
        for i in range(len(indices)):
            for j in range(i + 1, len(indices)):
                mi = members[indices[i]]
                mj = members[indices[j]]
                a, b = sorted([mi.member_id, mj.member_id])
                pair = (a, b)
                if pair not in seen_pairs:
                    seen_pairs.add(pair)
                    duplicates.append(Duplicate(
                        member_id_a=a,
                        member_id_b=b,
                        reason="email",
                    ))

    # Check name_birth duplicates
    for birth_date, indices in birth_date_index.items():
        if len(indices) < 2:
            continue
        for i in range(len(indices)):
            for j in range(i + 1, len(indices)):
                mi = members[indices[i]]
                mj = members[indices[j]]
                a, b = sorted([mi.member_id, mj.member_id])
                pair = (a, b)
                if pair in seen_pairs:
                    # Already a duplicate (email), skip or update reason
                    # 'email' wins if both apply, so keep existing
                    continue
                # Check Levenshtein distance of normalized names
                name_a = normalize_name(f"{mi.first_name} {mi.last_name}")
                name_b = normalize_name(f"{mj.first_name} {mj.last_name}")
                dist = levenshtein_distance(name_a, name_b)
                if dist <= 2:
                    seen_pairs.add(pair)
                    duplicates.append(Duplicate(
                        member_id_a=a,
                        member_id_b=b,
                        reason="name_birth",
                    ))

    # Sort by member_id_a, member_id_b
    duplicates.sort(key=lambda d: (d.member_id_a, d.member_id_b))
    return duplicates


def normalize_name(name: str) -> str:
    """Normalize a name for comparison (R-11).

    Lower case, umlauts converted (ae/oe/ue/ss), accents removed,
    non-alphanumeric replaced by space, spaces collapsed.

    Args:
        name: The name to normalize.

    Returns:
        Normalized name string.
    """
    # Lower case
    name = name.lower()

    # Convert umlauts
    name = name.replace("ä", "ae")
    name = name.replace("ö", "oe")
    name = name.replace("ü", "ue")
    name = name.replace("ß", "ss")

    # Remove accents
    import unicodedata
    name = unicodedata.normalize("NFD", name)
    name = "".join(c for c in name if unicodedata.category(c) != "Mn")

    # Replace every character except a-z with a space
    name = re.sub(r"[^a-z]", " ", name)

    # Collapse spaces and strip
    name = re.sub(r" +", " ", name).strip()

    return name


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

    previous_row = list(range(len(s2) + 1))

    for i, c1 in enumerate(s1):
        current_row = [i + 1]
        for j, c2 in enumerate(s2):
            insertions = previous_row[j + 1] + 1
            deletions = current_row[j] + 1
            substitutions = previous_row[j] + (c1 != c2)
            current_row.append(min(insertions, deletions, substitutions))
        previous_row = current_row

    return previous_row[-1]


def anonymize_deleted_member(member: Member) -> Member:
    """Anonymize a deleted member (R-91).

    Sets first_name to 'deleted', clears other PII fields.

    Args:
        member: The member to anonymize.

    Returns:
        Anonymized member.
    """
    return Member(
        member_id=member.member_id,
        first_name="deleted",
        last_name="",
        birth_date="",
        street="",
        zip="",
        city="",
        email="",
        iban="",
        family_id=member.family_id,
        status=member.status,
        joined=member.joined,
        left=member.left,
    )
