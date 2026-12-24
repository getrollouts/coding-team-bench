"""Member change processing and current members (F-01, F-03, F-04)."""
import csv
import os
from typing import List, Dict
from clubadmin.data_types import Member, MemberChange, Config, AuditEntry, RejectedChange


def apply_member_changes(
    members: List[Member],
    changes: List[MemberChange],
    config: Config,
) -> tuple:
    """Apply member changes and produce members_current, rejected_changes, audit.

    Args:
        members: List of Member objects from members.csv.
        changes: List of MemberChange objects from member_changes.csv.
        config: Program configuration.

    Returns:
        Tuple of (members_current, rejected_changes, audit_entries).
    """
    # Build a dict of member_id -> member (mutable copy)
    member_dict = {}
    for m in members:
        member_dict[m.member_id] = Member(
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

    # Valid fields are all Member fields except member_id
    valid_fields = {f for f in Member.__dataclass_fields__ if f != "member_id"}

    # Filter changes: only those with date <= today
    today = config.today
    eligible_changes = [c for c in changes if c.date <= today]

    # Sort by date, then change_id
    eligible_changes.sort(key=lambda c: (c.date, c.change_id))

    rejected = []
    audit = []

    for change in eligible_changes:
        member_id = change.member_id
        field = change.field
        new_value = change.new_value

        # Check if member exists
        if member_id not in member_dict:
            rejected.append(RejectedChange(
                change_id=change.change_id,
                member_id=member_id,
                field=field,
                reason="unknown_member",
            ))
            continue

        # Check if field is valid
        if field not in valid_fields:
            rejected.append(RejectedChange(
                change_id=change.change_id,
                member_id=member_id,
                field=field,
                reason="unknown_field",
            ))
            continue

        member = member_dict[member_id]
        old_value = getattr(member, field)

        if field == "status":
            # Status changes from date on - apply it
            setattr(member, field, new_value)
            audit.append(AuditEntry(
                date=change.date,
                change_id=change.change_id,
                member_id=member_id,
                field=field,
                old_value=old_value,
                new_value=new_value,
            ))
        elif field == "left":
            # left field sets the leaving date
            setattr(member, field, new_value)
            audit.append(AuditEntry(
                date=change.date,
                change_id=change.change_id,
                member_id=member_id,
                field=field,
                old_value=old_value,
                new_value=new_value,
            ))
        else:
            # For all other fields, only the final value after all changes counts
            setattr(member, field, new_value)
            audit.append(AuditEntry(
                date=change.date,
                change_id=change.change_id,
                member_id=member_id,
                field=field,
                old_value=old_value,
                new_value=new_value,
            ))

    members_current = list(member_dict.values())
    return members_current, rejected, audit


def write_members_current(
    members: List[Member],
    output_dir: str,
) -> None:
    """Write members_current.csv to output_dir.

    Args:
        members: List of current Member objects.
        output_dir: Path to the output directory.
    """
    path = os.path.join(output_dir, "members_current.csv")
    fieldnames = [
        "member_id", "first_name", "last_name", "birth_date", "street",
        "zip", "city", "email", "iban", "family_id", "status", "joined", "left"
    ]
    with open(path, "w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames, lineterminator="\n")
        writer.writeheader()
        for m in members:
            writer.writerow({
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
            })


def write_rejected_changes(
    rejected: List[RejectedChange],
    output_dir: str,
) -> None:
    """Write rejected_changes.csv to output_dir.

    Args:
        rejected: List of RejectedChange objects.
        output_dir: Path to the output directory.
    """
    path = os.path.join(output_dir, "rejected_changes.csv")
    fieldnames = ["change_id", "member_id", "field", "reason"]
    with open(path, "w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames, lineterminator="\n")
        writer.writeheader()
        for r in rejected:
            writer.writerow({
                "change_id": r.change_id,
                "member_id": r.member_id,
                "field": r.field,
                "reason": r.reason,
            })


def write_audit(
    audit: List[AuditEntry],
    output_dir: str,
) -> None:
    """Write audit.csv to output_dir.

    Args:
        audit: List of AuditEntry objects.
        output_dir: Path to the output directory.
    """
    path = os.path.join(output_dir, "audit.csv")
    fieldnames = ["date", "change_id", "member_id", "field", "old_value", "new_value"]
    with open(path, "w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames, lineterminator="\n")
        writer.writeheader()
        for a in audit:
            writer.writerow({
                "date": a.date,
                "change_id": a.change_id,
                "member_id": a.member_id,
                "field": a.field,
                "old_value": a.old_value,
                "new_value": a.new_value,
            })
