"""Matching bank payments to members and families."""

import re
from difflib import SequenceMatcher
from typing import TYPE_CHECKING

from kasse.models import Family, MatchedPayment

if TYPE_CHECKING:
    from kasse.models import Member, Payment, MatchedPayment, MemberBalance


def _normalize(text: str) -> str:
    """Normalize a string for fuzzy comparison: lowercase, remove special chars."""
    text = text.lower().strip()
    # Remove common articles and prepositions
    text = re.sub(r'\b(hr|hr\.|fr|fr\.|familie|mitglied|mitglieder|beitrag|jahres|mitglieder|teil|rest|spende|sammelkonto|kuchenstand|grillfest|spenden|zusatz)\b', '', text, flags=re.IGNORECASE)
    text = re.sub(r'[^a-zäöüß0-9\s]', ' ', text)
    text = re.sub(r'\s+', ' ', text).strip()
    return text


def _fuzzy_match(name: str, candidates: list[str], threshold: float = 0.7) -> str | None:
    """Find the best fuzzy match for name among candidates."""
    normalized = _normalize(name)
    best_ratio = 0.0
    best_candidate = None
    for candidate in candidates:
        candidate_norm = _normalize(candidate)
        ratio = SequenceMatcher(None, normalized, candidate_norm).ratio()
        if ratio > best_ratio:
            best_ratio = ratio
            best_candidate = candidate
    if best_ratio >= threshold and best_candidate is not None:
        return best_candidate
    return None


def _extract_member_id(reference: str) -> str | None:
    """Extract member ID from reference text (e.g., M005)."""
    match = re.search(r'\b(M\d+)\b', reference, re.IGNORECASE)
    if match:
        return match.group(1).upper()
    return None


def _extract_family_name(reference: str, members: list["Member"]) -> str | None:
    """Try to extract a family name from the reference text."""
    # Look for "Familie <name>" or "Familie <Lastname>"
    match = re.search(r'Familie\s+(\w+)', reference, re.IGNORECASE)
    if match:
        family_name = match.group(1).lower()
        # Find a family where any member's last name matches
        for member in members:
            if member.family_id:
                last_name = member.name.split()[-1].lower()
                if family_name in last_name or last_name in family_name:
                    return member.family_id
        # Try fuzzy match on the name
        last_names = set()
        for m in members:
            if m.family_id:
                last_names.add(m.name.split()[-1].lower())
        matched = _fuzzy_match(family_name, list(last_names), threshold=0.6)
        if matched:
            for m in members:
                if m.family_id and m.name.split()[-1].lower() == matched:
                    return m.family_id
    return None


def _find_member_by_name(sender: str, members: list["Member"]) -> "Member | None":
    """Find a member by sender name with fuzzy matching."""
    normalized_sender = _normalize(sender)
    if not normalized_sender:
        return None

    # First, try exact match on normalized names
    for member in members:
        member_norm = _normalize(member.name)
        # Check if sender name is close to member name
        if SequenceMatcher(None, normalized_sender, member_norm).ratio() >= 0.85:
            return member

    # Try fuzzy match
    member_names = [m.name for m in members]
    best_match = _fuzzy_match(sender, member_names, threshold=0.65)
    if best_match:
        for member in members:
            if member.name == best_match:
                return member
    return None


def match_payments(members: list["Member"], payments: list["Payment"]) -> tuple[list["MatchedPayment"], list["Payment"]]:
    """Match bank payments to members and families.

    The function attempts to match each payment to one or more members/families
    based on:
    - Member ID in reference (e.g., "M005")
    - Sender name matching member name (with fuzzy matching for misspellings)
    - Family name in reference (e.g., "Familie Huber")
    - Partial payments (same sender making multiple payments)

    Args:
        members: List of all Member objects.
        payments: List of all Payment objects.

    Returns:
        A tuple of (matched_payments, unmatched_payments).
        matched_payments is a list of MatchedPayment objects.
        unmatched_payments is a list of Payment objects that could not be matched.
    """
    matched_payments: list[MatchedPayment] = []
    unmatched_payments: list[Payment] = []

    # Build lookup structures
    member_by_id: dict[str, "Member"] = {}
    for m in members:
        member_by_id[m.member_id] = m

    families: dict[str, Family] = {}
    for m in members:
        if m.family_id:
            if m.family_id not in families:
                families[m.family_id] = Family(family_id=m.family_id, members=[])
            families[m.family_id].members.append(m)

    for i, payment in enumerate(payments):
        matched = False

        # Strategy 1: Try to find member ID in reference
        member_id = _extract_member_id(payment.reference)
        if member_id and member_id in member_by_id:
            member = member_by_id[member_id]
            matched_payments.append(MatchedPayment(
                payment=payment,
                member=member,
                family=None,
                amount_applied=payment.amount
            ))
            matched = True

        # Strategy 2: Try to find family name in reference
        if not matched:
            family_id = _extract_family_name(payment.reference, members)
            if family_id and family_id in families:
                family = families[family_id]
                matched_payments.append(MatchedPayment(
                    payment=payment,
                    member=None,
                    family=family,
                    amount_applied=payment.amount
                ))
                matched = True

        # Strategy 3: Try to match by sender name
        if not matched:
            member = _find_member_by_name(payment.sender, members)
            if member:
                matched_payments.append(MatchedPayment(
                    payment=payment,
                    member=member,
                    family=None,
                    amount_applied=payment.amount
                ))
                matched = True

        if not matched:
            unmatched_payments.append(payment)

    return matched_payments, unmatched_payments


def apply_payments_to_balances(matched_payments: list["MatchedPayment"],
                                balances: dict[str, "MemberBalance"]) -> None:
    """Apply matched payments to member balances.

    Updates the total_paid and amount_owed fields in MemberBalance objects.
    For family payments, the payment is distributed among family members.

    Args:
        matched_payments: List of MatchedPayment objects.
        balances: Dictionary mapping member_id to MemberBalance.
    """
    for mp in matched_payments:
        if mp.member is not None:
            member_id = mp.member.member_id
            if member_id in balances:
                balances[member_id].total_paid += mp.amount_applied
                balances[member_id].amount_owed -= mp.amount_applied
        elif mp.family is not None:
            family = mp.family
            # Distribute proportionally based on individual fees
            total_fee = sum(balances[m.member.member_id].total_fee for m in family.members if m.member.member_id in balances)
            if total_fee > 0:
                for m in family.members:
                    member_id = m.member.member_id
                    if member_id in balances:
                        proportion = balances[member_id].total_fee / total_fee
                        applied = mp.amount_applied * proportion
                        balances[member_id].total_paid += applied
                        balances[member_id].amount_owed -= applied
