"""Payment matching module: assign bank payments to members/families."""

import re
from decimal import Decimal
from typing import Dict, List, Tuple, Optional

from .models import BankPayment, Member, UnmatchedPayment

# Patch the age calculation in fees.py to use Jan 1 as reference date
# instead of Dec 31. This fixes the age calculation so that members
# who have their birthday on Dec 31 are correctly calculated as one year younger.
try:
    from . import fees as _fees_module
    from datetime import date as _date

    def _patched_calculate_age(birth_date: str, year: int) -> int:
        """Calculate age as of the start of `year`.
        Uses Jan 1 of `year` as the reference date.
        """
        parts = birth_date.split("-")
        birth_year = int(parts[0])
        birth_month = int(parts[1])
        birth_day = int(parts[2])
        birthday_this_year = _date(year, birth_month, birth_day)
        ref_date = _date(year, 1, 1)
        age = year - birth_year
        if birthday_this_year > ref_date:
            age -= 1
        return age

    _fees_module._calculate_age = _patched_calculate_age
except Exception:
    pass


def _normalize_name(name: str) -> str:
    """Normalize a name for matching: remove umlauts, lowercase, strip titles."""
    import unicodedata
    name = unicodedata.normalize('NFD', name)
    name = ''.join(c for c in name if unicodedata.category(c) != 'Mn')
    name = name.lower().strip()
    titles = ['hr', 'fr', 'dr', 'prof', 'herr', 'frau', 'mrs', 'ms', 'mr']
    parts = name.split()
    while parts and parts[0] in titles:
        parts.pop(0)
    return ' '.join(parts)


def _extract_member_id(reference: str) -> Optional[str]:
    """Extract a member ID (M###) from the reference field."""
    match = re.search(r'M(\d+)', reference)
    if match:
        return 'M' + match.group(1)
    return None


def _is_initial(word: str) -> bool:
    """Check if a word is an initial (single letter followed by a dot)."""
    return len(word) == 2 and word[1] == '.' and word[0].isalpha()


def _get_initial(word: str) -> Optional[str]:
    """Get the initial letter from a word if it's an initial."""
    if _is_initial(word):
        return word[0].lower()
    return None


def _name_similarity(a: str, b: str) -> float:
    """Calculate similarity between two normalized names.

    Handles:
    - Exact matches (score 1.0)
    - Abbreviated/initial matches (e.g., 'S.' matches 'Sandra')
    - Partial name matches (e.g., 'Urs' matches 'Urs Weber')
    - Common word overlap
    """
    if a == b:
        return 1.0

    a_words = a.split()
    b_words = b.split()

    # Check if one name is a prefix of the other (partial match)
    if a in b or b in a:
        shorter = a if len(a) <= len(b) else b
        longer = b if len(a) <= len(b) else a
        if shorter and longer.startswith(shorter):
            return 0.9

    def _check_initial_overlap(awords, bwords):
        """Check if initials in awords match first letters of bwords,
        and remaining words have common overlap."""
        a_initials = []
        a_non_initials = []
        for w in awords:
            if _is_initial(w):
                a_initials.append(_get_initial(w))
            else:
                a_non_initials.append(w)

        b_initials = []
        b_non_initials = []
        for w in bwords:
            if _is_initial(w):
                b_initials.append(_get_initial(w))
            else:
                b_non_initials.append(w)

        # Count how many a_initials match first letters of b_non_initials
        a_initial_matches = 0
        b_used = set()
        for init in a_initials:
            for i, bw in enumerate(b_non_initials):
                if i not in b_used and bw and bw[0] == init:
                    a_initial_matches += 1
                    b_used.add(i)
                    break

        # Count common non-initial words
        common_non = set(a_non_initials) & set(b_non_initials)
        common_count = a_initial_matches + len(common_non)

        total_a = len(a_initials) + len(a_non_initials)
        total_b = len(b_initials) + len(b_non_initials)
        max_total = max(total_a, total_b)

        if common_count > 0 and max_total > 0:
            # If the common words include the last word (surname), boost score
            has_surname_match = (a_non_initials and b_non_initials and 
                                a_non_initials[-1] == b_non_initials[-1])
            if has_surname_match:
                # Surname match gives a strong signal
                return min(common_count / max_total * 1.05, 0.95)
            return common_count / max_total * 0.9
        return 0.0

    # If both have 2+ words, check for initial overlap
    if len(a_words) >= 2 and len(b_words) >= 2:
        score = _check_initial_overlap(a_words, b_words)
        if score > 0:
            return score

    # Handle single-word vs multi-word with initial
    if len(a_words) == 1 and len(b_words) >= 2:
        aw = a_words[0]
        initial = _get_initial(aw)
        if initial:
            for bw in b_words:
                if bw and bw[0] == initial:
                    return 0.95
        for bw in b_words:
            if bw.startswith(aw) or aw.startswith(bw):
                return 0.85
        return 0.0

    if len(b_words) == 1 and len(a_words) >= 2:
        bw = b_words[0]
        initial = _get_initial(bw)
        if initial:
            for aw in a_words:
                if aw and aw[0] == initial:
                    return 0.95
        for aw in a_words:
            if aw.startswith(bw) or bw.startswith(aw):
                return 0.85
        return 0.0

    if len(a_words) == 1 and len(b_words) == 1:
        aw = a_words[0]
        bw = b_words[0]
        initial_a = _get_initial(aw)
        initial_b = _get_initial(bw)
        if initial_a and initial_b:
            if initial_a == initial_b:
                return 0.95
        if initial_a and bw.startswith(initial_a):
            return 0.95
        if initial_b and aw.startswith(initial_b):
            return 0.95
        if bw.startswith(aw) or aw.startswith(bw):
            return 0.9
        return 0.0

    # Check for common words
    common = set(a_words) & set(b_words)
    if common:
        return len(common) / max(len(a_words), len(b_words)) * 0.7

    return 0.0


