"""Privacy management module (T15)."""
import json
import os
import dataclasses
from typing import List, Dict, Any, Tuple, Optional
import sys

from clubadmin.data_types import PrivacyRequest, PrivacyLogEntry, AuditEntry


def _get(obj, key, default=None):
    if isinstance(obj, dict):
        return obj.get(key, default)
    return getattr(obj, key, default)


def _is_dataclass(obj):
    return dataclasses.is_dataclass(obj)


def process_privacy_requests(
    requests: List[PrivacyRequest],
    members: List[Dict[str, Any]],
    audit_entries: List[Any],
    fees: List[Dict[str, Any]],
    allocations: List[Dict[str, Any]],
    open_items: List[Dict[str, Any]],
    reminders: List[Dict[str, Any]],
    events: List[Dict[str, Any]],
    config: Dict[str, Any],
    members_current: List[Dict[str, Any]] = None,
) -> tuple:
    """Process privacy requests (access and deletion).

    Returns:
        (privacy_log, updated_members, privacy_files, audit_entries)
    """
    privacy_log = []
    updated_members = []
    privacy_files = []

    # Build member dict
    member_dict = {}
    for m in members:
        mid = _get(m, "member_id", "")
        member_dict[mid] = m

    # Track deleted members
    deleted_members = set()

    # Check if members are dataclass
    is_dc = False
    if members:
        is_dc = _is_dataclass(members[0])

    # Compute credits from allocations
    credits_dict = {}
    for a in allocations:
        if _get(a, "item_kind", "") == "credit":
            mid = _get(a, "member_id", "")
            credits_dict[mid] = credits_dict.get(mid, 0) + abs(_get(a, "amount", 0))

    # Process in order of date, request_id
    sorted_requests = sorted(requests, key=lambda r: (_get(r, "date", ""), _get(r, "request_id", "")))
    for req in sorted_requests:
        request_id = _get(req, "request_id", "")
        req_date = _get(req, "date", "")
        mid = _get(req, "member_id", "")
        req_type = _get(req, "type", "")

        if mid not in member_dict:
            privacy_log.append(PrivacyLogEntry(
                request_id=request_id,
                date=req_date,
                member_id=mid,
                type=req_type,
                result="unknown_member",
            ))
            continue

        if req_type == "access":
            m = member_dict[mid]
            member_obj = {
                "member_id": _get(m, "member_id", ""),
                "first_name": _get(m, "first_name", ""),
                "last_name": _get(m, "last_name", ""),
                "birth_date": _get(m, "birth_date", ""),
                "street": _get(m, "street", ""),
                "zip": _get(m, "zip", ""),
                "city": _get(m, "city", ""),
                "email": _get(m, "email", ""),
                "iban": _get(m, "iban", ""),
                "family_id": _get(m, "family_id", ""),
                "status": _get(m, "status", ""),
                "joined": _get(m, "joined", ""),
                "left": _get(m, "left", ""),
            }

            changes = []
            for a in audit_entries:
                if _get(a, "member_id", "") == mid:
                    changes.append({
                        "date": _get(a, "date", ""),
                        "change_id": _get(a, "change_id", ""),
                        "member_id": _get(a, "member_id", ""),
                        "field": _get(a, "field", ""),
                        "old_value": _get(a, "old_value", ""),
                        "new_value": _get(a, "new_value", ""),
                    })

            member_fees = []
            for f in fees:
                if _get(f, "member_id", "") == mid:
                    member_fees.append({
                        "member_id": _get(f, "member_id", ""),
                        "year": str(_get(f, "year", "")),
                        "class_h1": _get(f, "class_h1", ""),
                        "class_h2": _get(f, "class_h2", ""),
                        "fee_h1": f"{_get(f, 'fee_h1', 0):.2f}",
                        "fee_h2": f"{_get(f, 'fee_h2', 0):.2f}",
                        "discount": f"{_get(f, 'discount', 0):.2f}",
                        "family_reduction": f"{_get(f, 'family_reduction', 0):.2f}",
                        "fee": f"{_get(f, 'fee', 0):.2f}",
                    })

            member_allocs = []
            for a in allocations:
                if _get(a, "member_id", "") == mid:
                    member_allocs.append({
                        "booking_id": _get(a, "booking_id", ""),
                        "date": _get(a, "date", ""),
                        "member_id": _get(a, "member_id", ""),
                        "rule": _get(a, "rule", ""),
                        "item_year": str(_get(a, "item_year", "")),
                        "item_kind": _get(a, "item_kind", ""),
                        "amount": f"{_get(a, 'amount', 0):.2f}",
                    })

            member_oi = []
            for oi in open_items:
                if _get(oi, "member_id", "") == mid:
                    oi_open = float(_get(oi, "amount_open", 0))
                    if oi_open > 0:
                        member_oi.append({
                        "member_id": _get(oi, "member_id", ""),
                        "year": str(_get(oi, "year", "")),
                        "kind": _get(oi, "kind", ""),
                        "date": _get(oi, "date", ""),
                        "amount_original": f"{_get(oi, 'amount_original', 0):.2f}",
                        "amount_open": f"{_get(oi, 'amount_open', 0):.2f}",
                    })

            member_rem = []
            for r in reminders:
                if _get(r, "member_id", "") == mid:
                    member_rem.append({
                        "member_id": _get(r, "member_id", ""),
                        "year": str(_get(r, "year", "")),
                        "level": str(_get(r, "level", "")),
                        "open_amount": f"{_get(r, 'open_amount', 0):.2f}",
                        "fee": f"{_get(r, 'fee', 0):.2f}",
                    })

            member_events = []
            for e in events:
                if _get(e, "member_id", "") == mid:
                    member_events.append({
                        "event_id": _get(e, "event_id", ""),
                        "reg_id": _get(e, "reg_id", ""),
                        "member_id": _get(e, "member_id", ""),
                        "guest_name": _get(e, "guest_name", ""),
                        "status": _get(e, "status", ""),
                        "fee": f"{_get(e, 'fee', 0):.2f}",
                    })

            privacy_data = {
                "member": member_obj,
                "changes": changes,
                "fees": member_fees,
                "allocations": member_allocs,
                "open_items": member_oi,
                "reminders": member_rem,
                "events": member_events,
            }

            privacy_path = os.path.join("privacy", f"{mid}.json")
            privacy_files.append((privacy_path, privacy_data))

            privacy_log.append(PrivacyLogEntry(
                request_id=request_id,
                date=req_date,
                member_id=mid,
                type=req_type,
                result="done",
            ))

        elif req_type == "delete":
            # Check if member was already deleted earlier in the run
            if mid in deleted_members:
                privacy_log.append(PrivacyLogEntry(
                    request_id=request_id,
                    date=req_date,
                    member_id=mid,
                    type=req_type,
                    result="deleted",
                ))
                continue

            m = member_dict[mid]
            left = _get(m, "left", "")

            # R-91: Check if member has left and left <= request date
            if not left or left > req_date:
                privacy_log.append(PrivacyLogEntry(
                    request_id=request_id,
                    date=req_date,
                    member_id=mid,
                    type=req_type,
                    result="refused_member_active",
                ))
                continue

            # R-91: Check if member has any open items with amount_open > 0
            has_open = False
            for oi in open_items:
                if _get(oi, "member_id", "") == mid and float(_get(oi, "amount_open", 0)) > 0:
                    has_open = True
                    break

            if has_open:
                privacy_log.append(PrivacyLogEntry(
                    request_id=request_id,
                    date=req_date,
                    member_id=mid,
                    type=req_type,
                    result="refused_open_items",
                ))
                continue

            # R-91: Check if member has any credits > 0
            has_credit = credits_dict.get(mid, 0) > 0
            if has_credit:
                privacy_log.append(PrivacyLogEntry(
                    request_id=request_id,
                    date=req_date,
                    member_id=mid,
                    type=req_type,
                    result="refused_open_items",
                ))
                continue

            # Delete the member
            deleted_members.add(mid)
            if is_dc:
                member_dict[mid] = dataclasses.replace(
                    m, first_name="deleted", last_name="",
                    street="", zip="", city="", email="", iban="")
            else:
                m["first_name"] = "deleted"
                m["last_name"] = ""
                m["street"] = ""
                m["zip"] = ""
                m["city"] = ""
                m["email"] = ""
                m["iban"] = ""

            # Also update members_current if provided
            if members_current:
                for idx, mc in enumerate(members_current):
                    if _get(mc, "member_id", "") == mid:
                        if is_dc:
                            members_current[idx] = dataclasses.replace(
                                mc, first_name="deleted", last_name="",
                                street="", zip="", city="", email="", iban="")
                        else:
                            mc["first_name"] = "deleted"
                            mc["last_name"] = ""
                            mc["street"] = ""
                            mc["zip"] = ""
                            mc["city"] = ""
                            mc["email"] = ""
                            mc["iban"] = ""

            # Add audit entry for deletion
            audit_entries.append(AuditEntry(
                date=req_date,
                change_id=request_id,
                member_id=mid,
                field="*",
                old_value="",
                new_value="deleted"
            ))

            # No privacy file for deleted members
            privacy_log.append(PrivacyLogEntry(
                request_id=request_id,
                date=req_date,
                member_id=mid,
                type=req_type,
                result="done",
            ))

    return privacy_log, updated_members, privacy_files, audit_entries
