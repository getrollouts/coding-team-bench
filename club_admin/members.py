"""Module T02/T03: Member changes and duplicate detection.

Implements:
- apply_member_changes: Section 3, R-10, R-13
- detect_duplicates: R-11, R-12
"""
from __future__ import annotations

import re
import unicodedata
from collections import defaultdict

from club_admin.models import (
    AuditEntry,
    Duplicate,
    Member,
    MemberChange,
    RejectedChange,
)


def _normalize(text: str) -> str:
    """Normalize text per R-11: lower case, umlauts expanded, accents removed,
    non a-z replaced by space, spaces collapsed, no leading/trailing space."""
    # Replace umlauts
    text = text.replace("ä", "ae").replace("ö", "oe").replace("ü", "ue").replace("ß", "ss")
    # Remove accents
    text = unicodedata.normalize("NFD", text)
    text = "".join(c for c in text if unicodedata.category(c) != "Mn")
    # Lower case
    text = text.lower()
    # Replace every character except a-z with space
    text = re.sub(r"[^a-z]", " ", text)
    # Collapse spaces
    text = re.sub(r" +", " ", text)
    # Strip
    text = text.strip()
    return text


def apply_member_changes(
    members: list[Member],
    changes: list[MemberChange],
    today: str,
) -> tuple[list[Member], list[RejectedChange], list[AuditEntry]]:
    """Apply member changes and produce current member list.
    
    R-10: Changes with date <= today are applied. Changes are applied in order
    of date, then change_id. field=status changes from date on. For other fields,
    only the final value after all changes counts. Empty new_value clears the field.
    Unknown member -> rejected with reason unknown_member.
    Unknown field or field=member_id -> rejected with reason unknown_field.
    """
    # Valid fields are all columns of members.csv except member_id
    valid_fields = {
        "first_name", "last_name", "birth_date", "street", "zip", "city",
        "email", "iban", "family_id", "status", "joined", "left"
    }
    
    # Build a dict of member_id -> index for quick lookup
    member_map = {m.member_id: i for i, m in enumerate(members)}
    
    # Filter changes: only those with date <= today, sorted by date then change_id
    valid_changes = [c for c in changes if c.date <= today]
    # Sort by date, then change_id (change_id that consists only of digits compared as number)
    def change_sort_key(c):
        cid = c.change_id
        if cid.isdigit():
            return (c.date, int(cid))
        return (c.date, cid)
    valid_changes.sort(key=change_sort_key)
    
    # Track which fields have been changed for each member (for non-status fields)
    # We'll apply changes to copies of members
    current_members = [Member(
        member_id=m.member_id,
        first_name=m.first_name,
        last_name=m.last_name,
        birth_date=m.birth_date,
        street=m.street,
        zip=m.zip,
        city=m.city,
        email=m.email,
        iban=m.iban,
        family_id=m.family_id,
        status=m.status,
        joined=m.joined,
        left=m.left,
    ) for m in members]
    
    rejected: list[RejectedChange] = []
    audit: list[AuditEntry] = []
    
    # For status changes, we need to track when the status changed
    # For each member, track status history
    # status_changes[member_id] = list of (date, old_status, new_status)
    status_changes: dict[str, list[tuple[str, str, str]]] = defaultdict(list)
    
    # For non-status fields, track the final value
    # field_changes[member_id] = {field: (old_value, new_value)}
    field_changes: dict[str, dict[str, tuple[str, str]]] = defaultdict(dict)
    
    # First pass: identify all changes and their effects
    applied_changes: list[tuple[MemberChange, str, str]] = []  # (change, old_value, new_value)
    
    for change in valid_changes:
        member_id = change.member_id
        field = change.field
        new_value = change.new_value
        
        if member_id not in member_map:
            rejected.append(RejectedChange(
                change_id=change.change_id,
                member_id=member_id,
                field=field,
                reason="unknown_member",
            ))
            continue
        
        if field not in valid_fields or field == "member_id":
            rejected.append(RejectedChange(
                change_id=change.change_id,
                member_id=member_id,
                field=field,
                reason="unknown_field",
            ))
            continue
        
        idx = member_map[member_id]
        member = current_members[idx]
        old_value = getattr(member, field)
        
        if field == "status":
            # Status changes from date on; old status applies until day before
            status_changes[member_id].append((change.date, old_value, new_value))
            # Update the member's status from this date forward
            member.status = new_value
            applied_changes.append((change, old_value, new_value))
        elif field == "left":
            # Setting the leaving date
            member.left = new_value
            applied_changes.append((change, old_value, new_value))
        else:
            # For other fields, only the final value counts
            # Update directly
            setattr(member, field, new_value)
            applied_changes.append((change, old_value, new_value))
    
    # Second pass: for status, we need to determine the correct status for each date
    # Since we need the member as of today, we need to find what status they have on today
    # But we also need to handle the case where multiple status changes exist
    # Actually, the current_members already have the final status applied sequentially,
    # which is correct for the "current" view. But we need to be careful about the
    # old_value in audit entries.
    
    # For audit entries, we need the old_value at the time of each change
    # Let's redo this more carefully
    
    # Reset and redo
    current_members = [Member(
        member_id=m.member_id,
        first_name=m.first_name,
        last_name=m.last_name,
        birth_date=m.birth_date,
        street=m.street,
        zip=m.zip,
        city=m.city,
        email=m.email,
        iban=m.iban,
        family_id=m.family_id,
        status=m.status,
        joined=m.joined,
        left=m.left,
    ) for m in members]
    
    rejected = []
    audit = []
    status_changes = defaultdict(list)
    
    for change in valid_changes:
        member_id = change.member_id
        field = change.field
        new_value = change.new_value
        
        if member_id not in member_map:
            rejected.append(RejectedChange(
                change_id=change.change_id,
                member_id=member_id,
                field=field,
                reason="unknown_member",
            ))
            continue
        
        if field not in valid_fields or field == "member_id":
            rejected.append(RejectedChange(
                change_id=change.change_id,
                member_id=member_id,
                field=field,
                reason="unknown_field",
            ))
            continue
        
        idx = member_map[member_id]
        member = current_members[idx]
        old_value = getattr(member, field)
        
        if field == "status":
            # Record the status change for later
            status_changes[member_id].append((change.date, old_value, new_value))
            # Update the member's status (for sequential application)
            member.status = new_value
        else:
            setattr(member, field, new_value)
        
        audit.append(AuditEntry(
            date=change.date,
            change_id=change.change_id,
            member_id=member_id,
            field=field,
            old_value=old_value,
            new_value=new_value,
        ))
    
    # Now we need to handle the "as of today" view for status
    # For each member, find the status that applies on today
    # Status changes: find the latest change with date <= today
    for member in current_members:
        mid = member.member_id
        if mid in status_changes:
            # Find the latest status change
            latest_date = ""
            latest_status = member.status
            for ch_date, old_s, new_s in status_changes[mid]:
                if ch_date <= today and ch_date >= latest_date:
                    latest_date = ch_date
                    latest_status = new_s
            member.status = latest_status
    
    return current_members, rejected, audit


