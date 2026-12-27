"""Member management module (T02, T03, T04)."""
import re
import unicodedata
from typing import List, Dict, Any, Tuple, Optional

from clubadmin.data_types import Member, MemberChange, RejectedChange, Duplicate, AuditEntry, PrivacyRequest


# Valid fields in members.csv except member_id
VALID_FIELDS = {
    "first_name", "last_name", "birth_date", "street", "zip", "city",
    "email", "iban", "family_id", "status", "joined", "left"
}


def apply_member_changes(
    members: List[Member],
    changes: List[MemberChange],
    today: str,
    privacy_requests: Optional[List[PrivacyRequest]] = None,
    open_items: Optional[List] = None,
    credits: Optional[List] = None,
) -> Tuple[List[Member], List[RejectedChange], List[AuditEntry]]:
    """Apply member changes and return (current_members, rejected_changes, audit_entries).

    Args:
        members: The original member list.
        changes: The list of changes to apply.
        today: The reference date.
        privacy_requests: Optional list of privacy requests to process (deletions).
        open_items: Optional list of open items (for R-91 check).
        credits: Optional list of credits (for R-91 check).

    Returns:
        A tuple of (members_current, rejected_changes, audit_entries).
    """
    # Build a dict of members by member_id for quick lookup
    members_dict = {m.member_id: m for m in members}
    member_ids = set(members_dict.keys())

    # Sort changes by date, then change_id (R-10)
    sorted_changes = sorted(changes, key=lambda c: (c.date, c.change_id))

    rejected_changes = []
    audit_entries = []

    # Track applied changes per member: dict of member_id -> list of (change, old_value, new_value)
    applied_by_member: Dict[str, List] = {mid: [] for mid in member_ids}

    for change in sorted_changes:
        # Check if date <= today
        if change.date > today:
            # Changes with date > today are ignored entirely (not applied, not listed)
            continue

        # Check if member exists
        if change.member_id not in member_ids:
            rejected_changes.append(RejectedChange(
                change_id=change.change_id,
                member_id=change.member_id,
                field=change.field,
                reason="unknown_member"
            ))
            continue

        # Check if field is valid
        if change.field not in VALID_FIELDS:
            rejected_changes.append(RejectedChange(
                change_id=change.change_id,
                member_id=change.member_id,
                field=change.field,
                reason="unknown_field"
            ))
            continue

        member = members_dict[change.member_id]
        old_value = getattr(member, change.field)

        # Apply the change
        if change.field == "status":
            # For status, the old status applies until the day before the change date
            if change.member_id not in applied_by_member:
                applied_by_member[change.member_id] = []
            applied_by_member[change.member_id].append((change, old_value, change.new_value))
            # Update the member's status to the new value (this is the latest status)
            setattr(member, change.field, change.new_value)
        elif change.field == "left":
            # field=left sets the leaving date
            if change.new_value == "":
                setattr(member, change.field, "")
            else:
                setattr(member, change.field, change.new_value)
            if change.member_id not in applied_by_member:
                applied_by_member[change.member_id] = []
            applied_by_member[change.member_id].append((change, old_value, change.new_value))
        else:
            # For all other fields, only the value after all changes counts
            if change.new_value == "":
                setattr(member, change.field, "")
            else:
                setattr(member, change.field, change.new_value)
            if change.member_id not in applied_by_member:
                applied_by_member[change.member_id] = []
            applied_by_member[change.member_id].append((change, old_value, change.new_value))

    # Generate audit entries for applied changes (in order of application)
    for member_id in applied_by_member:
        for change, old_value, new_value in applied_by_member[member_id]:
            audit_entries.append(AuditEntry(
                date=change.date,
                change_id=change.change_id,
                member_id=member_id,
                field=change.field,
                old_value=old_value,
                new_value=new_value
            ))

    # Sort audit entries by the order they were applied (date, change_id)
    audit_entries.sort(key=lambda a: (a.date, a.change_id))

    # Process privacy requests for deletions (R-91)
    # Deletions come AFTER all regular changes
    # Track deleted members to avoid duplicate audit entries
    deleted_members = set()
    if privacy_requests:
        # Process in order of date, request_id
        sorted_privacy = sorted(privacy_requests, key=lambda p: (p.date, p.request_id))
        for pr in sorted_privacy:
            if pr.type != "delete":
                continue
            if pr.member_id not in members_dict:
                continue
            # Skip if already deleted
            if pr.member_id in deleted_members:
                continue
            member = members_dict[pr.member_id]
            # Check if member has left and left <= request date
            if member.left and member.left <= pr.date:
                # R-91: Only delete if member has no open items and no credits
                can_delete = True
                if open_items is not None:
                    # Check if member has any open items with amount_open > 0
                    has_open_items = any(
                        oi.get("member_id") == member.member_id and float(oi.get("amount_open", 0)) > 0
                        for oi in open_items
                    )
                    if has_open_items:
                        can_delete = False
                if can_delete and credits is not None:
                    # Check if member has any credits with amount > 0
                    has_credits = any(
                        cr.get("member_id") == member.member_id and float(cr.get("amount", 0)) > 0
                        for cr in credits
                    )
                    if has_credits:
                        can_delete = False
                if can_delete:
                    deleted_members.add(pr.member_id)
                    # Don't anonymize here - do it in main.py after allocation
                    # _anonymize_member(member)
                    audit_entries.append(AuditEntry(
                        date=pr.date,
                        change_id=pr.request_id,
                        member_id=pr.member_id,
                        field="*",
                        old_value="",
                        new_value="deleted"
                    ))

    return members, rejected_changes, audit_entries


