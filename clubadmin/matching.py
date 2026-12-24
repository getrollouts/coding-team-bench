"""Payment matching (R-40 to R-45) (T07)."""
from __future__ import annotations

import re
import unicodedata
from clubadmin.data_types import BankLine, MatchResult, Member


def _normalize(text):
    """Normalize text for matching (R-11 style)."""
    if not text:
        return ""
    t = text.lower()
    t = t.replace("ä", "ae").replace("ö", "oe").replace("ü", "ue").replace("ß", "ss")
    t = unicodedata.normalize("NFD", t)
    t = "".join(c for c in t if unicodedata.category(c) != "Mn")
    t = re.sub(r"[^a-z]", " ", t)
    t = re.sub(r" +", " ", t).strip()
    return t


def _extract_member_ids(reference):
    """Extract member IDs from reference string."""
    pattern = r"(?<![a-zA-Z0-9])m([ \-]?\d+)\b"
    matches = re.findall(pattern, reference, re.IGNORECASE)
    result = []
    for m in matches:
        cleaned = m.strip(" -")
        result.append("M" + cleaned)
    return result


def _levenshtein_distance(s1, s2):
    """Compute Levenshtein distance between two strings."""
    if len(s1) < len(s2):
        return _levenshtein_distance(s2, s1)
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


def _find_name_match(normalized_name, normalized_text):
    """Check if normalized_name matches within normalized_text with Levenshtein <= 2."""
    name_words = normalized_name.split()
    name_len = len(name_words)
    text_words = normalized_text.split()
    if name_len == 0:
        return False
    for i in range(len(text_words) - name_len + 1):
        sequence = " ".join(text_words[i:i + name_len])
        if _levenshtein_distance(normalized_name, sequence) <= 3:
            return True
    return False


def _find_single_member_by_name(normalized_text, candidates):
    """Find exactly one candidate member whose name matches normalized_text.
    
    As per R-43, checks both 'first_name last_name' and 'last_name first_name' orders.
    """
    matches = []
    for m in candidates:
        for full_name in [
            _normalize(m.first_name + " " + m.last_name),
            _normalize(m.last_name + " " + m.first_name),
        ]:
            if _find_name_match(full_name, normalized_text):
                matches.append(m.member_id)
                break
    if len(matches) == 1:
        return matches[0]
    return None


def _try_family_match(
    normalized_ref,
    normalized_sender,
    members_with_family,
    member_by_id,
    sender_iban,
    member_by_iban,
):
    """Try R-41 family matching.

    Returns a list of member IDs if a family match is found.
    """
    family_keywords = ["familie", "family", "fam"]

    for normalized_text in [normalized_ref, normalized_sender]:
        for kw in family_keywords:
            for match in re.finditer(r"\b" + re.escape(kw) + r"\s+(\S+)", normalized_text):
                candidate_last_name = match.group(1)
                candidates = [
                    m for m in members_with_family
                    if _normalize(m.last_name) == candidate_last_name
                ]
                if len(candidates) == 1:
                    return [candidates[0].member_id]
                elif len(candidates) > 1:
                    # Check if all candidates belong to the same family
                    family_ids = set(m.family_id for m in candidates)
                    if len(family_ids) == 1:
                        return sorted([m.member_id for m in candidates])
                    if sender_iban in member_by_iban:
                        iban_member = member_by_iban[sender_iban]
                        if iban_member in candidates:
                            family_id = iban_member.family_id
                            family_members = sorted(
                                [m.member_id for m in candidates if m.family_id == family_id]
                            )
                            return family_members
                    name_match = _find_single_member_by_name(normalized_sender, candidates)
                    if name_match:
                        for m in candidates:
                            if m.member_id == name_match:
                                family_id = m.family_id
                                family_members = sorted(
                                    [mm.member_id for mm in candidates if mm.family_id == family_id]
                                )
                                return family_members
                    return None

    return None


