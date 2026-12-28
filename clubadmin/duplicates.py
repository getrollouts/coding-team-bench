"""Duplicate detection (T05).

Implements R-11, R-12: Detect probable duplicates.
"""
import re
import unicodedata
import pandas as pd


def _levenshtein(s1: str, s2: str) -> int:
    """Compute Levenshtein distance between two strings."""
    if len(s1) < len(s2):
        return _levenshtein(s2, s1)
    if len(s2) == 0:
        return len(s1)

    prev_row = list(range(len(s2) + 1))
    for i, c1 in enumerate(s1):
        curr_row = [i + 1]
        for j, c2 in enumerate(s2):
            insertions = prev_row[j + 1] + 1
            deletions = curr_row[j] + 1
            substitutions = prev_row[j] + (c1 != c2)
            curr_row.append(min(insertions, deletions, substitutions))
        prev_row = curr_row

    return prev_row[-1]


def _normalize_name(name: str) -> str:
    """Normalize a name per R-11.

    Rules:
    - lowercase
    - ae/oe/ue/ss (umlauts and eszett)
    - accents removed (e.g. e from e with accent)
    - every character except a-z replaced by a space
    - spaces collapsed
    - no leading or trailing space
    """
    # Step 1: lowercase
    name = name.lower()

    # Step 2: German umlauts and eszett
    name = name.replace('ä', 'ae')
    name = name.replace('ö', 'oe')
    name = name.replace('ü', 'ue')
    name = name.replace('ß', 'ss')

    # Step 3: Remove accents (using Unicode normalization)
    # NFD decomposes characters: e with accent -> e + combining accent
    name = unicodedata.normalize('NFD', name)
    # Remove combining characters (accents)
    name = ''.join(c for c in name if unicodedata.category(c) != 'Mn')

    # Step 4: Replace non a-z characters with space
    name = re.sub(r'[^a-z]', ' ', name)

    # Step 5: Collapse multiple spaces
    name = re.sub(r' +', ' ', name)

    # Step 6: Strip leading/trailing spaces
    name = name.strip()

    return name


def find_duplicates(members_df: pd.DataFrame) -> pd.DataFrame:
    """Detect probable duplicate members.

    Args:
        members_df: DataFrame of members after changes applied

    Returns:
        DataFrame with columns: member_id_a, member_id_b, reason
        member_id_a < member_id_b, reason is 'email' or 'name_birth'
        Sorted by member_id_a, member_id_b.

    Rules:
        R-11: Normalised names - lowercase, ae/oe/ue/ss, accents removed,
              non a-z replaced by space, spaces collapsed.
        R-12: Duplicates if same email (case-insensitive, not empty)
              OR same birth date and Levenshtein distance <= 2 between
              normalised "first_name last_name".
        R-02: Sorted by member_id_a, member_id_b.
        R-03: Member id comparisons are exact.
    """
    if members_df is None:
        raise NotImplementedError("find_duplicates not yet implemented")

    if len(members_df) == 0:
        return pd.DataFrame(columns=['member_id_a', 'member_id_b', 'reason'])

    # Prepare normalized data
    members = members_df.copy()
    members['norm_name'] = members['first_name'] + ' ' + members['last_name']
    members['norm_name'] = members['norm_name'].apply(_normalize_name)
    members['norm_email'] = members['email'].str.lower().str.strip()

    # Track which pairs have email duplicate (email wins)
    email_duplicates = set()

    # Group by normalized email (case-insensitive, not empty)
    non_empty_emails = members[members['norm_email'] != '']
    if len(non_empty_emails) > 0:
        email_groups = non_empty_emails.groupby('norm_email')
        for email, group in email_groups:
            if len(group) > 1:
                member_ids = sorted(group['member_id'].tolist(), key=lambda x: int(x[1:]))
                for i in range(len(member_ids)):
                    for j in range(i + 1, len(member_ids)):
                        a, b = member_ids[i], member_ids[j]
                        # Ensure member_id_a < member_id_b using string comparison
                        if a < b:
                            email_duplicates.add((a, b))
                        else:
                            email_duplicates.add((b, a))

    # Track name_birth duplicates
    name_birth_duplicates = set()

    # Group by birth_date
    non_empty_birth = members.dropna(subset=['birth_date'])
    birth_groups = non_empty_birth.groupby('birth_date')
    for birth_date, group in birth_groups:
        if len(group) > 1:
            # Check all pairs for Levenshtein distance <= 2
            member_ids = group['member_id'].tolist()
            norm_names = group['norm_name'].tolist()
            for i in range(len(member_ids)):
                for j in range(i + 1, len(member_ids)):
                    dist = _levenshtein(norm_names[i], norm_names[j])
                    if dist <= 2:
                        a, b = member_ids[i], member_ids[j]
                        if a < b:
                            name_birth_duplicates.add((a, b))
                        else:
                            name_birth_duplicates.add((b, a))

    # Combine: email wins if both apply
    result_pairs = []
    all_pairs = email_duplicates | name_birth_duplicates
    for pair in all_pairs:
        if pair in email_duplicates:
            reason = 'email'
        else:
            reason = 'name_birth'
        result_pairs.append({'member_id_a': pair[0], 'member_id_b': pair[1], 'reason': reason})

    if not result_pairs:
        return pd.DataFrame(columns=['member_id_a', 'member_id_b', 'reason'])

    result_df = pd.DataFrame(result_pairs)

    # Sort by member_id_a, member_id_b (R-02, R-03)
    result_df = result_df.sort_values(['member_id_a', 'member_id_b']).reset_index(drop=True)

    return result_df
