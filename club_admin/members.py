#!/usr/bin/env python3
"""T02: Member changes, current members, duplicates, rejected changes, and audit log.

Implements:
- R-10: Applying changes
- R-11: Normalised names
- R-12: Duplicates
- R-13: Audit
- F-01: members_current.csv
- F-02: duplicates.csv
- F-03: rejected_changes.csv
- F-04: audit.csv
"""

from __future__ import annotations

import re
import unicodedata
from collections import defaultdict

import pandas as pd

from club_admin.datatypes import (
    Member, MemberChange, RejectedChange, AuditEntry, DuplicatePair,
)
from club_admin.io import write_csv_file


# ---------------------------------------------------------------------------
# R-11 Normalisation
# ---------------------------------------------------------------------------

def _normalise(text: str) -> str:
    """Normalise a string per R-11 for name comparisons.
    
    - Lower case
    - ä→ae, ö→oe, ü→ue, ß→ss
    - Accents removed (é→e)
    - Every character except a-z replaced by a space
    - Spaces collapsed
    - No leading or trailing space
    """
    if not text:
        return ""
    s = str(text).lower()
    # Expand umlauts
    s = s.replace("ä", "ae").replace("ö", "oe").replace("ü", "ue")
    s = s.replace("ß", "ss")
    # Remove accents
    s = unicodedata.normalize("NFD", s)
    s = "".join(c for c in s if unicodedata.category(c) != "Mn")
    # Replace non a-z with space
    s = re.sub(r"[^a-z]", " ", s)
    # Collapse spaces, strip
    s = re.sub(r" +", " ", s).strip()
    return s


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


# ---------------------------------------------------------------------------
# R-10 Applying changes
# ---------------------------------------------------------------------------

MEMBER_COLUMNS = [
    "member_id", "first_name", "last_name", "birth_date", "street",
    "zip", "city", "email", "iban", "family_id", "status", "joined", "left",
]

VALID_FIELDS = set(MEMBER_COLUMNS) - {"member_id"}


def _safe_str(val) -> str:
    """Convert a value to string, handling NaN."""
    if val is None:
        return ""
    if isinstance(val, float) and pd.isna(val):
        return ""
    return str(val)


def _parse_member(row: pd.Series) -> Member:
    """Convert a DataFrame row to a Member object."""
    return Member(
        member_id=_safe_str(row.get("member_id", "")),
        first_name=_safe_str(row.get("first_name", "")),
        last_name=_safe_str(row.get("last_name", "")),
        birth_date=_safe_str(row.get("birth_date", "")),
        street=_safe_str(row.get("street", "")),
        zip=_safe_str(row.get("zip", "")),
        city=_safe_str(row.get("city", "")),
        email=_safe_str(row.get("email", "")),
        iban=_safe_str(row.get("iban", "")),
        family_id=_safe_str(row.get("family_id", "")),
        status=_safe_str(row.get("status", "")),
        joined=_safe_str(row.get("joined", "")),
        left=_safe_str(row.get("left", "")),
    )


