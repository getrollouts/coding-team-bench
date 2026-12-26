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

import pandas as pd

from club_admin.datatypes import (
    Member, MemberChange, RejectedChange, AuditEntry, DuplicatePair,
)
from club_admin.io import write_csv_file


def apply_changes(data: dict) -> list[Member]:
    """Apply member changes per R-10.

    Args:
        data: Pipeline data dict with 'members', 'member_changes', 'config'.

    Returns:
        List of Member objects as of today, after applying changes.
    """
    raise NotImplementedError


def find_duplicates(data: dict) -> list[RejectedChange]:
    """Find duplicate members per R-12 and return rejected changes for unknown members.

    Args:
        data: Pipeline data dict.

    Returns:
        List of RejectedChange for unknown members.
    """
    raise NotImplementedError


def write_members_current(data: dict) -> None:
    """Write members_current.csv (F-01).

    Args:
        data: Pipeline data dict with 'members_current' list of Member objects.
    """
    members = data.get('members_current', [])
    if not members:
        df = pd.DataFrame(columns=['member_id', 'first_name', 'last_name', 'birth_date',
                                   'street', 'zip', 'city', 'email', 'iban', 'family_id',
                                   'status', 'joined', 'left'])
    else:
        df = pd.DataFrame([
            {'member_id': m.member_id, 'first_name': m.first_name, 'last_name': m.last_name,
             'birth_date': m.birth_date, 'street': m.street, 'zip': m.zip, 'city': m.city,
             'email': m.email, 'iban': m.iban, 'family_id': m.family_id, 'status': m.status,
             'joined': m.joined, 'left': m.left}
            for m in members
        ])
    write_csv_file(data['output_dirs']['output_dir'], 'members_current.csv', df)


def write_rejected_changes(data: dict) -> None:
    """Write rejected_changes.csv (F-03).

    Args:
        data: Pipeline data dict with 'rejected_changes' list.
    """
    rejected = data.get('rejected_changes', [])
    if not rejected:
        df = pd.DataFrame(columns=['change_id', 'member_id', 'field', 'reason'])
    else:
        df = pd.DataFrame([
            {'change_id': r.change_id, 'member_id': r.member_id, 'field': r.field, 'reason': r.reason}
            for r in rejected
        ])
    write_csv_file(data['output_dirs']['output_dir'], 'rejected_changes.csv', df)


def write_audit(data: dict) -> None:
    """Write audit.csv (F-04).

    Args:
        data: Pipeline data dict with 'audit' list of AuditEntry.
    """
    audit_entries = data.get('audit', [])
    if not audit_entries:
        df = pd.DataFrame(columns=['date', 'change_id', 'member_id', 'field', 'old_value', 'new_value'])
    else:
        df = pd.DataFrame([
            {'date': a.date, 'change_id': a.change_id, 'member_id': a.member_id,
             'field': a.field, 'old_value': a.old_value, 'new_value': a.new_value}
            for a in audit_entries
        ])
    write_csv_file(data['output_dirs']['output_dir'], 'audit.csv', df)
