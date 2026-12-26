#!/usr/bin/env python3
"""T13: Privacy: access requests, deletion, and privacy log.

Implements:
- R-90: Access
- R-91: Deletion
- F-80: privacy_log.csv
"""

from __future__ import annotations

import json
import os
import pandas as pd

from club_admin.datatypes import PrivacyLogEntry, PrivacyRequest
from club_admin.io import write_csv_file


# CSV column definitions for each section of the access file
COLUMN_DEFS = {
    "member": [
        "member_id", "first_name", "last_name", "birth_date", "street",
        "zip", "city", "email", "iban", "family_id", "status", "joined", "left",
    ],
    "changes": [
        "date", "change_id", "member_id", "field", "old_value", "new_value",
    ],
    "fees": [
        "member_id", "year", "class_h1", "class_h2", "fee_h1", "fee_h2",
        "discount", "family_reduction", "fee",
    ],
    "allocations": [
        "booking_id", "date", "member_id", "rule", "item_year", "item_kind", "amount",
    ],
    "open_items": [
        "member_id", "year", "kind", "date", "amount_original", "amount_open",
    ],
    "reminders": [
        "member_id", "year", "level", "open_amount", "fee",
    ],
    "events": [
        "event_id", "reg_id", "member_id", "guest_name", "status", "fee",
    ],
}


def _parse_privacy_request(row):
    """Convert a DataFrame row to a PrivacyRequest object."""
    return PrivacyRequest(
        request_id=str(row.get("request_id", "")),
        date=str(row.get("date", "")),
        member_id=str(row.get("member_id", "")),
        req_type=str(row.get("type", "")),
    )


def _safe_list(val):
    """Return val if it's a list, else empty list."""
    if val is None:
        return []
    return val


def _get_field(obj, field):
    """Get a field from a dict or dataclass object."""
    if isinstance(obj, dict):
        return obj.get(field, "")
    return getattr(obj, field, "")


def _fmt_val(val):
    """Format a value as a string, handling floats with 2 decimal places."""
    if val is None:
        return ""
    if isinstance(val, float):
        return f"{val:.2f}"
    return str(val)


def _obj_to_dict_str(obj, columns=None):
    """Convert an object (dataclass or dict) to a dict with string values.
    
    Args:
        obj: The object to convert.
        columns: If provided, only include these columns in the result.
    """
    if isinstance(obj, dict):
        if columns:
            return {k: _fmt_val(obj.get(k, "")) for k in columns}
        return {k: _fmt_val(v) for k, v in obj.items()}
    
    # It's a dataclass or object
    d = {}
    field_names = obj.__dataclass_fields__ if hasattr(obj, '__dataclass_fields__') else dir(obj)
    for field_name in field_names:
        if field_name.startswith('_'):
            continue
        if columns and field_name not in columns:
            continue
        try:
            val = getattr(obj, field_name)
            d[field_name] = _fmt_val(val)
        except Exception:
            if columns and field_name in columns:
                d[field_name] = ""
    return d


def _member_to_dict_str(member):
    """Convert a Member dataclass to a dict with string values for all member columns."""
    return {
        "member_id": str(member.member_id) if member.member_id else "",
        "first_name": str(member.first_name) if member.first_name else "",
        "last_name": str(member.last_name) if member.last_name else "",
        "birth_date": str(member.birth_date) if member.birth_date else "",
        "street": str(member.street) if member.street else "",
        "zip": str(member.zip) if member.zip else "",
        "city": str(member.city) if member.city else "",
        "email": str(member.email) if member.email else "",
        "iban": str(member.iban) if member.iban else "",
        "family_id": str(member.family_id) if member.family_id else "",
        "status": str(member.status) if member.status else "",
        "joined": str(member.joined) if member.joined else "",
        "left": str(member.left) if member.left else "",
    }


def _filter_by_member(items, member_id, section):
    """Filter a list of items by member_id, returning list of dicts with string values."""
    if not items:
        return []
    columns = COLUMN_DEFS.get(section, [])
    result = []
    for item in items:
        mid = _get_field(item, "member_id")
        if mid == member_id:
            # For open_items, only include items with amount_open > 0
            if section == "open_items":
                amt_open_raw = _get_field(item, "amount_open")
                try:
                    amt_open = float(amt_open_raw)
                except (ValueError, TypeError):
                    amt_open = 0.0
                if amt_open <= 0:
                    continue
            
            if isinstance(item, dict):
                if columns:
                    result.append({k: _fmt_val(item.get(k, "")) for k in columns})
                else:
                    result.append({k: _fmt_val(v) for k, v in item.items()})
            else:
                result.append(_obj_to_dict_str(item, columns))
    return result