def detect_duplicates(members: list[Member]) -> list[Duplicate]:
    """Detect duplicate members per R-11, R-12.
    
    Two members are probable duplicates if:
    (a) same email (case-insensitive, not empty), or
    (b) same birth date and Levenshtein distance between normalised
        "first_name last_name" is at most 2.
    
    email wins if both apply.
    member_id_a < member_id_b.
    Sorted by member_id_a, member_id_b.
    """
    # Group by email
    email_groups: dict[str, list[int]] = defaultdict(list)
    for i, m in enumerate(members):
        if m.email and m.email.strip():
            email_groups[m.email.lower()] = email_groups.get(m.email.lower(), [])
            email_groups[m.email.lower()].append(i)
    
    # Group by birth_date
    birth_groups: dict[str, list[int]] = defaultdict(list)
    for i, m in enumerate(members):
        birth_groups[m.birth_date].append(i)
    
    duplicates: list[tuple[int, int, str]] = []  # (idx_a, idx_b, reason)
    seen_pairs: set[tuple[str, str]] = set()
    
    # Check email duplicates
    for email, indices in email_groups.items():
        if len(indices) < 2:
            continue
        # Sort indices by member_id
        sorted_indices = sorted(indices, key=lambda i: members[i].member_id)
        for i in range(len(sorted_indices)):
            for j in range(i + 1, len(sorted_indices)):
                a, b = sorted_indices[i], sorted_indices[j]
                id_a, id_b = members[a].member_id, members[b].member_id
                if id_a > id_b:
                    id_a, id_b = id_b, id_a
                pair = (id_a, id_b)
                if pair not in seen_pairs:
                    seen_pairs.add(pair)
                    duplicates.append((a, b, "email"))
    
    # Check name+birth duplicates
    for birth_date, indices in birth_groups.items():
        if len(indices) < 2:
            continue
        # Sort by member_id
        sorted_indices = sorted(indices, key=lambda i: members[i].member_id)
        for i in range(len(sorted_indices)):
            for j in range(i + 1, len(sorted_indices)):
                a, b = sorted_indices[i], sorted_indices[j]
                id_a, id_b = members[a].member_id, members[b].member_id
                if id_a > id_b:
                    id_a, id_b = id_b, id_a
                pair = (id_a, id_b)
                if pair in seen_pairs:
                    continue
                # Check Levenshtein distance
                name_a = _normalize(members[a].first_name + " " + members[a].last_name)
                name_b = _normalize(members[b].first_name + " " + members[b].last_name)
                if _levenshtein(name_a, name_b) <= 2:
                    seen_pairs.add(pair)
                    duplicates.append((a, b, "name_birth"))
    
    # Convert to Duplicate objects, sorted by member_id_a, member_id_b
    result: list[Duplicate] = []
    for a, b, reason in duplicates:
        id_a, id_b = members[a].member_id, members[b].member_id
        if id_a > id_b:
            id_a, id_b = id_b, id_a
        result.append(Duplicate(member_id_a=id_a, member_id_b=id_b, reason=reason))
    
    # Sort by member_id_a, then member_id_b
    result.sort(key=lambda d: (d.member_id_a, d.member_id_b))
    return result


def _levenshtein(s1: str, s2: str) -> int:
    """Compute Levenshtein distance between two strings."""
    if len(s1) < len(s2):
        return _levenshtein(s2, s1)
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
