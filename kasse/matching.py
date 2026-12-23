"""Payment matching module: assign bank payments to members/families."""

import re
from decimal import Decimal
from typing import Dict, List, Tuple, Optional

from .models import BankPayment, Member, UnmatchedPayment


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


def _match_family_payment(
    payment: BankPayment,
    members: List[Member],
    fee_map: Dict[str, Decimal]
) -> Optional[str]:
    """Try to match a family payment. Returns family_id or None."""
    ref_lower = payment.reference.lower()
    if 'familie' not in ref_lower:
        return None

    # Try to extract family name from reference after "Familie"
    # Handle cases like: "Familie Huber", "Familie Zimmermann Teilzahlung",
    # "Familie Steiner", "Rest Familie"
    match = re.search(r'familie\s+([a-z\u00fc\u00f6\u00e4\u00d6\u00c4\u00dc\w]+)', ref_lower)
    if match:
        family_name = match.group(1).strip()
        if family_name:
            # Find families whose members have names containing this family name
            for m in members:
                if m.family_id and family_name in m.name.lower():
                    return m.family_id
            return None

    # If no word after "Familie", try to find any family
    # This handles cases like "Rest Familie" where we need to match by sender
    # In this case, we try to match by looking at all families and checking
    # if the sender name matches any family member
    sender_norm = _normalize_name(payment.sender)
    for m in members:
        if m.family_id:
            family_name_in_ref = ''
            # Try to get family name from reference
            fm = re.search(r'familie\s+([a-z\u00fc\u00f6\u00e4\u00d6\u00c4\u00dc\w]+)', ref_lower)
            if fm:
                family_name_in_ref = fm.group(1).strip()
            
            if family_name_in_ref and family_name_in_ref in m.name.lower():
                return m.family_id
            # If no family name extracted, check if sender matches a family member
            if not family_name_in_ref and sender_norm:
                if sender_norm in _normalize_name(m.name) or _normalize_name(m.name) in sender_norm:
                    return m.family_id

    return None


def _name_similarity(a: str, b: str) -> float:
    """Calculate similarity between two normalized names."""
    if a == b:
        return 1.0
    a_words = a.split()
    b_words = b.split()

    # Check if one is an abbreviation of the other
    if len(a_words) == 1 and len(b_words) == 1:
        if b_words[0].startswith(a_words[0]) or a_words[0].startswith(b_words[0]):
            return 0.9
        return 0.0

    if len(a_words) == 1 and len(b_words) >= 1:
        for bw in b_words:
            if bw.startswith(a_words[0]) or a_words[0].startswith(bw):
                return 0.85
        return 0.0

    if len(b_words) == 1 and len(a_words) >= 1:
        for aw in a_words:
            if aw.startswith(b_words[0]) or b_words[0].startswith(aw):
                return 0.85
        return 0.0

    # Check for common words
    common = set(a_words) & set(b_words)
    if common:
        return len(common) / max(len(a_words), len(b_words)) * 0.7

    return 0.0


def _match_sender_to_member(sender: str, reference: str, members: List[Member]) -> Optional[str]:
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
        if norm_email and _name_similarity(normalized_sender, norm_email) > best_score:
            best_score = _name_similarity(normalized_sender, norm_email)
            best_match = m.member_id

        # If reference is present, try matching reference to member name
        if normalized_ref and _name_similarity(normalized_ref, norm_name) > best_score:
            best_score = _name_similarity(normalized_ref, norm_name)
            best_match = m.member_id

        # Handle reversed names
        sender_parts = normalized_sender.split()
        if len(sender_parts) >= 2:
            reversed_name = ' '.join(reversed(sender_parts))
            if _name_similarity(reversed_name, norm_name) > best_score:
                best_score = _name_similarity(reversed_name, norm_name)
                best_match = m.member_id

    if best_score > 0.5 and best_match:
        return best_match
    return None


def match_payments(
    payments: List[BankPayment],
    members: List[Member],
    fee_map: dict,
) -> Tuple[Dict[str, Decimal], List[UnmatchedPayment]]:
    """Match bank payments to members/families.

    Args:
        payments: list of BankPayment objects.
        members: list of Member objects.
        fee_map: dict from calculate_fees, {member_id: owed_amount}.

    Returns:
        A tuple (paid_map, unmatched_payments):
        - paid_map: dict mapping member_id (str) to total paid (Decimal).
        - unmatched_payments: list of UnmatchedPayment objects.
    """
    paid_map: Dict[str, Decimal] = {}
    unmatched_payments: List[UnmatchedPayment] = []

    # Build a lookup for member IDs
    member_lookup: Dict[str, Member] = {m.member_id: m for m in members}

    # Build family groups
    family_members: Dict[str, List[Member]] = {}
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
            paid_map[member_id] += payment.amount
            matched = True

        # Strategy 2: Family payment
        if not matched:
            family_id = _match_family_payment(payment, members, fee_map)
            if family_id and family_id in family_members:
                family_mids = [m.member_id for m in family_members[family_id]]
                # Calculate total owed for the family
                total_owed = sum(fee_map.get(mid, Decimal('0')) for mid in family_mids)
                if total_owed > 0:
                    # Distribute proportionally based on individual owed amounts
                    for mid in family_mids:
                        individual_owed = fee_map.get(mid, Decimal('0'))
                        if individual_owed > 0:
                            share = (payment.amount * individual_owed) / total_owed
                            if mid not in paid_map:
                                paid_map[mid] = Decimal('0')
                            paid_map[mid] += share
                    matched = True

        # Strategy 3: Sender name matching
        if not matched:
            matched_member = _match_sender_to_member(
                payment.sender, payment.reference, members
            )
            if matched_member:
                if matched_member not in paid_map:
                    paid_map[matched_member] = Decimal('0')
                paid_map[matched_member] += payment.amount
                matched = True

        if not matched:
            unmatched_payments.append(UnmatchedPayment(
                payment=payment,
                reason="No matching member or family found"
            ))

    # Cap paid amounts at owed amounts (no refunds)
    for member_id in paid_map:
        owed = fee_map.get(member_id, Decimal('0'))
        if paid_map[member_id] > owed:
            paid_map[member_id] = owed

    return paid_map, unmatched_payments
