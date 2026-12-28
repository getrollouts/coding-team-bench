"""Member changes application module (T02).

Implements R-10 (applying changes), R-11 (normalised names).
Produces F-01 (members_current.csv) and F-03 (rejected_changes.csv).
"""
import os
import csv
import re
import unicodedata
from typing import List, Tuple, Dict

from src.data_types import Member, MemberChange, RejectedChange, AuditLine


# Valid field names (columns of members.csv except member_id)
VALID_FIELDS = {
    "first_name", "last_name", "birth_date", "street", "zip", "city",
    "email", "iban", "family_id", "status", "joined", "left"
}


def normalize_name(name: str) -> str:
    """Normalize a name for comparison (R-11).

    Lower case, ä->ae, ö->oe, ü->ue, ß->ss, accents removed,
    non a-z replaced by space, spaces collapsed, no leading/trailing space.

    Args:
        name: The name string to normalize.

    Returns:
        The normalized name string.
    """
    s = name.lower()
    # Replace German umlauts and eszett
    s = s.replace("ä", "ae")
    s = s.replace("ö", "oe")
    s = s.replace("ü", "ue")
    s = s.replace("ß", "ss")
    # Remove accents (e.g., é -> e)
    s = unicodedata.normalize("NFD", s)
    s = "".join(c for c in s if unicodedata.category(c) != "Mn")
    # Replace every non a-z character with a space
    s = re.sub(r"[^a-z]", " ", s)
    # Collapse spaces and strip
    s = re.sub(r" +", " ", s).strip()
    return s


def levenshtein_distance(s1: str, s2: str) -> int:
    """Compute the Levenshtein distance between two strings.

    Args:
        s1: First string.
        s2: Second string.

    Returns:
        The Levenshtein distance (integer).
    """
    len1 = len(s1)
    len2 = len(s2)

    # Create a matrix
    matrix = [[0] * (len2 + 1) for _ in range(len1 + 1)]

    for i in range(len1 + 1):
        matrix[i][0] = i
    for j in range(len2 + 1):
        matrix[0][j] = j

    for i in range(1, len1 + 1):
        for j in range(1, len2 + 1):
            cost = 0 if s1[i - 1] == s2[j - 1] else 1
            matrix[i][j] = min(
                matrix[i - 1][j] + 1,      # deletion
                matrix[i][j - 1] + 1,      # insertion
                matrix[i - 1][j - 1] + cost  # substitution
            )

    return matrix[len1][len2]


