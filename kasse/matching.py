"""Match bank payments to members or families."""

import re
from difflib import SequenceMatcher

from kasse.models import (
    BankPayment,
    FamilyFee,
    Member,
    PaymentMatch,
    UnmatchedPayment,
)

# Minimum similarity score for fuzzy name matching
FUZZY_MATCH_THRESHOLD = 0.6


def _normalize(text: str) -> str:
    """Normalize a string for comparison: lowercase, remove umlauts, extra spaces."""
    text = text.lower()
    text = text.replace('ä', 'a').replace('ö', 'o').replace('ü', 'u')
    text = text.replace('Ä', 'a').replace('Ö', 'o').replace('Ü', 'u')
    text = text.replace('ß', 's')
    text = re.sub(r'\s+', ' ', text).strip()
    return text


def _remove_titles(name: str) -> str:
    """Remove title prefixes like Hr., Fr., etc."""
    titles = ['Hr.', 'Fr.', 'Herr', 'Frau', 'Hr', 'Fr']
    for title in titles:
        pattern = r'\b' + re.escape(title) + r'\.?\s+'
        name = re.sub(pattern, '', name, flags=re.IGNORECASE)
    return name.strip()


def _reverse_name(name: str) -> str:
    """Reverse name order: 'Baumann Kevin' -> 'Kevin Baumann'."""
    parts = name.strip().split()
    if len(parts) >= 2:
        return ' '.join(reversed(parts))
    return name


def _match_name(sender: str, member_name: str) -> bool:
    """Check if sender name matches member name with fuzzy matching."""
    sender_norm = _normalize(sender)
    member_norm = _normalize(member_name)

    # Direct match
    if sender_norm == member_norm:
        return True

    # Remove titles from sender
    sender_no_titles = _remove_titles(sender)
    sender_no_titles_norm = _normalize(sender_no_titles)
    if sender_no_titles_norm == member_norm:
        return True

    # Reverse name match
    reversed_sender = _reverse_name(sender)
    reversed_sender_norm = _normalize(reversed_sender)
    if reversed_sender_norm == member_norm:
        return True

    # Handle abbreviated first names: 'S. Meier' -> 'Sandra Meier'
    sender_parts = sender_norm.split()
    member_parts = member_norm.split()
    if len(sender_parts) == 2 and len(member_parts) >= 2:
        if (sender_parts[0].rstrip('.') and
            len(sender_parts[0]) <= 2 and
            member_parts[0].startswith(sender_parts[0].rstrip('.')) and
            sender_parts[1] == member_parts[-1]):
            return True

    # Check reversed with title removal
    reversed_sender_no_titles = _reverse_name(sender_no_titles)
    reversed_sender_no_titles_norm = _normalize(reversed_sender_no_titles)
    if reversed_sender_no_titles_norm == member_norm:
        return True

    # Fuzzy matching with higher threshold to avoid false positives
    if SequenceMatcher(None, sender_norm, member_norm).ratio() >= FUZZY_MATCH_THRESHOLD:
        return True

    # Fuzzy match after removing titles
    if SequenceMatcher(None, sender_no_titles_norm, member_norm).ratio() >= FUZZY_MATCH_THRESHOLD:
        return True

    return False


def _find_member_id_in_reference(reference: str, member_ids: list[str]) -> str | None:
    """Check if a member ID appears in the reference."""
    ref_upper = reference.upper()
    for mid in member_ids:
        if mid.upper() in ref_upper:
            return mid
    return None


def _find_family_in_reference(reference: str, family_fees: dict, members: list[Member]) -> str | None:
    """Check if a family name appears in the reference.

    Family names are extracted from member names and matched against the reference.
    """
    ref_lower = reference.lower()

    for family_id, family_fee in family_fees.items():
        for member_id in family_fee.member_ids:
            member = next((m for m in members if m.member_id == member_id), None)
            if member:
                last_name = member.name.split()[-1].lower()
                if f'familie {last_name}' in ref_lower:
                    return family_id
    return None


def _find_member_by_sender(sender: str, members: list[Member]) -> str | None:
    """Find a member by fuzzy matching the sender name.

    Returns the member_id if a reasonable match is found, None otherwise.
    """
    sender_normalized = _normalize(sender)
    sender_no_titles = _remove_titles(sender)

    best_match = None
    best_score = 0.0

    for member in members:
        # Try matching with sender
        if _match_name(sender, member.name):
            return member.member_id

        # Try matching without titles
        if _match_name(sender_no_titles, member.name):
            return member.member_id

        # Try reversed
        reversed_sender = _reverse_name(sender)
        if _match_name(reversed_sender, member.name):
            return member.member_id

        # Track best fuzzy match, but only if above threshold
        score = SequenceMatcher(None, sender_normalized, _normalize(member.name)).ratio()
        if score > best_score:
            best_score = score
            best_match = member.member_id

    # Only return a match if the score is above the threshold
    if best_match and best_score >= FUZZY_MATCH_THRESHOLD:
        return best_match
    return None


def match_payments(
    payments: list[BankPayment],
    members: list[Member],
    family_fees: dict[str, FamilyFee],
) -> tuple[list[PaymentMatch], list[UnmatchedPayment]]:
    """Match bank payments to members or families.

    Matching priority:
    1. Member ID in reference (e.g., "M005")
    2. Family name in reference (e.g., "Familie Huber")
    3. Sender name fuzzy match to member name
    4. Unmatched (flagged for review)

    Args:
        payments: List of BankPayment dataclass instances.
        members: List of all Member dataclass instances.
        family_fees: Dictionary mapping family_id to FamilyFee.

    Returns:
        Tuple of (matched_payments, unmatched_payments) where:
        - matched_payments is a list of PaymentMatch instances
        - unmatched_payments is a list of UnmatchedPayment instances
    """
    matched_payments: list[PaymentMatch] = []
    unmatched_payments: list[UnmatchedPayment] = []

    member_ids = [m.member_id for m in members]
    member_by_id = {m.member_id: m for m in members}

    for payment in payments:
        # Priority 1: Check for member ID in reference
        matched_member_id = _find_member_id_in_reference(payment.reference, member_ids)
        if matched_member_id:
            match = PaymentMatch(
                payment=payment,
                matched_member_ids=[matched_member_id],
                matched_family_id=None,
                is_unmatched=False,
            )
            matched_payments.append(match)
            continue

        # Priority 2: Check for family name in reference
        matched_family_id = _find_family_in_reference(
            payment.reference, family_fees, members
        )
        if matched_family_id:
            family_fee = family_fees[matched_family_id]
            match = PaymentMatch(
                payment=payment,
                matched_member_ids=family_fee.member_ids,
                matched_family_id=matched_family_id,
                is_unmatched=False,
            )
            matched_payments.append(match)
            continue

        # Priority 3: Sender name fuzzy match
        matched_member_id = _find_member_by_sender(payment.sender, members)
        if matched_member_id:
            match = PaymentMatch(
                payment=payment,
                matched_member_ids=[matched_member_id],
                matched_family_id=None,
                is_unmatched=False,
            )
            matched_payments.append(match)
            continue

        # Priority 4: Unmatched
        unmatched = UnmatchedPayment(
            payment=payment,
            reason="No matching member or family found for sender '" + payment.sender + "' and reference '" + payment.reference + "'",
        )
        unmatched_payments.append(unmatched)

    return matched_payments, unmatched_payments
