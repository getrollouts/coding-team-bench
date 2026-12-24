#!/usr/bin/env python3
"""Member processing module.

Handles:
- T02: Apply member changes (R-10), produce rejected_changes.csv (F-03) and audit.csv (F-04)
- T03: Produce members_current.csv (F-01)
- T04: Detect duplicates (R-12), produce duplicates.csv (F-02)

Dependencies: T01 (infrastructure)
"""
from typing import List, Dict, Any, Tuple, Set
from datetime import date
from clubadmin.data_types import normalize_text, levenshtein_distance


# Valid fields from members.csv (excluding member_id)
VALID_MEMBER_FIELDS = {
    'first_name', 'last_name', 'birth_date', 'street', 'zip', 'city',
    'email', 'iban', 'family_id', 'status', 'joined', 'left'
}

# Fields to anonymize for deleted members (R-91), excluding first_name
# which is set to 'deleted' separately
R91_CLEAR_FIELDS = {
    'last_name', 'street', 'zip', 'city', 'email', 'iban'
}


def apply_changes(members_data, changes_data, config, today):
    """Apply member changes and produce rejected/audit records.

    Args:
        members_data: List of member dicts from members.csv
        changes_data: List of change dicts from member_changes.csv
        config: Configuration dict
        today: Today's date

    Returns:
        Dict with 'rejected' list of rejected changes and 'audit' list of audit entries

    Implements R-10, R-13.
    """
    # Filter changes with date <= today
    # Sort by date, then change_id
    eligible_changes = []
    for change in changes_data:
        change_date = date.fromisoformat(change['date'])
        if change_date <= today:
            eligible_changes.append(change)

    # Sort by date, then change_id
    eligible_changes.sort(key=lambda c: (c['date'], c['change_id']))

    # Build a lookup of current member data
    members_by_id = {m['member_id']: dict(m) for m in members_data}

    rejected = []
    audit = []

    for change in eligible_changes:
        change_id = change['change_id']
        member_id = change['member_id']
        field = change['field']
        new_value = change.get('new_value', '')
        change_date = change['date']

        # Check if member exists
        if member_id not in members_by_id:
            rejected.append({
                'change_id': change_id,
                'member_id': member_id,
                'field': field,
                'reason': 'unknown_member'
            })
            continue

        # Check if field is valid
        if field not in VALID_MEMBER_FIELDS:
            rejected.append({
                'change_id': change_id,
                'member_id': member_id,
                'field': field,
                'reason': 'unknown_field'
            })
            continue

        # Get the member
        member = members_by_id[member_id]

        # Get old value
        old_value = member.get(field, '')

        # Handle empty new_value (clear the field)
        actual_new_value = new_value if new_value else ''

        # Apply the change
        member[field] = actual_new_value

        # Record audit entry
        audit.append({
            'date': change_date,
            'change_id': change_id,
            'member_id': member_id,
            'field': field,
            'old_value': old_value,
            'new_value': actual_new_value
        })

    return {
        'rejected': rejected,
        'audit': audit,
        'members': members_by_id
    }


def _anonymize_member(member: Dict[str, str]) -> Dict[str, str]:
    """Anonymize a deleted member per R-91.

    Sets first_name='deleted' and clears last_name, street, zip,
    city, email, iban to empty string.

    Args:
        member: Member dict to anonymize

    Returns:
        Anonymized member dict (modified in place)
    """
    member['first_name'] = 'deleted'
    for field in R91_CLEAR_FIELDS:
        member[field] = ''
    return member


