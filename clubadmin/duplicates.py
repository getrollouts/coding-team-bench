"""Duplicate detection (T04).

Implements R-12: Finding probable duplicate members.
"""

import re
import unicodedata


def normalize_name(text):
    """R-11: Normalise a name string for comparison.

    Rules:
    - Lower case
    - ä→ae, ö→oe, ü→ue, ß→ss
    - Remove accents (é→e)
    - Replace every character except a-z with a space
    - Collapse spaces
    - No leading or trailing space
    """
    # First, handle German special characters
    text = text.lower()
    text = text.replace('ä', 'ae')
    text = text.replace('ö', 'oe')
    text = text.replace('ü', 'ue')
    text = text.replace('ß', 'ss')

    # Remove accents by decomposing and filtering
    text = unicodedata.normalize('NFD', text)
    text = ''.join(c for c in text if unicodedata.category(c) != 'Mn')

    # Replace every character except a-z with a space
    text = re.sub(r'[^a-z]', ' ', text)

    # Collapse spaces and strip
    text = re.sub(r' +', ' ', text).strip()

    return text


def levenshtein_distance(s1, s2):
    """Compute the Levenshtein distance between two strings."""
    if len(s1) < len(s2):
        return levenshtein_distance(s2, s1)

    if len(s2) == 0:
        return len(s1)

    previous_row = range(len(s2) + 1)
    for i, c1 in enumerate(s1):
        current_row = [i + 1]
        for j, c2 in enumerate(s2):
            insertions = previous_row[j + 1] + 1
            deletions = current_row[j] + 1
            substitutions = previous_row[j] + (c1 != c2)
            current_row.append(min(insertions, deletions, substitutions))
        previous_row = current_row

    return previous_row[-1]


def find_duplicates(members):
    """Find probable duplicate members.

    Args:
        members: List of member dicts (as of today, F-01)

    Returns:
        List of dicts with keys: member_id_a, member_id_b, reason
        member_id_a < member_id_b. Sorted by member_id_a, member_id_b.
        Reason is 'email' or 'name_birth'; 'email' wins if both apply.

    Rules:
        R-11: Normalised names for comparison
        R-12: Duplicates if same email (case-insensitive, not empty),
              or same birth date and Levenshtein distance <= 2
              between normalised first_name last_name
    """
    duplicates = []
    seen_pairs = set()

    # Build index by email (case-insensitive)
    email_index = {}
    for m in members:
        email = m.get('email', '').strip()
        if email:  # not empty
            email_lower = email.lower()
            if email_lower not in email_index:
                email_index[email_lower] = []
            email_index[email_lower].append(m)

    # Build index by birth_date
    birth_index = {}
    for m in members:
        bd = m.get('birth_date', '').strip()
        if bd:
            if bd not in birth_index:
                birth_index[bd] = []
            birth_index[bd].append(m)

    # Find email duplicates
    email_duplicates = set()
    for email, member_list in email_index.items():
        if len(member_list) > 1:
            for i in range(len(member_list)):
                for j in range(i + 1, len(member_list)):
                    id_a = member_list[i]['member_id']
                    id_b = member_list[j]['member_id']
                    if id_a > id_b:
                        id_a, id_b = id_b, id_a
                    pair = (id_a, id_b)
                    if pair not in seen_pairs:
                        seen_pairs.add(pair)
                        email_duplicates.add(pair)

    # Find name_birth duplicates
    name_birth_duplicates = set()
    for bd, member_list in birth_index.items():
        if len(member_list) > 1:
            for i in range(len(member_list)):
                for j in range(i + 1, len(member_list)):
                    m1 = member_list[i]
                    m2 = member_list[j]
                    norm1 = normalize_name(m1.get('first_name', '') + ' ' + m1.get('last_name', ''))
                    norm2 = normalize_name(m2.get('first_name', '') + ' ' + m2.get('last_name', ''))
                    dist = levenshtein_distance(norm1, norm2)
                    if dist <= 2:
                        id_a = m1['member_id']
                        id_b = m2['member_id']
                        if id_a > id_b:
                            id_a, id_b = id_b, id_a
                        pair = (id_a, id_b)
                        if pair not in seen_pairs:
                            seen_pairs.add(pair)
                            name_birth_duplicates.add(pair)

    # Build result: email wins if both apply
    for pair in seen_pairs:
        if pair in email_duplicates:
            reason = 'email'
        else:
            reason = 'name_birth'
        duplicates.append({
            'member_id_a': pair[0],
            'member_id_b': pair[1],
            'reason': reason
        })

    # Sort by member_id_a, member_id_b
    duplicates.sort(key=lambda x: (x['member_id_a'], x['member_id_b']))

    return duplicates