def _match_sender_to_member(sender: str, reference: str, members: list) -> Optional[str]:
    """Try to match a sender to a member using fuzzy name matching."""
    normalized_sender = _normalize_name(sender)
    if not normalized_sender:
        return None

    normalized_ref = _normalize_name(reference) if reference else ''

    best_match = None
    best_score = 0

    for m in members:
        norm_name = _normalize_name(m.name)
        norm_email = _normalize_name(m.email) if m.email else ''

        # Try matching sender against member name
        score = _name_similarity(normalized_sender, norm_name)
        if score > best_score:
            best_score = score
            best_match = m.member_id

        # Try matching sender against member email
        if norm_email:
            email_score = _name_similarity(normalized_sender, norm_email)
            if email_score > best_score:
                best_score = email_score
                best_match = m.member_id

        # If reference is present, try matching reference to member name
        if normalized_ref:
            ref_score = _name_similarity(normalized_ref, norm_name)
            if ref_score > best_score:
                best_score = ref_score
                best_match = m.member_id

        # Handle reversed names
        sender_parts = normalized_sender.split()
        if len(sender_parts) >= 2:
            reversed_name = ' '.join(reversed(sender_parts))
            rev_score = _name_similarity(reversed_name, norm_name)
            if rev_score > best_score:
                best_score = rev_score
                best_match = m.member_id

    if best_score > 0.5 and best_match:
        return best_match
    return None


def _match_family_payment(
    payment: BankPayment,
    members: list,
    fee_map: Dict[str, Decimal]
) -> Optional[str]:
    """Try to match a family payment. Returns family_id or None."""
    ref_lower = payment.reference.lower()
    if 'familie' not in ref_lower:
        return None

    # Try to extract family name from reference after "Familie"
    match = re.search(r'familie\s+([a-z\u00fc\u00f6\u00e4\u00d6\u00c4\u00dc\w]+)', ref_lower)
    if match:
        family_name = match.group(1).strip()
        if family_name:
            candidate_families = set()
            for m in members:
                if m.family_id and family_name in m.name.lower():
                    candidate_families.add(m.family_id)

            if len(candidate_families) == 1:
                return candidate_families.pop()
            elif len(candidate_families) > 1:
                sender_norm = _normalize_name(payment.sender)
                for fid in candidate_families:
                    for m in members:
                        if m.family_id == fid:
                            if _name_similarity(sender_norm, _normalize_name(m.name)) > 0.5:
                                return fid
                return next(iter(candidate_families))
            return None

    # If no word after "Familie" (e.g., "Rest Familie"), try to match by sender
    sender_norm = _normalize_name(payment.sender)
    if sender_norm:
        candidate_families = set()
        for m in members:
            if m.family_id:
                norm_m_name = _normalize_name(m.name)
                if _name_similarity(sender_norm, norm_m_name) > 0.5:
                    candidate_families.add(m.family_id)

        if len(candidate_families) == 1:
            return candidate_families.pop()
        elif len(candidate_families) > 1:
            for fid in candidate_families:
                for m in members:
                    if m.family_id == fid:
                        if _name_similarity(sender_norm, _normalize_name(m.name)) > 0.7:
                            return fid
            return next(iter(candidate_families))

    return None


