"""Privacy processing module (R-90, R-91, F-80)."""
from __future__ import annotations

from .data_types import Member, AuditEntry


def _sort_key_for_id(change_id: str):
    """Return a sort key for change_id: numeric if all digits, else string."""
    if change_id.isdigit():
        return (0, int(change_id))
    return (1, change_id)


def process_privacy_requests(
    requests,
    members,
    audit_entries,
    fees=None,
    allocations=None,
    open_items=None,
    reminders=None,
    participants=None,
):
    if fees is None:
        fees = []
    if allocations is None:
        allocations = []
    if open_items is None:
        open_items = []
    if reminders is None:
        reminders = []
    if participants is None:
        participants = []

    members_dict = {}
    for m in members:
        members_dict[m.member_id] = dict(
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
        )

    privacy_log = []
    deletion_audit_entries = []

    for req in requests:
        request_id = req["request_id"]
        request_date = req["date"]
        member_id = req["member_id"]
        req_type = req["type"]

        if req_type == "delete":
            if member_id not in members_dict:
                privacy_log.append(dict(
                    request_id=request_id, date=request_date,
                    member_id=member_id, type="delete", result="refused"))
                continue

            member_data = members_dict[member_id]
            left_date = member_data["left"]

            if not left_date:
                privacy_log.append(dict(
                    request_id=request_id, date=request_date,
                    member_id=member_id, type="delete", result="refused"))
                continue

            if left_date > request_date:
                privacy_log.append(dict(
                    request_id=request_id, date=request_date,
                    member_id=member_id, type="delete", result="refused"))
                continue

            has_open_items = any(
                item.member_id == member_id and item.amount_open > 0
                for item in open_items)
            if has_open_items:
                privacy_log.append(dict(
                    request_id=request_id, date=request_date,
                    member_id=member_id, type="delete", result="refused"))
                continue

            has_credits = any(
                alloc.get("member_id") == member_id
                for alloc in allocations)
            if has_credits:
                privacy_log.append(dict(
                    request_id=request_id, date=request_date,
                    member_id=member_id, type="delete", result="refused"))
                continue

            member_data["first_name"] = "deleted"
            member_data["last_name"] = ""
            member_data["birth_date"] = ""
            member_data["street"] = ""
            member_data["zip"] = ""
            member_data["city"] = ""
            member_data["email"] = ""
            member_data["iban"] = ""

            deletion_audit_entries.append(AuditEntry(
                date=request_date,
                change_id=request_id,
                member_id=member_id,
                field="*",
                old_value="",
                new_value="deleted",
            ))

            privacy_log.append(dict(
                request_id=request_id, date=request_date,
                member_id=member_id, type="delete", result="deleted"))

        elif req_type == "access":
            privacy_log.append(dict(
                request_id=request_id, date=request_date,
                member_id=member_id, type="access", result="granted"))

    updated_members = []
    for m in members:
        d = members_dict[m.member_id]
        updated_members.append(Member(
            member_id=d["member_id"],
            first_name=d["first_name"],
            last_name=d["last_name"],
            birth_date=d["birth_date"],
            street=d["street"],
            zip=d["zip"],
            city=d["city"],
            email=d["email"],
            iban=d["iban"],
            family_id=d["family_id"],
            status=d["status"],
            joined=d["joined"],
            left=d["left"],
        ))

    updated_members.sort(key=lambda m: m.member_id)

    # Merge all audit entries and sort by date, then by change_id/request_id
    all_audit_entries = list(audit_entries) + deletion_audit_entries
    all_audit_entries.sort(key=lambda e: (e.date, _sort_key_for_id(e.change_id)))

    return privacy_log, updated_members, all_audit_entries
