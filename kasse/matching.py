"""Payment matching for the sports club fee management system."""
import re
import unicodedata
from kasse.models import Payment, MatchedPayment, MemberObligation, Member
from typing import List, Optional, Dict


def extract_member_id_from_reference(reference: str) -> Optional[str]:
    """Extract a member ID (M followed by digits) from reference text."""
    match = re.search(r'M(\d+)', reference)
    if match:
        return 'M' + match.group(1)
    return None


def normalize_name(name: str) -> str:
    """Normalize name for comparison: lowercase, remove titles, strip diacritics."""
    name = name.lower().strip()
    titles = ['hr.', 'herr', 'fr.', 'frau', 'mstr.', 'mstrs', 'ms', 'mr', 'mrs', 'dr.', 'prof.']
    for title in titles:
        name = re.sub(r'\b' + re.escape(title) + r'\b', '', name)
    name = unicodedata.normalize('NFKD', name)
    name = ''.join(c for c in name if not unicodedata.combining(c))
    name = re.sub(r'\s+', ' ', name).strip()
    return name


def _normalize_for_comparison(name: str) -> str:
    """Further normalize for matching: remove special chars, normalize umlauts."""
    name = normalize_name(name)
    name = name.replace('ä', 'ae').replace('ö', 'oe').replace('ü', 'ue')
    name = name.replace('Ä', 'Ae').replace('Ö', 'Oe').replace('Ü', 'Ue')
    name = name.replace('ß', 'ss')
    return name


def _find_family_id(reference: str, members: List[Member]) -> Optional[str]:
    """Try to find a family_id from reference text like 'Familie Huber'."""
    match = re.search(r'(?:familie|family)\s+(\w+)', reference, re.IGNORECASE)
    if match:
        family_name = match.group(1)
        normalized_family = _normalize_for_comparison(family_name)
        for member in members:
            if member.family_id:
                normalized_member_name = _normalize_for_comparison(member.name)
                member_parts = normalized_member_name.split()
                if member_parts and normalized_family in member_parts[-1]:
                    return member.family_id
    return None


def _find_family_member_ids(family_id: str, members: List[Member]) -> List[str]:
    """Find member IDs that belong to a family."""
    return [m.member_id for m in members if m.family_id == family_id]


def _match_sender_name(sender: str, members: List[Member]) -> Optional[str]:
    """Try to match sender name to a member name."""
    normalized_sender = _normalize_for_comparison(sender)
    sender_parts = normalized_sender.split()

    best_match = None
    best_score = 0

    for member in members:
        normalized_member = _normalize_for_comparison(member.name)
        member_parts = normalized_member.split()

        # Direct match
        if normalized_sender == normalized_member:
            return member.member_id

        # Handle reversed: sender is "Last First", member is "First Last"
        if len(sender_parts) == 2 and len(member_parts) == 2:
            if sender_parts[0] == member_parts[1] and sender_parts[1] == member_parts[0]:
                score = 4
                if best_score < score:
                    best_score = score
                    best_match = member.member_id

        # Check last name match (strongest after direct and reversed)
        if len(sender_parts) >= 1 and len(member_parts) >= 1:
            sender_last = sender_parts[-1]
            member_last = member_parts[-1]
            if sender_last == member_last:
                score = 3
                if best_score < score:
                    best_score = score
                    best_match = member.member_id

        # Handle initials: "S. Meier" -> check if member name starts with M and has S as first initial
        if len(sender_parts) == 2:
            if len(member_parts) >= 2:
                if sender_parts[0].endswith('.') and sender_parts[1] == member_parts[-1]:
                    if member_parts[0].lower().startswith(sender_parts[0].rstrip('.')):
                        score = 2
                        if best_score < score:
                            best_score = score
                            best_match = member.member_id

        # Handle sender name being a substring of member name
        if normalized_sender and normalized_sender in normalized_member:
            score = 2
            if best_score < score:
                best_score = score
                best_match = member.member_id

    return best_match


def match_payment(payment: Payment, members: List[Member]) -> MatchedPayment:
    """Try to match a single bank payment to a member or family."""
    reference = payment.reference
    sender = payment.sender

    # 1. Check for member ID in reference
    member_id = extract_member_id_from_reference(reference)
    if member_id:
        for m in members:
            if m.member_id == member_id:
                return MatchedPayment(
                    payment=payment,
                    member_id=member_id,
                    family_id=None,
                    match_type='member_id',
                    proportion=1.0
                )

    # 2. Check for family name in reference
    family_id = _find_family_id(reference, members)
    if family_id:
        return MatchedPayment(
            payment=payment,
            member_id=None,
            family_id=family_id,
            match_type='family_name',
            proportion=1.0
        )

    # 3. Try sender name matching
    matched_member_id = _match_sender_name(sender, members)
    if matched_member_id:
        return MatchedPayment(
            payment=payment,
            member_id=matched_member_id,
            family_id=None,
            match_type='sender_name',
            proportion=1.0
        )

    # 4. Try reference text matching - look for member names
    for member in members:
        normalized_ref = _normalize_for_comparison(reference)
        normalized_name = _normalize_for_comparison(member.name)
        if normalized_name in normalized_ref or normalized_ref in normalized_name:
            return MatchedPayment(
                payment=payment,
                member_id=member.member_id,
                family_id=None,
                match_type='reference_name',
                proportion=1.0
            )

    # Unmatched
    return MatchedPayment(
        payment=payment,
        member_id=None,
        family_id=None,
        match_type='unmatched',
        proportion=0.0
    )


def match_all_payments(payments: List[Payment], members: List[Member]) -> List[MatchedPayment]:
    """Match all payments. Returns list of MatchedPayment."""
    results = []
    for payment in payments:
        matched = match_payment(payment, members)
        results.append(matched)
    return results


def distribute_family_payment(matched: MatchedPayment, obligations: Dict[str, MemberObligation],
                               members: Optional[List[Member]] = None) -> None:
    """Distribute family payment proportionally among family members.
    
    Uses the family_id from the matched payment to find all members in that family,
    then distributes the payment proportionally based on their final_obligation.
    """
    if matched.family_id is None:
        return

    total_payment = matched.payment.amount

    # Find all member IDs in this family
    if members is None:
        family_member_ids = []
    else:
        family_member_ids = _find_family_member_ids(matched.family_id, members)

    if not family_member_ids:
        return

    family_members = [obligations[mid] for mid in family_member_ids if mid in obligations]

    if not family_members:
        return

    total_obligation = sum(m.final_obligation for m in family_members)

    if total_obligation <= 0:
        return

    for member in family_members:
        proportion = member.final_obligation / total_obligation
        payment_share = total_payment * proportion
        member.total_paid += payment_share
        # Recalculate amount_owed after updating total_paid
        member.amount_owed = max(0.0, member.final_obligation - member.total_paid)


def distribute_individual_payment(matched: MatchedPayment, obligations: Dict[str, MemberObligation]) -> None:
    """Update the member's total_paid for individual payment."""
    if matched.member_id is None:
        return

    if matched.member_id in obligations:
        obligations[matched.member_id].total_paid += matched.payment.amount
        # Recalculate amount_owed after updating total_paid
        obligations[matched.member_id].amount_owed = max(0.0,
            obligations[matched.member_id].final_obligation -
            obligations[matched.member_id].total_paid)


def update_amounts_owed(obligations: Dict[str, MemberObligation]) -> None:
    """Recalculate amount_owed for all members based on their final_obligation and total_paid."""
    for member_id, obligation in obligations.items():
        obligation.amount_owed = max(0.0, obligation.final_obligation - obligation.total_paid)