def _anonymize_member(member: Member) -> None:
    """Anonymize a member's personal data (R-91)."""
    member.first_name = "deleted"
    member.last_name = ""
    member.street = ""
    member.zip = ""
    member.city = ""
    member.email = ""
    member.iban = ""


def detect_duplicates(
    members: List[Member],
) -> List[Duplicate]:
    """Detect probable duplicate members.

    Args:
        members: The current member list.

    Returns:
        A list of Duplicate objects.
    """
    # Collect members with email for R-12a
    email_members = {}  # normalized email -> list of member_ids
    for m in members:
        if m.email and m.email.strip():
            norm_email = m.email.lower().strip()
            if norm_email not in email_members:
                email_members[norm_email] = []
            email_members[norm_email].append(m.member_id)

    # R-12a: Same email
    email_dupes = set()
    for norm_email, mids in email_members.items():
        if len(mids) > 1:
            for i in range(len(mids)):
                for j in range(i + 1, len(mids)):
                    a, b = sorted([mids[i], mids[j]])
                    email_dupes.add((a, b))

    # R-12b: Same birth date and Levenshtein distance <= 2
    birth_members = {}  # birth_date -> list of members
    for m in members:
        if m.birth_date and m.birth_date.strip():
            if m.birth_date not in birth_members:
                birth_members[m.birth_date] = []
            birth_members[m.birth_date].append(m)

    name_dupes = set()
    for bd, mlist in birth_members.items():
        if len(mlist) > 1:
            for i in range(len(mlist)):
                for j in range(i + 1, len(mlist)):
                    m1, m2 = mlist[i], mlist[j]
                    name1 = normalize_name(m1.first_name + " " + m1.last_name)
                    name2 = normalize_name(m2.first_name + " " + m2.last_name)
                    if levenshtein_distance(name1, name2) <= 2:
                        a, b = sorted([m1.member_id, m2.member_id])
                        name_dupes.add((a, b))

    # email wins if both apply
    all_dupes = set()
    for a, b in email_dupes:
        all_dupes.add((a, b, "email"))
    for a, b in name_dupes:
        if (a, b) not in email_dupes:
            all_dupes.add((a, b, "name_birth"))

    # Sort by member_id_a, member_id_b
    result = sorted(all_dupes, key=lambda x: (x[0], x[1]))
    return [Duplicate(member_id_a=a, member_id_b=b, reason=r) for a, b, r in result]


def normalize_name(text: str) -> str:
    """Normalize a name for comparison (R-11).

    Args:
        text: The text to normalize.

    Returns:
        The normalized text.
    """
    text = text.lower()
    # Replace special characters
    text = text.replace("\u00e4", "ae").replace("\u00f6", "oe").replace("\u00fc", "ue").replace("\u00df", "ss")
    # Remove accents
    text = unicodedata.normalize("NFD", text)
    text = "".join(c for c in text if unicodedata.category(c) != "Mn")
    # Replace non a-z with space
    text = re.sub(r"[^a-z]", " ", text)
    # Collapse spaces
    text = re.sub(r" +", " ", text).strip()
    return text


def levenshtein_distance(s1: str, s2: str) -> int:
    """Compute the Levenshtein distance between two strings.

    Args:
        s1: First string.
        s2: Second string.

    Returns:
        The Levenshtein distance.
    """
    if len(s1) < len(s2):
        return levenshtein_distance(s2, s1)

    if len(s2) == 0:
        return len(s1)

    previous_row = range(len(s2) + 1)
    for i, c1 in enumerate(s1):
        current_row = [i + 1]
        for j, c2 in enumerate(s2):
            insertions = previous_row[j + 1] + 1
            deletions = current_row[j] + 1
            substitutions = previous_row[j] + (c1 != c2)
            current_row.append(min(insertions, deletions, substitutions))
        previous_row = current_row

    return previous_row[-1]


def generate_audit_entries(
    applied_changes: List[Dict[str, str]],
    deletions: List[Dict[str, str]],
) -> List[AuditEntry]:
    """Generate audit log entries from applied changes and deletions.

    Args:
        applied_changes: List of applied change records.
        deletions: List of deletion records.

    Returns:
        A list of AuditEntry objects.
    """
    entries = []
    for change in applied_changes:
        entries.append(AuditEntry(
            date=change.get("date", ""),
            change_id=change.get("change_id", ""),
            member_id=change.get("member_id", ""),
            field=change.get("field", ""),
            old_value=change.get("old_value", ""),
            new_value=change.get("new_value", ""),
        ))
    for deletion in deletions:
        entries.append(AuditEntry(
            date=deletion.get("date", ""),
            change_id=deletion.get("request_id", ""),
            member_id=deletion.get("member_id", ""),
            field="*",
            old_value="",
            new_value="deleted",
        ))
    return entries
