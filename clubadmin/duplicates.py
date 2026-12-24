"""Duplicate detection (F-02)."""
import csv
import os
import unicodedata
import re
from typing import List, Dict, Set, Tuple
from clubadmin.data_types import Member, DuplicateRecord


def normalize_name(name: str) -> str:
    """Normalize a name according to R-11.

    Args:
        name: The name to normalize.

    Returns:
        Normalized name string.
    """
    # Lower case
    result = name.lower()
    # Replace German umlauts
    result = result.replace('\xe4', 'ae')  # ä
    result = result.replace('\xf6', 'oe')  # ö
    result = result.replace('\xfc', 'ue')  # ü
    result = result.replace('\xdf', 'ss')  # ß
    # Remove accents (normalize unicode and remove combining characters)
    result = unicodedata.normalize('NFD', result)
    result = ''.join(c for c in result if unicodedata.category(c) != 'Mn')
    # Replace every character except a-z with a space
    result = re.sub(r'[^a-z]', ' ', result)
    # Collapse spaces
    result = re.sub(r' +', ' ', result)
    # Strip leading and trailing space
    result = result.strip()
    return result


def levenshtein_distance(s1: str, s2: str) -> int:
    """Compute Levenshtein distance between two strings.

    Args:
        s1: First string.
        s2: Second string.

    Returns:
        Levenshtein distance.
    """
    len1 = len(s1)
    len2 = len(s2)
    # Create a matrix
    matrix = [[0] * (len2 + 1) for _ in range(len1 + 1)]
    for i in range(len1 + 1):
        matrix[i][0] = i
    for j in range(len2 + 1):
        matrix[0][j] = j
    for i in range(1, len1 + 1):
        for j in range(1, len2 + 1):
            cost = 0 if s1[i - 1] == s2[j - 1] else 1
            matrix[i][j] = min(
                matrix[i - 1][j] + 1,      # deletion
                matrix[i][j - 1] + 1,      # insertion
                matrix[i - 1][j - 1] + cost  # substitution
            )
    return matrix[len1][len2]


def detect_duplicates(members: List[Member]) -> List[DuplicateRecord]:
    """Detect probable duplicates according to R-12.

    Two members are probable duplicates if:
    (a) same email (case-insensitive, not empty), or
    (b) same birth date and Levenshtein distance between normalised
        first_name last_name is at most 2.

    Args:
        members: List of Member objects.

    Returns:
        List of DuplicateRecord objects.
    """
    duplicates: List[DuplicateRecord] = []
    seen_pairs: Set[Tuple[str, str]] = set()

    # Build index by email (case-insensitive, non-empty)
    email_index: Dict[str, List[Member]] = {}
    for m in members:
        email = m.email.strip()
        if email:  # not empty
            email_lower = email.lower()
            if email_lower not in email_index:
                email_index[email_lower] = []
            email_index[email_lower].append(m)

    # Build index by birth_date
    birth_index: Dict[str, List[Member]] = {}
    for m in members:
        bd = m.birth_date.strip()
        if bd:
            if bd not in birth_index:
                birth_index[bd] = []
            birth_index[bd].append(m)

    # Check email duplicates
    for email_lower, email_members in email_index.items():
        if len(email_members) < 2:
            continue
        # Sort by member_id to ensure consistent ordering
        email_members.sort(key=lambda m: m.member_id)
        for i in range(len(email_members)):
            for j in range(i + 1, len(email_members)):
                m_a = email_members[i]
                m_b = email_members[j]
                id_a = min(m_a.member_id, m_b.member_id)
                id_b = max(m_a.member_id, m_b.member_id)
                pair = (id_a, id_b)
                if pair not in seen_pairs:
                    seen_pairs.add(pair)
                    duplicates.append(DuplicateRecord(
                        member_id_a=id_a,
                        member_id_b=id_b,
                        reason='email'
                    ))

    # Check name_birth duplicates
    for bd, bd_members in birth_index.items():
        if len(bd_members) < 2:
            continue
        # Sort by member_id
        bd_members.sort(key=lambda m: m.member_id)
        for i in range(len(bd_members)):
            for j in range(i + 1, len(bd_members)):
                m_a = bd_members[i]
                m_b = bd_members[j]
                id_a = min(m_a.member_id, m_b.member_id)
                id_b = max(m_a.member_id, m_b.member_id)
                pair = (id_a, id_b)
                if pair in seen_pairs:
                    # Already an email duplicate, skip (email wins)
                    continue
                # Check Levenshtein distance
                name_a = normalize_name(m_a.first_name + ' ' + m_a.last_name)
                name_b = normalize_name(m_b.first_name + ' ' + m_b.last_name)
                dist = levenshtein_distance(name_a, name_b)
                if dist <= 2:
                    seen_pairs.add(pair)
                    duplicates.append(DuplicateRecord(
                        member_id_a=id_a,
                        member_id_b=id_b,
                        reason='name_birth'
                    ))

    # Sort by member_id_a then member_id_b
    duplicates.sort(key=lambda d: (d.member_id_a, d.member_id_b))
    return duplicates


def write_duplicates(
    duplicates: List[DuplicateRecord],
    output_dir: str,
) -> None:
    """Write duplicates.csv to output_dir.

    Args:
        duplicates: List of DuplicateRecord objects.
        output_dir: Path to the output directory.
    """
    output_path = os.path.join(output_dir, 'duplicates.csv')
    with open(output_path, 'w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f, lineterminator='\n')
        writer.writerow(['member_id_a', 'member_id_b', 'reason'])
        for d in duplicates:
            writer.writerow([d.member_id_a, d.member_id_b, d.reason])
