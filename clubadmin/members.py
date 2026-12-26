"""Member changes, current member list, duplicate detection, and audit log.

Implements T02, T03, T04:
- T02: Apply member changes, produce members_current.csv, rejected_changes.csv
- T03: Detect duplicates, produce duplicates.csv
- T04: Produce audit.csv
"""

import re
import unicodedata
from typing import List, Dict, Any, Optional
from collections import Counter


def apply_member_changes(members, changes, today):
    """Apply member changes and produce the current member list.

    R-10: Apply changes in order of date, then change_id.
    R-13: Create audit lines for applied changes.
    R-91: Anonymize deleted members (handled by privacy module).

    Args:
        members: List of member dictionaries from members.csv.
        changes: List of change dictionaries from member_changes.csv.
        today: Today's date string (YYYY-MM-DD).

    Returns:
        A tuple of (members_current, rejected_changes, audit_entries):
        - members_current: List of member dicts as of today
        - rejected_changes: List of rejected change dicts
        - audit_entries: List of audit entry dicts
    """
    members = [dict(m) for m in members]
    # Store original status for fee computation
    for m in members:
        if "status" in m:
            m["_original_status"] = m["status"]

    valid_fields = {'first_name', 'last_name', 'birth_date', 'street', 'zip', 'city',
                    'email', 'iban', 'family_id', 'status', 'joined', 'left'}

    sorted_changes = sorted(changes,
                            key=lambda c: (c['date'], c['change_id']))

    rejected_changes = []
    audit_entries = []

    for change in sorted_changes:
        change_id = change['change_id']
        change_date = change['date']
        member_id = change['member_id']
        field = change['field']
        new_value = change.get('new_value', '')

        if change_date > today:
            continue

        member = None
        for m in members:
            if m['member_id'] == member_id:
                member = m
                break

        if member is None:
            rejected_changes.append({
                'change_id': change_id,
                'member_id': member_id,
                'field': field,
                'reason': 'unknown_member'
            })
            continue

        if field not in valid_fields:
            rejected_changes.append({
                'change_id': change_id,
                'member_id': member_id,
                'field': field,
                'reason': 'unknown_field'
            })
            continue

        old_value = member.get(field, '')
        member[field] = new_value

        audit_entries.append({
            'date': change_date,
            'change_id': change_id,
            'member_id': member_id,
            'field': field,
            'old_value': old_value,
            'new_value': new_value
        })

    # Clean up internal fields before returning
    for m in members:
        m.pop("_original_status", None)
    members.sort(key=lambda m: m['member_id'])

    return members, rejected_changes, audit_entries


def detect_duplicates(members):
    """Detect probable duplicate members.

    R-12: Two members are duplicates if same email (case-insensitive)
    or same birth date with Levenshtein distance <= 2 between normalized names.

    Args:
        members: List of member dictionaries.

    Returns:
        List of duplicate pair dicts with member_id_a, member_id_b, reason.
    """
    duplicates = []
    seen_pairs = set()

    n = len(members)
    for i in range(n):
        for j in range(i + 1, n):
            m1 = members[i]
            m2 = members[j]

            id1 = m1['member_id']
            id2 = m2['member_id']

            if id1 > id2:
                id1, id2 = id2, id1

            pair_key = (id1, id2)
            if pair_key in seen_pairs:
                continue

            email1 = m1.get('email', '').strip().lower()
            email2 = m2.get('email', '').strip().lower()

            if email1 and email2 and email1 == email2:
                seen_pairs.add(pair_key)
                duplicates.append({
                    'member_id_a': id1,
                    'member_id_b': id2,
                    'reason': 'email'
                })
                continue

            birth1 = m1.get('birth_date', '').strip()
            birth2 = m2.get('birth_date', '').strip()

            if birth1 and birth2 and birth1 == birth2:
                name1 = normalize_name(f"{m1.get('first_name', '')} {m1.get('last_name', '')}")
                name2 = normalize_name(f"{m2.get('first_name', '')} {m2.get('last_name', '')}")

                if levenshtein_distance(name1, name2) <= 2:
                    seen_pairs.add(pair_key)
                    duplicates.append({
                        'member_id_a': id1,
                        'member_id_b': id2,
                        'reason': 'name_birth'
                    })

    duplicates.sort(key=lambda d: (d['member_id_a'], d['member_id_b']))

    return duplicates


def normalize_name(text):
    """Normalize a name for comparison.

    R-11: Lower case, ä→ae, ö→oe, ü→ue, ß→ss, accents removed,
    non a-z replaced by space, spaces collapsed, no leading/trailing space.

    Args:
        text: The text to normalize.

    Returns:
        The normalized text.
    """
    text = text.replace('ä', 'ae').replace('ö', 'oe').replace('ü', 'ue')
    text = text.replace('Ä', 'Ae').replace('Ö', 'Oe').replace('Ü', 'Ue')
    text = text.replace('ß', 'ss')

    text = unicodedata.normalize('NFD', text)
    text = ''.join(c for c in text if unicodedata.category(c) != 'Mn')

    text = text.lower()

    text = re.sub(r'[^a-z]', ' ', text)

    text = re.sub(r'\s+', ' ', text).strip()

    return text


def levenshtein_distance(s1, s2):
    """Compute the Levenshtein distance between two strings.

    Args:
        s1: First string.
        s2: Second string.

    Returns:
        The Levenshtein distance.
    """
    len1 = len(s1)
    len2 = len(s2)

    matrix = [[0] * (len2 + 1) for _ in range(len1 + 1)]

    for i in range(len1 + 1):
        matrix[i][0] = i
    for j in range(len2 + 1):
        matrix[0][j] = j

    for i in range(1, len1 + 1):
        for j in range(1, len2 + 1):
            cost = 0 if s1[i - 1] == s2[j - 1] else 1
            matrix[i][j] = min(
                matrix[i - 1][j] + 1,
                matrix[i][j - 1] + 1,
                matrix[i - 1][j - 1] + cost
            )

    return matrix[len1][len2]


def get_fee_class(status, birth_date, date):
    """Determine the fee class for a member on a given day.

    R-20: honorary > youth (<18) > student > pensioner (or >=65) > adult.
    R-24: passive is checked after honorary.

    Args:
        status: Member status.
        birth_date: Member birth date.
        date: The date to check.

    Returns:
        The fee class string.
    """
    from datetime import date as date_type

    # R-20: Check honorary first
    if status == 'honorary':
        return 'honorary'

    # R-24: Check passive after honorary
    if status == 'passive':
        return 'passive'

    if birth_date and date:
        try:
            birth = date_type.fromisoformat(birth_date)
            check_date = date_type.fromisoformat(date)
            birth_this_year = birth.replace(year=check_date.year)
            if check_date >= birth_this_year:
                age = check_date.year - birth.year
            else:
                age = check_date.year - birth.year - 1

            if age < 18:
                return 'youth'

            if status == 'student':
                return 'student'

            if status == 'pensioner' or age >= 65:
                return 'pensioner'
        except (ValueError, TypeError):
            pass

    return 'adult'