def produce_members_current(members_data, changes_data, config, today, deleted_members: Set[str] = None):
    """Produce members_current.csv (F-01) with applied changes and anonymization.

    Args:
        members_data: List of member dicts from members.csv
        changes_data: List of change dicts from member_changes.csv
        config: Configuration dict
        today: Today's date
        deleted_members: Optional set of member_ids that have been deleted (R-91)

    Returns:
        List of member dicts sorted by member_id ascending

    Implements R-10, R-11, R-91.
    """
    # Apply changes (R-10)
    result = apply_changes(members_data, changes_data, config, today)
    members_by_id = result['members']

    # R-91: Anonymise deleted members
    if deleted_members:
        for member_id in deleted_members:
            if member_id in members_by_id:
                _anonymize_member(members_by_id[member_id])

    # Sort by member_id ascending (R-02, R-03)
    members_list = sorted(members_by_id.values(), key=lambda m: m['member_id'])

    return members_list


def detect_duplicates(members_current):
    """Detect probable duplicate members (R-12).

    Two members are duplicates if:
    (a) same email (case-insensitive, not empty), or
    (b) same birth date AND Levenshtein distance between normalised
        "first_name last_name" is at most 2.

    If both conditions apply, use email as reason.

    Args:
        members_current: List of member dicts from members_current.csv

    Returns:
        List of duplicate records with member_id_a < member_id_b,
        sorted by member_id_a then member_id_b

    Implements R-11, R-12.
    """
    duplicates = []
    n = len(members_current)

    # Pre-compute normalised names and emails for efficiency
    member_info = []
    for m in members_current:
        mid = m['member_id']
        email = m.get('email', '')
        birth_date = m.get('birth_date', '')
        norm_name = normalize_text(f"{m.get('first_name', '')} {m.get('last_name', '')}")
        member_info.append({
            'member_id': mid,
            'email': email.lower() if email else '',
            'birth_date': birth_date,
            'norm_name': norm_name,
        })

    # Build index for email-based matching: email -> list of member_ids
    email_index = {}
    for info in member_info:
        email = info['email']
        if email:  # only non-empty emails
            if email not in email_index:
                email_index[email] = []
            email_index[email].append(info['member_id'])

    # Build index for birth_date-based matching: birth_date -> list of member_ids
    birth_index = {}
    for info in member_info:
        bd = info['birth_date']
        if bd:
            if bd not in birth_index:
                birth_index[bd] = []
            birth_index[bd].append(info['member_id'])

    # Track which pairs we've already found (to avoid duplicates)
    found_pairs = set()

    # (a) Check email-based duplicates
    for email, member_ids in email_index.items():
        if len(member_ids) < 2:
            continue
        # Sort the member_ids to ensure consistent ordering
        member_ids.sort()
        for i in range(len(member_ids)):
            for j in range(i + 1, len(member_ids)):
                a, b = member_ids[i], member_ids[j]
                pair = (min(a, b), max(a, b))
                if pair not in found_pairs:
                    found_pairs.add(pair)
                    duplicates.append({
                        'member_id_a': pair[0],
                        'member_id_b': pair[1],
                        'reason': 'email'
                    })

    # (b) Check birth_date + Levenshtein-based duplicates
    for birth_date, member_ids in birth_index.items():
        if len(member_ids) < 2:
            continue
        # Sort the member_ids
        member_ids.sort()
        # Build a lookup from member_id to norm_name
        name_lookup = {info['member_id']: info['norm_name'] for info in member_info}
        for i in range(len(member_ids)):
            for j in range(i + 1, len(member_ids)):
                a, b = member_ids[i], member_ids[j]
                pair = (min(a, b), max(a, b))
                # Skip if already found via email
                if pair in found_pairs:
                    continue
                # Check Levenshtein distance
                name_a = name_lookup[a]
                name_b = name_lookup[b]
                dist = levenshtein_distance(name_a, name_b)
                if dist <= 2:
                    found_pairs.add(pair)
                    duplicates.append({
                        'member_id_a': pair[0],
                        'member_id_b': pair[1],
                        'reason': 'name_birth'
                    })

    # Sort by member_id_a, then member_id_b
    duplicates.sort(key=lambda d: (d['member_id_a'], d['member_id_b']))

    return duplicates