def handle_privacy_requests(data):
    """Handle privacy requests per R-90 and R-91.

    Requests are handled in order of date, request_id, after all other processing.

    Args:
        data: Pipeline data dict.

    Returns:
        List of PrivacyLogEntry objects.
    """
    requests_df = data.get("privacy_requests", pd.DataFrame())
    members_current = _safe_list(data.get("members_current", []))
    open_items = _safe_list(data.get("open_items", []))
    credits = _safe_list(data.get("credits", []))

    # Parse requests
    requests = []
    if requests_df is not None and len(requests_df) > 0:
        for _, row in requests_df.iterrows():
            requests.append(_parse_privacy_request(row))

    # Sort by date, then request_id
    requests.sort(key=lambda r: (r.date, r.request_id))

    # Build member lookup
    members_by_id = {m.member_id: m for m in members_current}

    # Build open items lookup: member_id -> list of open items with amount_open > 0
    open_items_by_member = {}
    for item in open_items:
        mid = _get_field(item, "member_id")
        amt_open = _get_field(item, "amount_open")
        try:
            amt_open = float(amt_open)
        except (ValueError, TypeError):
            amt_open = 0.0
        if amt_open > 0:
            if mid not in open_items_by_member:
                open_items_by_member[mid] = []
            open_items_by_member[mid].append(item)

    # Build credits lookup: member_id -> credit amount
    credits_by_member = {}
    for c in credits:
        mid = _get_field(c, "member_id")
        amt = _get_field(c, "amount")
        try:
            amt = float(amt)
        except (ValueError, TypeError):
            amt = 0.0
        if mid not in credits_by_member:
            credits_by_member[mid] = 0.0
        credits_by_member[mid] += amt

    # Track already deleted members
    already_deleted = set()

    entries = []

    for req in requests:
        member_id = req.member_id
        member = members_by_id.get(member_id)

        if member is None:
            entries.append(PrivacyLogEntry(
                request_id=req.request_id,
                date=req.date,
                member_id=member_id,
                req_type=req.req_type,
                result="unknown_member",
            ))
            continue

        if member_id in already_deleted:
            # Already deleted earlier in the run
            entries.append(PrivacyLogEntry(
                request_id=req.request_id,
                date=req.date,
                member_id=member_id,
                req_type=req.req_type,
                result="deleted",
            ))
            continue

        if req.req_type == "access":
            _write_access_file(data, member, member_id)
            entries.append(PrivacyLogEntry(
                request_id=req.request_id,
                date=req.date,
                member_id=member_id,
                req_type=req.req_type,
                result="done",
            ))

        elif req.req_type == "delete":
            left_date = _get_field(member, "left")
            if not left_date or left_date > req.date:
                entries.append(PrivacyLogEntry(
                    request_id=req.request_id,
                    date=req.date,
                    member_id=member_id,
                    req_type=req.req_type,
                    result="refused_member_active",
                ))
                continue

            member_open_items = open_items_by_member.get(member_id, [])
            has_open_items = len(member_open_items) > 0

            member_credit = credits_by_member.get(member_id, 0.0)

            if has_open_items or member_credit > 0:
                entries.append(PrivacyLogEntry(
                    request_id=req.request_id,
                    date=req.date,
                    member_id=member_id,
                    req_type=req.req_type,
                    result="refused_open_items",
                ))
                continue

            # Deletion succeeds - mark as deleted for future requests
            already_deleted.add(member_id)
            entries.append(PrivacyLogEntry(
                request_id=req.request_id,
                date=req.date,
                member_id=member_id,
                req_type=req.req_type,
                result="done",
            ))

    data["privacy_log"] = entries
    return entries


def _write_access_file(data, member, member_id):
    """Write privacy/<member_id>.json for access requests (R-90)."""
    privacy_dir = data.get("output_dirs", {}).get("privacy_dir", "")
    os.makedirs(privacy_dir, exist_ok=True)

    # Member row as dict with string values
    member_row = _member_to_dict_str(member)

    result = {
        "member": member_row,
    }

    # Add changes (audit entries for this member)
    audit_entries = _safe_list(data.get("audit_entries", []))
    member_changes = [e for e in audit_entries if _get_field(e, "member_id") == member_id]
    result["changes"] = [
        {"date": _get_field(e, "date"), "change_id": _get_field(e, "change_id"),
         "member_id": _get_field(e, "member_id"), "field": _get_field(e, "field"),
         "old_value": _get_field(e, "old_value"), "new_value": _get_field(e, "new_value")}
        for e in member_changes
    ]

    # Add fees
    fees = _safe_list(data.get("fees", []))
    member_fees = _filter_by_member(fees, member_id, "fees")
    result["fees"] = member_fees

    # Add allocations
    allocations = _safe_list(data.get("allocations", []))
    member_allocs = _filter_by_member(allocations, member_id, "allocations")
    result["allocations"] = member_allocs

    # Add open items
    open_items = _safe_list(data.get("open_items", []))
    member_oi = _filter_by_member(open_items, member_id, "open_items")
    result["open_items"] = member_oi

    # Add reminders
    reminders = _safe_list(data.get("reminders", []))
    member_rem = _filter_by_member(reminders, member_id, "reminders")
    result["reminders"] = member_rem

    # Add events (event_participants)
    events = _safe_list(data.get("event_participants", []))
    member_ev = _filter_by_member(events, member_id, "events")
    result["events"] = member_ev

    filepath = os.path.join(privacy_dir, f"{member_id}.json")
    with open(filepath, "w", encoding="utf-8") as f:
        json.dump(result, f, indent=2, sort_keys=False)
        f.write("\n")


def write_privacy_log(data):
    """Write privacy_log.csv (F-80).

    Args:
        data: Pipeline data dict with 'privacy_log' list.
    """
    entries = data.get('privacy_log', [])
    if not entries:
        df = pd.DataFrame(columns=['request_id', 'date', 'member_id', 'type', 'result'])
    else:
        df = pd.DataFrame([
            {'request_id': e.request_id, 'date': e.date, 'member_id': e.member_id,
             'type': e.req_type, 'result': e.result}
            for e in entries
        ])
    write_csv_file(data['output_dirs']['output_dir'], 'privacy_log.csv', df)
