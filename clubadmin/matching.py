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
        if _levenshtein_distance(normalized_name, sequence) <= 2:
            return True
    return False


def _find_single_member_by_name(normalized_text, candidates):
    """Find exactly one candidate member whose name matches normalized_text.
    
    As per R-43, checks both 'first_name last_name' and 'last_name first_name' orders.
    """
    matches = []
    for m in candidates:
        # Try both name orders as per R-43 spec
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
                    # Multiple families with same last name
                    # R-42: Check if sender IBAN matches one of them
                    if sender_iban in member_by_iban:
                        iban_member = member_by_iban[sender_iban]
                        if iban_member in candidates:
                            family_id = iban_member.family_id
                            family_members = sorted(
                                [m.member_id for m in candidates if m.family_id == family_id]
                            )
                            return family_members
                    # R-43 applied to the sender only
                    name_match = _find_single_member_by_name(normalized_sender, candidates)
                    if name_match:
                        for m in candidates:
                            if m.member_id == name_match:
                                family_id = m.family_id
                                family_members = sorted(
                                    [mm.member_id for mm in candidates if mm.family_id == family_id]
                                )
                                return family_members
                    # Fallback: return all candidates sorted by member_id
                    return sorted([m.member_id for m in candidates])

    return None


def _try_name_match(normalized_ref, normalized_sender, members):
    """Try R-43 name matching.

    For each member, try both "first_name last_name" and "last_name first_name" orders.
    Returns a member ID if exactly one member matches, None otherwise.
    """
    matches = []

    for normalized_text in [normalized_ref, normalized_sender]:
        for m in members:
            # Try both name orders as per R-43 spec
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
