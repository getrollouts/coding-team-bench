"""Matching module: match bank payments to members and families."""

import re
import unicodedata
from kasse.models import Member, Payment, FamilyFee


def _normalize_name(name: str) -> str:
    """Normalize a name: lowercase, remove diacritics/umlauts, strip whitespace.
    Also handles German umlaut substitutions (ae, oe, ue -> a, o, u).
    """
    name = unicodedata.normalize('NFKD', name)
    name = ''.join(c for c in name if not unicodedata.combining(c))
    name = name.replace('ae', 'a').replace('oe', 'o').replace('ue', 'u')
    name = name.lower().strip()
    return name


def _remove_titles(sender: str) -> str:
    """Remove common German/Swiss titles (Hr., Fr., Frau, Herr, etc.) from sender."""
    title_pattern = r'\b(?:Hr|Fr|Herr|Frau|Dr|Prof|Dipl)[.-]?\s*'
    sender = re.sub(title_pattern, '', sender, flags=re.IGNORECASE).strip()
    return sender


def _parse_name_parts(name: str) -> list[str]:
    """Parse a name into its parts."""
    parts = name.strip().split()
    return [p for p in parts if p]


def _try_match_member_id(reference: str, members: list[Member]) -> str | None:
    """Check if reference contains a member ID. Return member_id if found.
    Uses word boundaries to avoid partial matches.
    """
    for member in members:
        mid = member.member_id
        pattern = r'\b' + re.escape(mid) + r'\b'
        if re.search(pattern, reference):
            return mid
    return None


def _find_member_by_fuzzy_name(sender: str, members: list[Member]) -> str | None:
    """Try to match a sender name to a member using fuzzy matching."""
    sender_clean = _normalize_name(_remove_titles(sender))
    sender_parts = _parse_name_parts(sender_clean)
    if not sender_parts:
        return None

    best_match = None
    best_score = 0

    for member in members:
        member_name_norm = _normalize_name(member.name)
        member_parts = _parse_name_parts(member_name_norm)
        if not member_parts:
            continue

        if sender_clean == member_name_norm:
            return member.member_id

        reversed_sender = ' '.join(reversed(sender_parts))
        if reversed_sender == member_name_norm:
            return member.member_id

        if len(sender_parts) >= 2 and len(member_parts) >= 2:
            if sender_parts[-1] == member_parts[-1]:
                sender_first = sender_parts[0] if len(sender_parts) == 2 else ' '.join(sender_parts[:-1])
                member_first = member_parts[0] if len(member_parts) == 2 else ' '.join(member_parts[:-1])

                if sender_first == member_first:
                    score = 3
                    if score > best_score:
                        best_score = score
                        best_match = member.member_id

                sender_first_stripped = sender_first.rstrip('.')
                if sender_first_stripped and member_first.startswith(sender_first_stripped):
                    score = 2
                    if score > best_score:
                        best_score = score
                        best_match = member.member_id

                if len(sender_first_stripped) == 1 and member_first.startswith(sender_first_stripped):
                    score = 2
                    if score > best_score:
                        best_score = score
                        best_match = member.member_id

                reversed_sender_parts = list(reversed(sender_parts))
                if reversed_sender_parts[-1] == member_parts[-1]:
                    if len(reversed_sender_parts) >= 2:
                        rs_first = reversed_sender_parts[0] if len(reversed_sender_parts) == 2 else ' '.join(reversed_sender_parts[:-1])
                        rm_first = member_parts[0] if len(member_parts) == 2 else ' '.join(member_parts[:-1])
                        rs_first_stripped = rs_first.rstrip('.')
                        if rs_first == rm_first or (rs_first_stripped and rm_first.startswith(rs_first_stripped)):
                            score = 2
                            if score > best_score:
                                best_score = score
                                best_match = member.member_id

        if len(sender_parts) >= 2:
            matched = 0
            for sp in sender_parts:
                sp_clean = sp.rstrip('.')
                if sp_clean and sp_clean in member_name_norm:
                    matched += 1
            if matched == len(sender_parts) and matched >= 2:
                score = matched * 2
                if score > best_score:
                    best_score = score
                    best_match = member.member_id

        if len(sender_parts) <= len(member_parts):
            matched = 0
            for i, sp in enumerate(sender_parts):
                sp_clean = sp.rstrip('.')
                if i < len(member_parts) and member_parts[i].startswith(sp_clean):
                    matched += 1
                elif sp_clean in member_name_norm:
                    matched += 1
            if matched == len(sender_parts) and matched >= 1:
                score = matched * 2
                if score > best_score:
                    best_score = score
                    best_match = member.member_id

    return best_match