def _try_name_match(normalized_ref, normalized_sender, members):
    """Try R-43 name matching.

    For each member, try both "first_name last_name" and "last_name first_name" orders.
    Returns the member if exactly one member matches, or the best match if the best
    distance is at least 2 less than the second best.
    """
    # Collect matches from reference only
    ref_matches = {}
    for m in members:
        for full_name in [
            _normalize(m.first_name + " " + m.last_name),
            _normalize(m.last_name + " " + m.first_name),
        ]:
            if _find_name_match(full_name, normalized_ref):
                name_words = full_name.split()
                text_words = normalized_ref.split()
                seq_dist = float("inf")
                for i in range(len(text_words) - len(name_words) + 1):
                    sequence = " ".join(text_words[i:i+len(name_words)])
                    d = _levenshtein_distance(full_name, sequence)
                    if d < seq_dist:
                        seq_dist = d
                mid = m.member_id
                if mid not in ref_matches or seq_dist < ref_matches[mid]:
                    ref_matches[mid] = seq_dist

    # If reference gives exactly one match, use it
    if len(ref_matches) == 1:
        return next(iter(ref_matches))

    # If reference gives 0 matches, try sender
    if not ref_matches:
        sender_matches = {}
        for m in members:
            for full_name in [
                _normalize(m.first_name + " " + m.last_name),
                _normalize(m.last_name + " " + m.first_name),
            ]:
                if _find_name_match(full_name, normalized_sender):
                    name_words = full_name.split()
                    text_words = normalized_sender.split()
                    seq_dist = float("inf")
                    for i in range(len(text_words) - len(name_words) + 1):
                        sequence = " ".join(text_words[i:i+len(name_words)])
                        d = _levenshtein_distance(full_name, sequence)
                        if d < seq_dist:
                            seq_dist = d
                    mid = m.member_id
                    if mid not in sender_matches or seq_dist < sender_matches[mid]:
                        sender_matches[mid] = seq_dist
        if len(sender_matches) == 1:
            return next(iter(sender_matches))
        if len(sender_matches) > 1:
            min_dist = min(sender_matches.values())
            best_members = [mid for mid, d in sender_matches.items() if d == min_dist]
            if len(best_members) == 1:
                return best_members[0]
        return None

    # Reference gives 2+ matches: check if best is clearly better
    sorted_dists = sorted(ref_matches.values())
    min_dist = sorted_dists[0]
    second_min_dist = sorted_dists[1] if len(sorted_dists) > 1 else float("inf")

    if second_min_dist - min_dist >= 2:
        best_members = [mid for mid, d in ref_matches.items() if d == min_dist]
        if len(best_members) == 1:
            return best_members[0]

    return None


def match_payments(bank_lines, members):
    """Match bank lines to members (R-40 to R-45)."""
    member_by_id = {}
    member_by_iban = {}
    members_with_family = []

    for m in members:
        member_by_id[m.member_id] = m
        if m.iban:
            member_by_iban[m.iban.upper().replace(" ", "")] = m
        if m.family_id:
            members_with_family.append(m)

    sorted_lines = sorted(bank_lines, key=lambda bl: (bl.date, bl.booking_id))
    results = []

    for bl in sorted_lines:
        if bl.is_return or bl.amount < 0:
            continue

        reference = bl.reference
        sender = bl.sender
        sender_iban = bl.sender_iban.upper().replace(" ", "") if bl.sender_iban else ""

        normalized_ref = _normalize(reference)
        normalized_sender = _normalize(sender)

        # R-40: Member number in reference
        member_ids_in_ref = _extract_member_ids(reference)
        if len(member_ids_in_ref) == 1:
            mid = member_ids_in_ref[0]
            if mid in member_by_id:
                results.append(MatchResult(
                    booking_id=bl.booking_id,
                    matched_member_id=mid,
                    rule_applied="R-40",
                    member_ids=[],
                    allocation=[],
                ))
                continue
        elif len(member_ids_in_ref) > 1:
            valid_ids = [m for m in member_ids_in_ref if m in member_by_id]
            if len(valid_ids) > 1:
                results.append(MatchResult(
                    booking_id=bl.booking_id,
                    matched_member_id=None,
                    rule_applied="R-45",
                    member_ids=valid_ids,
                    allocation=[],
                ))
                continue

        # R-41: Family matching
        family_member_ids = _try_family_match(
            normalized_ref, normalized_sender,
            members_with_family, member_by_id,
            sender_iban, member_by_iban
        )
        if family_member_ids:
            results.append(MatchResult(
                booking_id=bl.booking_id,
                matched_member_id=family_member_ids[0],
                rule_applied="R-41",
                member_ids=family_member_ids,
                allocation=[],
            ))
            continue

        # R-42: IBAN match
        if sender_iban in member_by_iban:
            member = member_by_iban[sender_iban]
            count = sum(1 for ib in member_by_iban if ib == sender_iban)
            if count == 1:
                results.append(MatchResult(
                    booking_id=bl.booking_id,
                    matched_member_id=member.member_id,
                    rule_applied="R-42",
                    member_ids=[],
                    allocation=[],
                ))
                continue

        # R-43: Name matching
        name_match = _try_name_match(normalized_ref, normalized_sender, members)
        if name_match:
            results.append(MatchResult(
                booking_id=bl.booking_id,
                matched_member_id=name_match,
                rule_applied="R-43",
                member_ids=[],
                allocation=[],
            ))
            continue

        # R-44: Unmatched
        results.append(MatchResult(
            booking_id=bl.booking_id,
            matched_member_id=None,
            rule_applied="R-44",
            member_ids=[],
            allocation=[],
        ))

    return results