def apply_changes(
    members: List[Member],
    changes: List[MemberChange],
    today: str,
) -> Tuple[List[Member], List[RejectedChange], List[AuditLine]]:
    """Apply member changes and produce outputs (R-10).

    Changes with date <= today are applied in order of date, then change_id.
    For field=status, the change takes effect from the change date.
    For other fields, only the final value counts.
    field=left sets the leaving date.
    Unknown members and unknown fields produce rejected changes.

    Args:
        members: List of original members.
        changes: List of member changes to apply.
        today: Today\'s date string (YYYY-MM-DD).

    Returns:
        Tuple of (updated members, rejected changes, audit lines).
    """
    # Build a dict of members by member_id for quick lookup
    members_dict: Dict[str, Member] = {}
    for m in members:
        members_dict[m.member_id] = m

    # Filter changes with date <= today and sort by date, then change_id
    # change_id comparison: numeric if digits only, else string
    def change_sort_key(c: MemberChange):
        if c.date.isdigit():
            return (c.date, int(c.change_id))
        return (c.date, c.change_id)

    # Filter and sort changes
    eligible_changes = [c for c in changes if c.date <= today]
    eligible_changes.sort(key=change_sort_key)

    rejected: List[RejectedChange] = []
    audit_lines: List[AuditLine] = []

    # For each member, track pending status changes (date -> new_status)
    # For status field, the change takes effect from the change date.
    # We need to process status changes in order and update the member's status
    # accordingly.
    #
    # Strategy:
    # 1. First pass: identify rejected changes and collect applied changes
    # 2. For non-status fields: only the final value matters, so apply all in order
    # 3. For status field: apply in date order, each takes effect from its date

    # Collect applied changes per member
    # For each member, we track:
    # - regular field updates (applied in order, final value wins)
    # - status changes (each takes effect from the change date)
    # - left changes (sets the leaving date)

    # We'll process changes in order and build the final state.
    # For status: we need to track the timeline. The member's status on 'today'
    # is the value from the last status change with date <= today (or original).

    # First, let's process all changes and build the final member states.
    # We need to track status changes as a timeline.

    # For each member, collect status change timeline
    member_status_timeline: Dict[str, List[Tuple[str, str]]] = {}  # member_id -> [(date, status)]

    for change in eligible_changes:
        member_id = change.member_id
        field = change.field
        new_value = change.new_value

        if member_id not in members_dict:
            # Unknown member -> rejected
            rejected.append(RejectedChange(
                change_id=change.change_id,
                member_id=member_id,
                field=field,
                reason="unknown_member"
            ))
            continue

        if field not in VALID_FIELDS:
            # Unknown field -> rejected
            rejected.append(RejectedChange(
                change_id=change.change_id,
                member_id=member_id,
                field=field,
                reason="unknown_field"
            ))
            continue

        if field == "member_id":
            # member_id is not a valid field to change
            rejected.append(RejectedChange(
                change_id=change.change_id,
                member_id=member_id,
                field=field,
                reason="unknown_field"
            ))
            continue

        member = members_dict[member_id]
        old_value = getattr(member, field)

        if field == "status":
            # Track status change timeline
            if member_id not in member_status_timeline:
                member_status_timeline[member_id] = []
            member_status_timeline[member_id].append((change.date, new_value))
            # Apply the change immediately for the final state
            audit_lines.append(AuditLine(
                date=change.date,
                change_id=change.change_id,
                member_id=member_id,
                field=field,
                old_value=old_value,
                new_value=new_value
            ))
            # Update member's status
            setattr(member, field, new_value)
        elif field == "left":
            # Sets the leaving date
            audit_lines.append(AuditLine(
                date=change.date,
                change_id=change.change_id,
                member_id=member_id,
                field=field,
                old_value=old_value,
                new_value=new_value
            ))
            setattr(member, field, new_value)
        else:
            # For other fields, only the final value counts
            # (applying in order, last one wins)
            audit_lines.append(AuditLine(
                date=change.date,
                change_id=change.change_id,
                member_id=member_id,
                field=field,
                old_value=old_value,
                new_value=new_value
            ))
            setattr(member, field, new_value)

    # Now handle status timeline: for each member, the status on 'today'
    # is determined by the last status change with date <= today.
    # But we already applied them in order, so the last one in the timeline
    # is the one that took effect. However, we need to check: if a status
    # change date > today, it was filtered out. So the remaining changes
    # are all <= today, and the last one is the current status.
    # Actually, we already applied them in order above, so the final status
    # in the member object is correct.

    # Sort rejected in processing order (they are already in order since
    # we iterate eligible_changes in order)

    # Sort audit_lines by date, then change_id
    audit_lines.sort(key=lambda a: (a.date, a.change_id))

    # Convert members dict back to list, preserving original order
    updated_members = list(members_dict.values())

    return updated_members, rejected, audit_lines


def write_members_current(members: List[Member], output_dir: str) -> None:
    """Write F-01 members_current.csv.

    Args:
        members: List of updated members.
        output_dir: Path to the output directory.
    """
    headers = [
        "member_id", "first_name", "last_name", "birth_date", "street", "zip",
        "city", "email", "iban", "family_id", "status", "joined", "left"
    ]
    rows = []
    for m in members:
        rows.append([
            m.member_id, m.first_name, m.last_name, m.birth_date, m.street,
            m.zip, m.city, m.email, m.iban, m.family_id, m.status, m.joined, m.left
        ])
    # Sort by member_id ascending
    rows.sort(key=lambda r: r[0])

    path = os.path.join(output_dir, "members_current.csv")
    with open(path, "w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(headers)
        for row in rows:
            writer.writerow(row)


def write_rejected_changes(rejected: List[RejectedChange], output_dir: str) -> None:
    """Write F-03 rejected_changes.csv.

    Args:
        rejected: List of rejected changes.
        output_dir: Path to the output directory.
    """
    headers = ["change_id", "member_id", "field", "reason"]
    rows = []
    for r in rejected:
        rows.append([r.change_id, r.member_id, r.field, r.reason])

    path = os.path.join(output_dir, "rejected_changes.csv")
    with open(path, "w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(headers)
        for row in rows:
            writer.writerow(row)
