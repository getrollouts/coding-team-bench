"""Module T13: Privacy requests.

Implements:
- handle_privacy_requests: Section 12, R-90, R-91
"""
from __future__ import annotations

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
    """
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
                    birth_date="",
                    street="",
                    zip="",
                    city="",
                    email="",
                    iban="",
                    family_id="",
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
                    result="deleted",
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