def _member_to_row(m: Member) -> dict:
    """Convert a Member to a dict for CSV output."""
    return {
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


def apply_changes(data: dict) -> list:
    """Apply member changes per R-10.

    Args:
        data: Pipeline data dict with 'members', 'member_changes', 'config'.

    Returns:
        List of Member objects as of today, after applying changes.
        Also stores rejected_changes, audit entries in data.
    """
    members_df = data.get("members", pd.DataFrame())
    changes_df = data.get("member_changes", pd.DataFrame())
    config = data.get("config", {})
    today = config.get("today", "2026-12-15")
    
    members = [_parse_member(row) for _, row in members_df.iterrows()]
    members_by_id = {m.member_id: m for m in members}
    
    # Parse changes
    changes = []
    if changes_df is not None and len(changes_df) > 0:
        for _, row in changes_df.iterrows():
            changes.append(MemberChange(
                change_id=_safe_str(row.get("change_id", "")),
                date=_safe_str(row.get("date", "")),
                member_id=_safe_str(row.get("member_id", "")),
                field=_safe_str(row.get("field", "")),
                new_value=_safe_str(row.get("new_value", "")),
            ))
    
    # Filter: date <= today
    valid_changes = [c for c in changes if c.date <= today]
    
    # Sort by date then change_id
    valid_changes.sort(key=lambda c: (c.date, c.change_id))
    
    # Process changes
    rejected = []
    audit_entries = []
    
    for change in valid_changes:
        member_id = change.member_id
        field = change.field
        
        if member_id not in members_by_id:
            rejected.append(RejectedChange(
                change_id=change.change_id,
                member_id=member_id,
                field=field,
                reason="unknown_member",
            ))
            continue
        
        if field not in VALID_FIELDS:
            rejected.append(RejectedChange(
                change_id=change.change_id,
                member_id=member_id,
                field=field,
                reason="unknown_field",
            ))
            continue
        
        member = members_by_id[member_id]
        old_value = getattr(member, field)
        
        if field == "status":
            # Status changes from date on (old status applies until day before)
            setattr(member, field, change.new_value)
        elif field == "left":
            # Set leaving date
            setattr(member, field, change.new_value)
        else:
            # Other fields: final value only
            # Empty new_value clears the field
            if change.new_value == "":
                setattr(member, field, "")
            else:
                setattr(member, field, change.new_value)
        
        audit_entries.append(AuditEntry(
            date=change.date,
            change_id=change.change_id,
            member_id=member_id,
            field=field,
            old_value=old_value,
            new_value=change.new_value,
        ))
    
    # Store for later use
    data["rejected_changes"] = rejected
    data["audit_entries"] = audit_entries
    data["members_by_id"] = members_by_id
    
    return members


def find_duplicates(data: dict) -> list:
    """Find duplicate members per R-12.
    
    Args:
        data: Pipeline data dict.

    Returns:
        List of RejectedChange (for unknown members, already processed in apply_changes).
    """
    members = data.get("members_current", [])
    if not members:
        return []
    
    rejected = data.get("rejected_changes", [])
    
    # Build email index (case-insensitive, non-empty)
    email_map = defaultdict(list)
    for m in members:
        email_val = m.email
        if email_val and email_val.strip():
            email_lower = email_val.lower()
            if m.member_id not in email_map[email_lower]:
                email_map[email_lower].append(m.member_id)
    
    # Build birth_date index
    birth_map = defaultdict(list)
    for m in members:
        if m.birth_date:
            birth_map[m.birth_date].append(m)
    
    # Find duplicate pairs
    duplicates = []
    seen_pairs = set()
    
    # Email duplicates
    for email, member_ids in email_map.items():
        if len(member_ids) > 1:
            for i in range(len(member_ids)):
                for j in range(i + 1, len(member_ids)):
                    a, b = sorted([member_ids[i], member_ids[j]])
                    key = (a, b)
                    if key not in seen_pairs:
                        seen_pairs.add(key)
                        duplicates.append(DuplicatePair(
                            member_id_a=a,
                            member_id_b=b,
                            reason="email",
                        ))
    
    # Name+birth duplicates
    for birth_date, member_list in birth_map.items():
        if len(member_list) < 2:
            continue
        for i in range(len(member_list)):
            for j in range(i + 1, len(member_list)):
                m1, m2 = member_list[i], member_list[j]
                name1 = _normalise("{} {}".format(m1.first_name, m1.last_name))
                name2 = _normalise("{} {}".format(m2.first_name, m2.last_name))
                if _levenshtein(name1, name2) <= 2:
                    a, b = sorted([m1.member_id, m2.member_id])
                    key = (a, b)
                    if key not in seen_pairs:
                        seen_pairs.add(key)
                        duplicates.append(DuplicatePair(
                            member_id_a=a,
                            member_id_b=b,
                            reason="name_birth",
                        ))
    
    # Sort by member_id_a, member_id_b
    duplicates.sort(key=lambda d: (d.member_id_a, d.member_id_b))
    
    # Store duplicates
    data["duplicates"] = duplicates
    
    return rejected


def _get_privacy_deleted_members(privacy_log):
    """Get set of member IDs that were deleted via privacy requests."""
    deleted = set()
    if not privacy_log:
        return deleted
    for entry in privacy_log:
        req_type = getattr(entry, 'req_type', '')
        result = getattr(entry, 'result', '')
        member_id = getattr(entry, 'member_id', '')
        # A member is deleted if there was a delete request that succeeded
        # (result is 'done' for successful deletion, or 'deleted' for re-request)
        if req_type == "delete" and result in ("done", "deleted"):
            deleted.add(member_id)
        # Also handle legacy format where req_type is missing but result is 'deleted'
        elif req_type == '' and result == 'deleted':
            deleted.add(member_id)
    return deleted


def write_members_current(data: dict) -> None:
    """Write members_current.csv (F-01).

    Args:
        data: Pipeline data dict with 'members_current' list of Member objects.
        Also handles privacy anonymisation (R-91) if privacy requests were processed.
    """
    members = data.get("members_current", [])
    if not members:
        df = pd.DataFrame(columns=[
            "member_id", "first_name", "last_name", "birth_date",
            "street", "zip", "city", "email", "iban", "family_id",
            "status", "joined", "left",
        ])
    else:
        # Apply privacy anonymisation (R-91)
        privacy_log = data.get("privacy_log", [])
        deleted_members = _get_privacy_deleted_members(privacy_log)
        
        rows = []
        for m in members:
            row = _member_to_row(m)
            if m.member_id in deleted_members:
                # Anonymise per R-91: first_name = "deleted", other fields empty
                row["first_name"] = "deleted"
                row["last_name"] = ""
                row["street"] = ""
                row["zip"] = ""
                row["city"] = ""
                row["email"] = ""
                row["iban"] = ""
            rows.append(row)
        
        df = pd.DataFrame(rows)
    
    write_csv_file(data["output_dirs"]["output_dir"], "members_current.csv", df)


def write_rejected_changes(data: dict) -> None:
    """Write rejected_changes.csv (F-03).

    Args:
        data: Pipeline data dict with 'rejected_changes' list.
    """
    rejected = data.get("rejected_changes", [])
    if not rejected:
        df = pd.DataFrame(columns=["change_id", "member_id", "field", "reason"])
    else:
        df = pd.DataFrame([
            {"change_id": r.change_id, "member_id": r.member_id,
             "field": r.field, "reason": r.reason}
            for r in rejected
        ])
    write_csv_file(data["output_dirs"]["output_dir"], "rejected_changes.csv", df)


def write_audit(data: dict) -> None:
    """Write audit.csv (F-04).

    Args:
        data: Pipeline data dict with 'audit' list of AuditEntry.
        Also includes deletion lines for anonymised members (R-91).
    """
    audit_entries = list(data.get("audit_entries", []))
    
    # Add deletion lines for privacy requests (R-91)
    # These come after applied changes
    privacy_log = data.get("privacy_log", [])
    if privacy_log:
        for entry in privacy_log:
            req_type = entry.req_type if hasattr(entry, 'req_type') else ""
            result = entry.result if hasattr(entry, 'result') else ""
            member_id = entry.member_id if hasattr(entry, 'member_id') else ""
            date = entry.date if hasattr(entry, 'date') else ""
            request_id = entry.request_id if hasattr(entry, 'request_id') else ""
            if req_type == "delete" and result in ("done", "deleted"):
                audit_entries.append(AuditEntry(
                    date=date,
                    change_id=request_id,
                    member_id=member_id,
                    field="*",
                    old_value="",
                    new_value="deleted",
                ))
            elif req_type == "" and result == "deleted":
                # Legacy format: no req_type but result is 'deleted'
                audit_entries.append(AuditEntry(
                    date=date,
                    change_id=request_id,
                    member_id=member_id,
                    field="*",
                    old_value="",
                    new_value="deleted",
                ))
    
    if not audit_entries:
        df = pd.DataFrame(columns=["date", "change_id", "member_id",
                                    "field", "old_value", "new_value"])
    else:
        df = pd.DataFrame([
            {"date": a.date, "change_id": a.change_id, "member_id": a.member_id,
             "field": a.field, "old_value": a.old_value, "new_value": a.new_value}
            for a in audit_entries
        ])
    write_csv_file(data["output_dirs"]["output_dir"], "audit.csv", df)


def write_duplicates(data: dict) -> None:
    """Write duplicates.csv (F-02).

    Args:
        data: Pipeline data dict with 'duplicates' list of DuplicatePair.
    """
    duplicates = data.get("duplicates", [])
    if not duplicates:
        df = pd.DataFrame(columns=["member_id_a", "member_id_b", "reason"])
    else:
        df = pd.DataFrame([
            {"member_id_a": d.member_id_a, "member_id_b": d.member_id_b,
             "reason": d.reason}
            for d in duplicates
        ])
    write_csv_file(data["output_dirs"]["output_dir"], "duplicates.csv", df)