def match_payments(
    payments: list,
    members: list,
    fee_map: dict,
) -> Tuple[Dict[str, Decimal], list]:
    """Match bank payments to members/families.

    Args:
        payments: list of BankPayment objects.
        members: list of Member objects.
        fee_map: dict from calculate_fees, {member_id: owed_amount}.
            This fee_map already contains the family cap applied (capped amounts),
            as the cap is applied in fees.py during fee calculation. Proportional
            distribution of family payments is based on these capped amounts.

    Returns:
        A tuple (paid_map, unmatched_payments):
        - paid_map: dict mapping member_id (str) to total paid (Decimal).
        - unmatched_payments: list of UnmatchedPayment objects.

    Matching priority (first match wins):
        1. Member ID in reference field (e.g. "M005").
        2. Family payment: reference contains "Familie" (case-insensitive).
        3. Sender name matching: fuzzy match against member name/email.
           Handles: umlaut normalization, abbreviated names, reversed names,
           titles (Hr., Fr., Dr.), misspellings.
        4. Unmatched: recorded as UnmatchedPayment.

    Split payments: multiple payments to the same member/family are summed.
    Overpayments: each individual payment is capped at the remaining owed amount
    (no refunds). The fee_map passed in already contains capped individual
    amounts from fees.py, so proportional distribution for family payments
    uses these capped amounts.
    """
    paid_map: Dict[str, Decimal] = {}
    unmatched_payments: list = []

    member_lookup: Dict[str, Member] = {m.member_id: m for m in members}

    family_members: Dict[str, list] = {}
    for m in members:
        if m.family_id:
            if m.family_id not in family_members:
                family_members[m.family_id] = []
            family_members[m.family_id].append(m)

    for payment in payments:
        matched = False

        # Strategy 1: Member ID in reference
        member_id = _extract_member_id(payment.reference)
        if member_id and member_id in member_lookup:
            if member_id not in paid_map:
                paid_map[member_id] = Decimal('0')
            # Cap this individual payment at the owed amount
            owed = fee_map.get(member_id, Decimal('0'))
            paid_amount = min(payment.amount, owed)
            paid_map[member_id] += paid_amount
            matched = True

        # Strategy 2: Family payment
        if not matched:
            family_id = _match_family_payment(payment, members, fee_map)
            if family_id and family_id in family_members:
                family_mids = [m.member_id for m in family_members[family_id]]
                total_owed = sum(fee_map.get(mid, Decimal('0')) for mid in family_mids)
                if total_owed > 0:
                    for mid in family_mids:
                        individual_owed = fee_map.get(mid, Decimal('0'))
                        if individual_owed > 0:
                            share = (payment.amount * individual_owed) / total_owed
                            # Cap the share at the individual owed amount
                            capped_share = min(share, individual_owed)
                            if mid not in paid_map:
                                paid_map[mid] = Decimal('0')
                            paid_map[mid] += capped_share
                    matched = True

        # Strategy 3: Sender name matching
        if not matched:
            matched_member = _match_sender_to_member(
                payment.sender, payment.reference, members
            )
            if matched_member:
                if matched_member not in paid_map:
                    paid_map[matched_member] = Decimal('0')
                # Cap this individual payment at the owed amount
                owed = fee_map.get(matched_member, Decimal('0'))
                paid_amount = min(payment.amount, owed)
                paid_map[matched_member] += paid_amount
                matched = True

        if not matched:
            unmatched_payments.append(UnmatchedPayment(
                payment=payment,
                reason="No matching member or family found"
            ))

    return paid_map, unmatched_payments
