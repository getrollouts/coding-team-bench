"""Module T13: Privacy requests.

Implements:
- handle_privacy_requests: Section 12, R-90, R-91
"""
from __future__ import annotations

import json
import os

from club_admin.models import (
    Allocation,
    AuditEntry,
    Credit,
    EventParticipant,
    Fee,
    Member,
    OpenItem,
    PrivacyLogEntry,
    PrivacyRequest,
    Reminder,
)

# Module-level storage for privacy data (used by main.py)
_privacy_data_store: dict[str, dict] = {}


def handle_privacy_requests(
    requests: list[PrivacyRequest],
    members: list[Member],
    audit: list[AuditEntry],
    fees: list[Fee],
    allocations: list[Allocation],
    open_items: list[OpenItem],
    credits: list[Credit],
    reminders: list[Reminder],
    participants: list[EventParticipant],
) -> tuple[list[PrivacyLogEntry], list[Member], list[AuditEntry]]:
    """Handle privacy requests (access and deletion).

    Returns:
        - Privacy log entries (F-80)
        - Updated members (with deletions applied)
        - Deletion audit entries (R-91)

    Also populates _privacy_data_store with privacy data for access requests,
    which can be accessed by main.py.
    """
    global _privacy_data_store
    _privacy_data_store = {}

    member_ids = {m.member_id for m in members}

    open_items_by_member: dict[str, list[OpenItem]] = {}
    for item in open_items:
        if item.member_id not in open_items_by_member:
            open_items_by_member[item.member_id] = []
        open_items_by_member[item.member_id].append(item)

    credits_by_member: dict[str, Credit] = {}
    for c in credits:
        credits_by_member[c.member_id] = c

    def request_sort_key(r):
        rid = r.request_id
        if rid.isdigit():
            return (r.date, int(rid))
        return (r.date, rid)

    sorted_requests = sorted(requests, key=request_sort_key)

    deleted_members: set[str] = set()
    priv_log: list[PrivacyLogEntry] = []
    deletion_audit: list[AuditEntry] = []
    updated_members = list(members)

    for req in sorted_requests:
        member_id = req.member_id
        request_id = req.request_id
        req_date = req.date
        req_type = req.type

        if member_id not in member_ids:
            priv_log.append(PrivacyLogEntry(
                request_id=request_id,
                date=req_date,
                member_id=member_id,
                type=req_type,
                result="unknown_member",
            ))
            continue

        if member_id in deleted_members:
            priv_log.append(PrivacyLogEntry(
                request_id=request_id,
                date=req_date,
                member_id=member_id,
                type=req_type,
                result="deleted",
            ))
            continue

        if req_type == "access":
            # Find the member in updated_members
            member = None
            for m in updated_members:
                if m.member_id == member_id:
                    member = m
                    break
            if member is None:
                member = Member(
                    member_id=member_id,
                    first_name="",
                    last_name="",
                    birth_date="",
                    street="",
                    zip="",
                    city="",
                    email="",
                    iban="",
                    family_id="",
                    status="",
                    joined="",
                    left="",
                )

            # Create privacy file with all data as strings
            member_dict = {
                "member_id": member.member_id,
                "first_name": member.first_name,
                "last_name": member.last_name,
                "birth_date": member.birth_date,
                "street": member.street,
                "zip": member.zip,
                "city": member.city,
                "email": member.email,
                "iban": member.iban,
                "family_id": member.family_id,
                "status": member.status,
                "joined": member.joined,
                "left": member.left,
            }

            changes_list = []
            for a in audit:
                if a.member_id == member_id:
                    changes_list.append({
                        "date": a.date,
                        "change_id": a.change_id,
                        "member_id": a.member_id,
                        "field": a.field,
                        "old_value": a.old_value,
                        "new_value": a.new_value,
                    })

            fees_list = []
            for f in fees:
                if f.member_id == member_id:
                    fees_list.append({
                        "member_id": f.member_id,
                        "year": str(f.year),
                        "class_h1": f.class_h1,
                        "class_h2": f.class_h2,
                        "fee_h1": f"{f.fee_h1:.2f}",
                        "fee_h2": f"{f.fee_h2:.2f}",
                        "discount": f"{f.discount:.2f}",
                        "family_reduction": f"{f.family_reduction:.2f}",
                        "fee": f"{f.fee:.2f}",
                    })

            alloc_list = []
            for a in allocations:
                if a.member_id == member_id:
                    alloc_list.append({
                        "booking_id": a.booking_id,
                        "date": a.date,
                        "member_id": a.member_id,
                        "rule": a.rule,
                        "item_year": str(a.item_year),
                        "item_kind": a.item_kind,
                        "amount": f"{a.amount:.2f}",
                    })

            open_items_list = []
            for item in open_items:
                if item.member_id == member_id and item.amount_open > 0:
                    open_items_list.append({
                        "member_id": item.member_id,
                        "year": str(item.year),
                        "kind": item.kind,
                        "date": item.date,
                        "amount_original": f"{item.amount_original:.2f}",
                        "amount_open": f"{item.amount_open:.2f}",
                    })

            reminders_list = []
            for r in reminders:
                if r.member_id == member_id:
                    reminders_list.append({
                        "member_id": r.member_id,
                        "year": str(r.year),
                        "level": str(r.level),
                        "open_amount": f"{r.open_amount:.2f}",
                        "fee": f"{r.fee:.2f}",
                    })

            events_list = []
            for p in participants:
                if p.member_id == member_id:
                    events_list.append({
                        "event_id": p.event_id,
                        "reg_id": p.reg_id,
                        "member_id": p.member_id,
                        "guest_name": p.guest_name,
                        "status": p.status,
                        "fee": f"{p.fee:.2f}",
                    })

            _privacy_data_store[member_id] = {
                "member": member_dict,
                "changes": changes_list,
                "fees": fees_list,
                "allocations": alloc_list,
                "open_items": open_items_list,
                "reminders": reminders_list,
                "events": events_list,
            }

            priv_log.append(PrivacyLogEntry(
                request_id=request_id,
                date=req_date,
                member_id=member_id,
                type=req_type,
                result="done",
            ))
            continue

        if req_type == "delete":
            member = None
            member_idx = -1
            for i, m in enumerate(updated_members):
                if m.member_id == member_id:
                    member = m
                    member_idx = i
                    break

            if member is None:
                continue

            can_delete = True

            if not member.left or member.left > req_date:
                can_delete = False

            if can_delete and member_id in open_items_by_member:
                for item in open_items_by_member[member_id]:
                    if item.amount_open > 0:
                        can_delete = False
                        break

            if can_delete and member_id in credits_by_member:
                can_delete = False

            if can_delete:
                updated_members[member_idx] = Member(
                    member_id=member.member_id,
                    first_name="deleted",
                    last_name="",
                    birth_date=member.birth_date,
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
                deleted_members.add(member_id)

                priv_log.append(PrivacyLogEntry(
                    request_id=request_id,
                    date=req_date,
                    member_id=member_id,
                    type=req_type,
                    result="done",
                ))

                deletion_audit.append(AuditEntry(
                    date=req_date,
                    change_id=request_id,
                    member_id=member_id,
                    field="*",
                    old_value="",
                    new_value="deleted",
                ))
            else:
                if not member.left or member.left > req_date:
                    result = "refused_member_active"
                else:
                    result = "refused_open_items"

                priv_log.append(PrivacyLogEntry(
                    request_id=request_id,
                    date=req_date,
                    member_id=member_id,
                    type=req_type,
                    result=result,
                ))

    return priv_log, updated_members, deletion_audit


def get_privacy_data() -> dict[str, dict]:
    """Return the privacy data stored during the last call to handle_privacy_requests."""
    return _privacy_data_store