def _is_real_family(family_fees: dict, fid: str) -> bool:
    """Check if a family_id is a real family (not a virtual member-only family)."""
    # Real families have IDs like F01, F02, etc.
    # Virtual families use member IDs like M001
    return not fid.startswith('M')


def _try_match_family_by_name(reference: str, sender: str, members: list[Member],
                               family_fees: dict[str, FamilyFee]) -> str | None:
    """Try to match a family payment by looking at the reference for a family name.
    Only matches real families (not virtual member-only families).
    """
    ref_lower = reference.lower()

    # Look for "Familie" followed by a name
    match = re.search(r'familie\s+([a-zäöüÄÖÜ\w]+)', ref_lower)
    if match:
        family_name = _normalize_name(match.group(1).strip())
        member_lookup = {m.member_id: m for m in members}

        # First pass: check if family_name matches any family_id directly
        for fid, ff in family_fees.items():
            if _is_real_family(family_fees, fid) and _normalize_name(fid) == family_name:
                return fid

        # Second pass: check if family_name matches any member name in the family
        for fid, ff in family_fees.items():
            if not _is_real_family(family_fees, fid):
                continue
            for mid in ff.members:
                if mid in member_lookup:
                    m = member_lookup[mid]
                    member_name_norm = _normalize_name(m.name)
                    member_parts = _parse_name_parts(member_name_norm)
                    for part in member_parts:
                        if family_name == part or family_name in part or part in family_name:
                            return fid

    # If "Familie" is in the reference but no name follows (e.g., "Rest Familie"),
    # try to find a family by matching the sender name to family members
    if 'familie' in ref_lower and not match:
        member_lookup = {m.member_id: m for m in members}
        sender_parts = _parse_name_parts(_normalize_name(sender))

        for fid, ff in family_fees.items():
            if not _is_real_family(family_fees, fid):
                continue
            for mid in ff.members:
                if mid in member_lookup:
                    m = member_lookup[mid]
                    member_name_norm = _normalize_name(m.name)
                    member_parts = _parse_name_parts(member_name_norm)
                    for sp in sender_parts:
                        sp_clean = sp.rstrip('.')
                        if sp_clean and len(sp_clean) > 1:
                            for part in member_parts:
                                if sp_clean == part or sp_clean in part or part in sp_clean:
                                    return fid

    # Only match the single remaining family if it's a real family
    real_families = [fid for fid in family_fees if _is_real_family(family_fees, fid)]
    if len(real_families) == 1:
        return real_families[0]

    return None


def match_payments(
    payments: list[Payment],
    members: list[Member],
    family_fees: dict[str, FamilyFee],
) -> tuple[dict[str, float], dict[str, float], list[Payment]]:
    """Match each payment to one or more members/families."""
    individual_paid: dict[str, float] = {}
    family_paid: dict[str, float] = {}
    unmatched: list[Payment] = []

    for payment in payments:
        matched = False

        member_id = _try_match_member_id(payment.reference, members)
        if member_id:
            individual_paid[member_id] = individual_paid.get(member_id, 0.0) + payment.amount
            matched = True
            continue

        family_id = _try_match_family_by_name(payment.reference, payment.sender, members, family_fees)
        if family_id:
            family_paid[family_id] = family_paid.get(family_id, 0.0) + payment.amount
            matched = True
            continue

        member_id = _find_member_by_fuzzy_name(payment.sender, members)
        if member_id:
            individual_paid[member_id] = individual_paid.get(member_id, 0.0) + payment.amount
            matched = True
            continue

        unmatched.append(payment)

    return individual_paid, family_paid, unmatched
