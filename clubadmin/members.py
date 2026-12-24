"""Member changes and audit log (T02) and members current + duplicates (T03)."""
from __future__ import annotations

from typing import Optional
from collections import defaultdict
import re
import unicodedata

from clubadmin.data_types import Member, Change, PrivacyRequest


def apply_member_changes(
    members: list[Member],
    changes: list[Change],
    today: str,
    privacy_requests: list[PrivacyRequest] = None,
    open_items: list = None,
    credits: list = None,
) -> tuple[list[Member], list[Change], list[dict]]:
    """Apply member changes in date/change_id order.

    Returns (members_after_changes, rejected_changes, audit_lines).
    """
    # Valid fields are all columns of members.csv except member_id
    valid_fields = {
        "first_name", "last_name", "birth_date", "street", "zip", "city",
        "email", "iban", "family_id", "status", "joined", "left"
    }

    # Build a dict of member_id -> Member for lookup
    members_dict = {m.member_id: m for m in members}

    # Filter changes: only those with date <= today
    # Sort by date, then change_id
    today_filtered = [c for c in changes if c.date <= today]
    sorted_changes = sorted(today_filtered, key=lambda c: (c.date, c.change_id))

    rejected_changes = []
    audit_lines = []

    for change in sorted_changes:
        # Check if member exists
        if change.member_id not in members_dict:
            rejected_changes.append({
                "change_id": change.change_id,
                "member_id": change.member_id,
                "field": change.field,
                "reason": "unknown_member",
            })
            continue

        # Check if field is valid
        if change.field not in valid_fields:
            rejected_changes.append({
                "change_id": change.change_id,
                "member_id": change.member_id,
                "field": change.field,
                "reason": "unknown_field",
            })
            continue

        member = members_dict[change.member_id]
        old_value = getattr(member, change.field)

        # For all fields (including status), just set the new value
        # The spec says for status: "the old status applies until the day before"
        # Since we apply in date order, the last status change before today is effective
        setattr(member, change.field, change.new_value)

        audit_lines.append({
            "date": change.date,
            "change_id": change.change_id,
            "member_id": change.member_id,
            "field": change.field,
            "old_value": old_value,
            "new_value": change.new_value,
        })

    # Process privacy requests for deletions (R-91)
    # After all member changes have been applied, process privacy requests
    # Deletions come after regular changes in the audit log
    if privacy_requests:
        # Sort privacy requests by date, then request_id
        sorted_requests = sorted(privacy_requests, key=lambda r: (r.date, r.request_id))
        
        # Build sets for quick lookup of open items and credits
        open_item_member_ids = set()
        if open_items:
            for oi in open_items:
                if oi.amount_open > 0:
                    open_item_member_ids.add(oi.member_id)
        
        credit_member_ids = set()
        if credits:
            for c in credits:
                if c.amount > 0:
                    credit_member_ids.add(c.member_id)
        
        for req in sorted_requests:
            if req.request_type != "delete":
                continue
            
            member_id = req.member_id
            if member_id not in members_dict:
                # Unknown member - skip (no audit line needed for unknown)
                continue
            
            member = members_dict[member_id]
            
            # R-91: Delete only if member has left and no open items/credits
            if member.left == "" or member.left > req.date:
                # Member not left or left date is after request date - refuse
                continue
            
            # Check for open items or credits
            if member_id in open_item_member_ids or member_id in credit_member_ids:
                # Has open items or credits - refuse
                continue
            
            # Anonymize the member (R-91)
            members_dict[member_id] = anonymize_member(member)
            
            # Add audit line for deletion (R-13, F-04)
            audit_lines.append({
                "date": req.date,
                "change_id": req.request_id,
                "member_id": member_id,
                "field": "*",
                "old_value": "",
                "new_value": "deleted",
            })

    return list(members_dict.values()), rejected_changes, audit_lines


def anonymize_member(member: Member) -> Member:
    """Anonymize a deleted member (R-91)."""
    from dataclasses import replace
    return replace(
        member,
        first_name="deleted",
        last_name="",
        street="",
        zip="",
        city="",
        email="",
        iban="",
    )


def normalize_name(name: str) -> str:
    """Normalize a name for comparison (R-11)."""
    # Replace special characters
    name = name.lower()
    name = name.replace("\u00e4", "ae")
    name = name.replace("\u00f6", "oe")
    name = name.replace("\u00fc", "ue")
    name = name.replace("\u00df", "ss")

    # Remove accents
    name = unicodedata.normalize("NFD", name)
    name = "".join(c for c in name if unicodedata.category(c) != "Mn")

    # Replace every character except a-z with a space
    name = re.sub(r"[^a-z]", " ", name)

    # Collapse spaces and strip
    name = re.sub(r"\s+", " ", name).strip()

    return name


def find_duplicates(members: list[Member]) -> list[dict]:
    """Find probable duplicates (R-12).

    Returns list of dicts with member_id_a, member_id_b, reason.
    """
    from difflib import SequenceMatcher

    # Group members by email (case-insensitive)
    email_groups = defaultdict(list)
    for m in members:
        if m.email and m.email.strip():
            email_groups[m.email.lower()].append(m)

    # Find duplicates by email
    email_dupes = set()
    for email, group in email_groups.items():
        if len(group) > 1:
            for i in range(len(group)):
                for j in range(i + 1, len(group)):
                    a, b = group[i].member_id, group[j].member_id
                    if a > b:
                        a, b = b, a
                    email_dupes.add((a, b))

    # Find duplicates by name and birth date
    name_birth_groups = defaultdict(list)
    for m in members:
        if m.birth_date and m.birth_date.strip():
            norm_name = normalize_name(m.first_name + " " + m.last_name)
            name_birth_groups[(m.birth_date, norm_name)].append(m)

    name_dupes = set()
    for key, group in name_birth_groups.items():
        if len(group) > 1:
            for i in range(len(group)):
                for j in range(i + 1, len(group)):
                    a, b = group[i].member_id, group[j].member_id
                    if a > b:
                        a, b = b, a
                    name_dupes.add((a, b))

    # Combine: email wins if both apply
    results = []
    all_pairs = set()
    for a, b in email_dupes:
        all_pairs.add((a, b, "email"))
    for a, b in name_dupes:
        if (a, b) not in email_dupes:
            all_pairs.add((a, b, "name_birth"))

    for a, b, reason in all_pairs:
        results.append({
            "member_id_a": a,
            "member_id_b": b,
            "reason": reason,
        })

    results.sort(key=lambda x: (x["member_id_a"], x["member_id_b"]))
    return results
