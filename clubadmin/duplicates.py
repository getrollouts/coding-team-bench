"""Duplicate detection (T03)."""
from __future__ import annotations

from collections import defaultdict
from clubadmin.data_types import Member


def levenshtein_distance(s1: str, s2: str) -> int:
    """Compute Levenshtein distance between two strings."""
    if len(s1) < len(s2):
        return levenshtein_distance(s2, s1)
    if len(s2) == 0:
        return len(s1)
    prev = list(range(len(s2) + 1))
    for i, c1 in enumerate(s1):
        curr = [i + 1]
        for j, c2 in enumerate(s2):
            insertions = prev[j + 1] + 1
            deletions = curr[j] + 1
            substitutions = prev[j] + (c1 != c2)
            curr.append(min(insertions, deletions, substitutions))
        prev = curr
    return prev[-1]


def find_duplicates(members: list[Member]) -> list[dict]:
    """Find probable duplicates (R-12).

    Two members are probable duplicates if:
    (a) they have the same email (case-insensitive, not empty), or
    (b) the same birth date and Levenshtein distance <= 2 on normalised name.

    Returns list of dicts with member_id_a, member_id_b, reason.
    member_id_a < member_id_b. email wins if both apply.
    Sorted by member_id_a, member_id_b.
    """
    from clubadmin.members import normalize_name

    # Group members by email (case-insensitive)
    email_groups = defaultdict(list)
    for m in members:
        if m.email and m.email.strip():
            email_groups[m.email.lower()].append(m)

    # Find duplicate pairs by email
    email_dupes = set()
    for email, group in email_groups.items():
        if len(group) > 1:
            for i in range(len(group)):
                for j in range(i + 1, len(group)):
                    a, b = group[i].member_id, group[j].member_id
                    if a > b:
                        a, b = b, a
                    email_dupes.add((a, b))

    # Group members by birth date
    birth_groups = defaultdict(list)
    for m in members:
        if m.birth_date and m.birth_date.strip():
            birth_groups[m.birth_date].append(m)

    # Find duplicate pairs by name and birth date
    name_dupes = set()
    for bd, group in birth_groups.items():
        if len(group) > 1:
            for i in range(len(group)):
                for j in range(i + 1, len(group)):
                    m_a, m_b = group[i], group[j]
                    norm_a = normalize_name(m_a.first_name + " " + m_a.last_name)
                    norm_b = normalize_name(m_b.first_name + " " + m_b.last_name)
                    if levenshtein_distance(norm_a, norm_b) <= 2:
                        a, b = m_a.member_id, m_b.member_id
                        if a > b:
                            a, b = b, a
                        name_dupes.add((a, b))

    # Combine: email wins if both apply
    results = []
    # Email duplicates
    for a, b in email_dupes:
        results.append({
            "member_id_a": a,
            "member_id_b": b,
            "reason": "email",
        })
    # Name_birth duplicates (only if not already an email duplicate)
    for a, b in name_dupes:
        if (a, b) not in email_dupes:
            results.append({
                "member_id_a": a,
                "member_id_b": b,
                "reason": "name_birth",
            })

    results.sort(key=lambda x: (x["member_id_a"], x["member_id_b"]))
    return results
