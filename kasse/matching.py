"""Matching bank payments to members and families."""
from __future__ import annotations
import re
from .models import (
    BankPayment, Member, MemberFee, MatchedPayment, UnmatchedPayment, MemberBalance
)


def _normalize(name: str) -> str:
    """Normalize a name for comparison: lowercase, remove punctuation and extra spaces."""
    name = name.lower().strip()
    name = name.replace(".", "")  # Remove periods (e.g., "S.")
    name = re.sub(r'[^a-zäöüß ]', '', name)  # Remove non-alpha chars except spaces
    name = re.sub(r'\s+', ' ', name)  # Collapse multiple spaces
    return name


def _extract_member_id(reference: str) -> str | None:
    """Extract a member ID from a reference string."""
    match = re.search(r'\bM\d{3}\b', reference)
    if match:
        return match.group()
    return None


def _find_member_by_id(members: list[Member], member_id: str) -> Member | None:
    """Find a member by their ID."""
    for m in members:
        if m.member_id == member_id:
            return m
    return None


def _find_families_by_name(members: list[Member], family_name: str) -> list[str]:
    """Find family_ids where any member's last name matches the given name."""
    family_name = family_name.lower().strip()
    family_ids = set()
    for m in members:
        if m.family_id:
            member_name = _normalize(m.name)
            if family_name in member_name:
                family_ids.add(m.family_id)
    return list(family_ids)


def _find_member_by_sender(members: list[Member], sender: str) -> list[Member]:
    """Find members whose name matches the sender (with fuzzy matching)."""
    sender_normalized = _normalize(sender)
    matches = []
    for m in members:
        member_normalized = _normalize(m.name)
        # Direct match
        if sender_normalized == member_normalized:
            matches.append(m)
            continue
        # Handle cases like "Baumann Kevin" vs "Kevin Baumann"
        sender_parts = sender_normalized.split()
        member_parts = member_normalized.split()
        # Check if all sender parts appear in member parts
        if all(sp in member_parts for sp in sender_parts) and len(sender_parts) <= len(member_parts):
            matches.append(m)
            continue
        # Check for last name match (sender is just last name)
        if len(sender_parts) == 1 and sender_parts[0] in member_parts:
            matches.append(m)
    return matches


def _match_payment_to_member(payment: BankPayment, members: list[Member]) -> list[str] | None:
    """Try to match a payment to a single member.
    Returns list of member_ids or None if no match.
    """
    reference = payment.reference
    sender = payment.sender

    # 1. Try member ID in reference
    member_id = _extract_member_id(reference)
    if member_id:
        member = _find_member_by_id(members, member_id)
        if member:
            return [member_id]

    # 2. Try family name in reference (e.g., "Familie Huber")
    fam_match = re.search(r'Familie\s+(\w+)', reference, re.IGNORECASE)
    if fam_match:
        family_name = fam_match.group(1)
        family_ids = _find_families_by_name(members, family_name)
        if len(family_ids) == 1:
            family_members = [m for m in members if m.family_id == family_ids[0]]
            return [m.member_id for m in family_members]

    # 3. Try sender name matching
    sender_matches = _find_member_by_sender(members, sender)
    if len(sender_matches) == 1:
        return [sender_matches[0].member_id]

    return None


def match_payments(
    payments: list[BankPayment],
    members: list[Member],
    fees_map: dict[str, MemberFee],
    ref_year: int
) -> tuple[dict[str, list[MatchedPayment]], list[UnmatchedPayment]]:
    """Match bank payments to members/families.
    Returns (dict[member_id, list[MatchedPayment]], list[UnmatchedPayment]).
    """
    # Build a mapping: member_id -> list of matched payments
    payment_map: dict[str, list[MatchedPayment]] = {}
    for m in members:
        payment_map[m.member_id] = []

    unmatched: list[UnmatchedPayment] = []

    for payment in payments:
        matched_member_ids = _match_payment_to_member(payment, members)

        if matched_member_ids is None:
            # Try to match to a family via reference
            fam_match = re.search(r'Familie\s+(\w+)', payment.reference, re.IGNORECASE)
            if fam_match:
                family_name = fam_match.group(1)
                family_ids = _find_families_by_name(members, family_name)
                if len(family_ids) == 1:
                    family_members = [m for m in members if m.family_id == family_ids[0]]
                    matched_member_ids = [m.member_id for m in family_members]

            if matched_member_ids is None or len(matched_member_ids) == 0:
                unmatched.append(UnmatchedPayment(
                    payment=payment,
                    reason="No member or family found for sender '{}', reference '{}'".format(
                        payment.sender, payment.reference
                    )
                ))
                continue

        # Calculate individual amounts for each matched member
        total_individual_fees = sum(
            fees_map[mid].individual_fee for mid in matched_member_ids if mid in fees_map
        )
        individual_amounts = {}
        for mid in matched_member_ids:
            if mid in fees_map and total_individual_fees > 0:
                individual_amounts[mid] = payment.amount * (fees_map[mid].individual_fee / total_individual_fees)
            else:
                individual_amounts[mid] = 0.0

        matched_payment = MatchedPayment(
            payment=payment,
            matched_member_ids=matched_member_ids,
            individual_amounts=individual_amounts
        )

        for mid in matched_member_ids:
            payment_map[mid].append(matched_payment)

    return payment_map, unmatched


def compute_balances(
    members: list[Member],
    fees_map: dict[str, MemberFee],
    payment_map: dict[str, list[MatchedPayment]]
) -> dict[str, MemberBalance]:
    """Compute each member balance. Returns dict[member_id, MemberBalance]."""
    balances: dict[str, MemberBalance] = {}

    for member in members:
        mid = member.member_id
        effective_fee = fees_map[mid].effective_fee

        # Sum all payments for this member
        total_paid = 0.0
        if mid in payment_map:
            for matched in payment_map[mid]:
                total_paid += matched.individual_amounts.get(mid, 0.0)

        amount_owed = effective_fee - total_paid
        if amount_owed < 0:
            amount_owed = 0.0

        balances[mid] = MemberBalance(
            member_id=mid,
            effective_fee=effective_fee,
            total_paid=total_paid,
            amount_owed=round(amount_owed, 2)
        )

    return balances
