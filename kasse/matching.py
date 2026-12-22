"""Match bank payments to members and families for the club fee management program."""

import re
from collections import defaultdict
from kasse.models import Member, Payment

# Module-level variable to store unmatched payments for the report
_unmatched_payments: list[Payment] = []


def get_unmatched_payments() -> list[Payment]:
    """Return the list of unmatched payments (set by match_all_payments)."""
    return _unmatched_payments


def _normalize(name: str) -> str:
    """Normalize a name for comparison: lowercase, remove special chars, collapse spaces."""
    name = name.lower().strip()
    name = name.replace('ä', 'a').replace('ö', 'o').replace('ü', 'u').replace('ß', 's')
    name = name.replace('Ä', 'a').replace('Ö', 'o').replace('Ü', 'u')
    return name


def _extract_member_id_from_reference(reference: str) -> str | None:
    """Extract a member ID (e.g., M005) from the reference field."""
    match = re.search(r'\bM\d{3}\b', reference)
    if match:
        return match.group()
    return None


def _extract_family_name_from_reference(reference: str, members: list[Member]) -> list[str] | None:
    """Extract family members from reference like 'Familie Huber' or 'Familie Steiner'."""
    match = re.search(r'familie\s+(\w+)', reference, re.IGNORECASE)
    if match:
        family_name = match.group(1).lower()
        for member in members:
            if family_name in _normalize(member.name.split()[-1]):
                if member.family_id:
                    return [m.member_id for m in members if m.family_id == member.family_id]
    return None


def _match_sender_to_members(sender: str, members: list[Member]) -> list[str]:
    """Try to match a sender name to one or more members using fuzzy matching."""
    sender_normalized = _normalize(sender)

    # Remove common titles/prefixes
    sender_clean = re.sub(r'\b(hr|fra|herr|frau|ms|mr|mrs)\.?\b\s*', '', sender_normalized, flags=re.IGNORECASE).strip()
    sender_clean = re.sub(r'^,\s*', '', sender_clean).strip()

    matched_ids = []

    # Strategy 1: Exact match
    for member in members:
        member_normalized = _normalize(member.name)
        if sender_clean == member_normalized or sender_normalized == member_normalized:
            matched_ids.append(member.member_id)

    if matched_ids:
        return matched_ids

    # Strategy 2: Initials + last name (e.g., 'S. Meier' -> 'Sandra Meier')
    initials_match = re.match(r'^([a-z])\.\s+([a-zäöüßÄÖÜ]+)$', sender_clean)
    if initials_match:
        initial = initials_match.group(1)
        last_name = initials_match.group(2)
        for member in members:
            member_normalized = _normalize(member.name)
            member_parts = member_normalized.split()
            if len(member_parts) >= 2:
                if member_parts[0].startswith(initial) and _normalize(member_parts[-1]) == last_name:
                    matched_ids.append(member.member_id)
            elif member_normalized == last_name:
                matched_ids.append(member.member_id)

    if matched_ids:
        return matched_ids

    # Strategy 3: Last name only
    sender_parts = sender_clean.split()
    if len(sender_parts) == 1:
        for member in members:
            member_normalized = _normalize(member.name)
            member_parts = member_normalized.split()
            if member_parts and _normalize(member_parts[-1]) == sender_parts[0]:
                matched_ids.append(member.member_id)

    if matched_ids:
        return matched_ids

    # Strategy 4: Partial match
    for member in members:
        member_normalized = _normalize(member.name)
        member_parts = member_normalized.split()
        sender_set = set(sender_parts)
        member_set = set(member_parts)
        if sender_set.issubset(member_set) or member_set.issubset(sender_set):
            if member.member_id not in matched_ids:
                matched_ids.append(member.member_id)

    return matched_ids


def match_payment_to_member(payment: Payment, members: list[Member]) -> list[str]:
    """Match a single payment to one or more member IDs.

    Matching priority:
    1. Member ID in reference field (e.g., "M005")
    2. Family name in reference field (e.g., "Familie Huber")
    3. Sender name fuzzy matching (e.g., "S. Meier" -> "Sandra Meier")

    Args:
        payment: The Payment object.
        members: List of all Member objects.

    Returns:
        List of member_ids that this payment matches. May be empty if unmatched.
    """
    member_id = _extract_member_id_from_reference(payment.reference)
    if member_id:
        return [member_id]

    family_match = _extract_family_name_from_reference(payment.reference, members)
    if family_match:
        return family_match

    matched = _match_sender_to_members(payment.sender, members)
    if matched:
        return matched

    return []


def match_all_payments(payments: list[Payment], members: list[Member]) -> dict[str, list[float]]:
    """Match all payments to members.

    Args:
        payments: List of all Payment objects.
        members: List of all Member objects.

    Returns:
        Dictionary mapping member_id to a list of payment amounts received.
    """
    global _unmatched_payments
    payment_map: dict[str, list[float]] = defaultdict(list)
    unmatched_payments: list[Payment] = []

    for payment in payments:
        matched_ids = match_payment_to_member(payment, members)
        if matched_ids:
            amount = float(payment.amount)
            for member_id in matched_ids:
                payment_map[member_id].append(amount)
        else:
            unmatched_payments.append(payment)

    _unmatched_payments = unmatched_payments

    return dict(payment_map)
