#!/usr/bin/env python3
"""T13: Privacy: access requests, deletion, and privacy log.

Implements:
- R-90: Access
- R-91: Deletion
- F-80: privacy_log.csv
"""

from __future__ import annotations

import json
import pandas as pd

from club_admin.datatypes import PrivacyLogEntry, PrivacyRequest
from club_admin.io import write_csv_file, write_json_file, write_text_file_with_dir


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

    # Build open items lookup: member_id -> list of open items
    open_items_by_member = {}
    for item in open_items:
        mid = _get_field(item, "member_id")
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
            has_open_items = False
            for item in member_open_items:
                amt_open = _get_field(item, "amount_open")
                try:
                    amt_open = float(amt_open)
                except (ValueError, TypeError):
                    amt_open = 0.0
                if amt_open > 0:
                    has_open_items = True
                    break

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
            # The result is "done" for a successful deletion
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

    member_row = {
        "member_id": _get_field(member, "member_id"),
        "first_name": _get_field(member, "first_name"),
        "last_name": _get_field(member, "last_name"),
        "birth_date": _get_field(member, "birth_date"),
        "street": _get_field(member, "street"),
        "zip": _get_field(member, "zip"),
        "city": _get_field(member, "city"),
        "email": _get_field(member, "email"),
        "iban": _get_field(member, "iban"),
        "family_id": _get_field(member, "family_id"),
        "status": _get_field(member, "status"),
        "joined": _get_field(member, "joined"),
        "left": _get_field(member, "left"),
    }

    result = {
        "member": {k: str(v) for k, v in member_row.items()},
    }

    # Add changes (audit entries for this member)
    audit_entries = _safe_list(data.get("audit_entries", []))
    member_changes = [e for e in audit_entries if _get_field(e, "member_id") == member_id]
    if member_changes:
        result["changes"] = [
            {"date": _get_field(e, "date"), "change_id": _get_field(e, "change_id"),
             "member_id": _get_field(e, "member_id"), "field": _get_field(e, "field"),
             "old_value": _get_field(e, "old_value"), "new_value": _get_field(e, "new_value")}
            for e in member_changes
        ]

    # Add fees
    fees = _safe_list(data.get("fees", []))
    member_fees = [f for f in fees if _get_field(f, "member_id") == member_id]
    if member_fees:
        result["fees"] = [
            {"member_id": _get_field(f, "member_id"), "year": _get_field(f, "year"),
             "class_h1": _get_field(f, "class_h1"), "class_h2": _get_field(f, "class_h2"),
             "fee_h1": _get_field(f, "fee_h1"), "fee_h2": _get_field(f, "fee_h2"),
             "discount": _get_field(f, "discount"), "family_reduction": _get_field(f, "family_reduction"),
             "fee": _get_field(f, "fee")}
            for f in member_fees
        ]

    # Add allocations
    allocations = _safe_list(data.get("allocations", []))
    member_allocs = [a for a in allocations if _get_field(a, "member_id") == member_id]
    if member_allocs:
        result["allocations"] = [
            {"booking_id": _get_field(a, "booking_id"), "date": _get_field(a, "date"),
             "member_id": _get_field(a, "member_id"), "rule": _get_field(a, "rule"),
             "item_year": _get_field(a, "item_year"), "item_kind": _get_field(a, "item_kind"),
             "amount": _get_field(a, "amount")}
            for a in member_allocs
        ]

    # Add open items
    open_items = _safe_list(data.get("open_items", []))
    member_oi = [o for o in open_items if _get_field(o, "member_id") == member_id]
    if member_oi:
        result["open_items"] = [
            {"member_id": _get_field(o, "member_id"), "year": _get_field(o, "year"),
             "kind": _get_field(o, "kind"), "date": _get_field(o, "date"),
             "amount_original": _get_field(o, "amount_original"),
             "amount_open": _get_field(o, "amount_open")}
            for o in member_oi
        ]

    # Add reminders
    reminders = _safe_list(data.get("reminders", []))
    member_rem = [r for r in reminders if _get_field(r, "member_id") == member_id]
    if member_rem:
        result["reminders"] = [
            {"member_id": _get_field(r, "member_id"), "year": _get_field(r, "year"),
             "level": _get_field(r, "level"), "open_amount": _get_field(r, "open_amount"),
             "fee": _get_field(r, "fee")}
            for r in member_rem
        ]

    # Add events
    events = _safe_list(data.get("events", []))
    member_ev = [e for e in events if _get_field(e, "member_id") == member_id]
    if member_ev:
        result["events"] = [
            {"event_id": _get_field(e, "event_id"), "reg_id": _get_field(e, "reg_id"),
             "member_id": _get_field(e, "member_id"), "guest_name": _get_field(e, "guest_name"),
             "status": _get_field(e, "status"), "fee": _get_field(e, "fee")}
            for e in member_ev
        ]

    write_json_file(privacy_dir, "{}.json".format(member_id), result)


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
